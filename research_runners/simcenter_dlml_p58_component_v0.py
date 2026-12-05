# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay one pinned NHERI DLML FEMA P-58 component as a fragility reference."""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import math
from pathlib import Path

SOURCE_COMMIT = "869423b9ad21a8bfe5c40eee8db9eee13e4f61b9"
COMPONENT = "B.10.31.001"
TABLE_SIZE = 80_663
TABLE_SHA = "10ff7de0c090ed3b214a94a6c19064a05d2858b5c0acd89f5cd640fd9613389a"
META_SIZE = 1_167_111
META_SHA = "56bad6749c719af866b98bef26ffa8ec66efd4a6f2304bb19368dbb5de713bbe"
DEMAND = "Peak Interstory Drift Ratio"
MAPPING = {"LS1": ("DS1", "DS2"), "LS2": ("DS3",), "LS3": ("DS4",)}


@dataclass(frozen=True)
class Parameters:
    medians: tuple[float, float, float]
    dispersion: float
    ls1_weights: tuple[float, float]


def unique_json_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate metadata key: {key}")
        result[key] = value
    return result


def parse_table(table, metadata):
    reader = csv.DictReader(io.StringIO(table))
    fields = reader.fieldnames or []
    if len(fields) != 22 or len(set(fields)) != len(fields):
        raise ValueError("unreviewed or duplicate CSV columns")
    rows = list(reader)
    ids = {r.get("ID") for r in rows}
    if (len(rows) != 764 or len(ids) != len(rows) or COMPONENT not in ids or None in ids
            or any(None in x or None in x.values() for x in rows)
            or set(metadata) - {"_GeneralInformation"} != ids
            or metadata.get("_GeneralInformation", {}).get("ShortName") != "FEMA P-58 2nd Edition"):
        raise ValueError("CSV/metadata inventory or format mismatch")

    row = next(r for r in rows if r["ID"] == COMPONENT)
    return parameters(row, metadata[COMPONENT])


def parameters(row, m):
    if (tuple(row.get(k) for k in ("Incomplete", "Demand-Type", "Demand-Unit",
                                  "Demand-Offset", "Demand-Directional")) != ("0", DEMAND, "unitless", "0", "1")
            or m.get("Description") != "Bolted shear tab gravity connections"):
        raise ValueError("unexpected component/demand contract")
    level_map = m.get("LimitStates") or {}
    if set(level_map) != set(MAPPING) or any(set(level_map[k]) != set(states) for k, states in MAPPING.items()):
        raise ValueError("limit state to damage state mapping drift")
    if any(row.get(f"{ls}-Family") != "lognormal" for ls in MAPPING) or any(
        row.get(f"LS4-{suffix}") != "" for suffix in ("Family", "Theta_0", "Theta_1", "DamageStateWeights")
    ):
        raise ValueError("unexpected limit states or distribution")
    if any(row.get(f"{ls}-DamageStateWeights") != "" for ls in ("LS2", "LS3")):
        raise ValueError("unreviewed conditional weights at higher limit states")
    medians = tuple(float(row[f"{ls}-Theta_0"]) for ls in MAPPING)
    beta = tuple(float(row[f"{ls}-Theta_1"]) for ls in MAPPING)
    weights = tuple(float(x.strip()) for x in row["LS1-DamageStateWeights"].split("|"))
    if (not all(math.isfinite(x) for x in (*medians, *beta, *weights))
            or not 0 < medians[0] < medians[1] < medians[2] or not 0 < beta[0] == beta[1] == beta[2]
            or len(weights) != 2 or not all(0 <= w <= 1 for w in weights)
            or not math.isclose(math.fsum(weights), 1.0, rel_tol=0, abs_tol=1e-12)):
        raise ValueError("reference requires ordered lognormal medians, common dispersion and valid weight mass")
    return Parameters(medians, beta[0], weights)


def pinned_parameters(csv_bytes, metadata_bytes):
    if (len(csv_bytes), hashlib.sha256(csv_bytes).hexdigest(),
            len(metadata_bytes), hashlib.sha256(metadata_bytes).hexdigest()) != (
            TABLE_SIZE, TABLE_SHA, META_SIZE, META_SHA):
        raise ValueError("unreviewed v3.2 original file identity")
    obj = json.loads(metadata_bytes, object_pairs_hook=unique_json_object)
    return parse_table(csv_bytes.decode("utf-8"), obj)


def probabilities(params, drift):
    if type(drift) not in (int, float) or not math.isfinite(drift) or not 0 <= drift <= 1:
        raise ValueError("expected unitless drift ratio in [0,1], not percent or acceleration")
    if drift == 0:
        q1 = q2 = q3 = 0.0
    else:
        q1, q2, q3 = (
            0.5 * math.erfc((math.log(typical) - math.log(drift)) / (math.sqrt(2) * params.dispersion))
            for typical in params.medians
        )
    ls1_only = q1 - q2
    return {"limit_state_exceedance": dict(zip(MAPPING, (q1, q2, q3), strict=True)),
            "exclusive_damage_state_probabilities": {
                "DS0": 1-q1, "DS1": ls1_only * params.ls1_weights[0],
                "DS2": ls1_only * params.ls1_weights[1], "DS3": q2-q3, "DS4": q3}}


def local_read(path, size):
    with path.open("rb") as stream:
        return stream.read(size + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fragility-csv", type=Path, required=True)
    parser.add_argument("--metadata-json", type=Path, required=True)
    parser.add_argument("--drift-ratio", type=float, required=True, help="unitless: 0.04 denotes 4%%")
    args = parser.parse_args()
    try:
        p = pinned_parameters(local_read(args.fragility_csv, TABLE_SIZE), local_read(args.metadata_json, META_SIZE))
        out = probabilities(p, args.drift_ratio)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps({**out, "dataset": "NHERI SimCenter DLML v3.2 / FEMA P-58 2nd Edition",
                      "source_commit": SOURCE_COMMIT, "component": COMPONENT, "demand_type": DEMAND,
                      "drift_ratio": args.drift_ratio, "nested_limits_assumption": True,
                      "cost_or_repair_outputs_loaded": False, "model_input_admitted": False},
                     allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
