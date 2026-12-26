# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Pinned St. Petersburg water-level/prediction pair; separate inferred samples."""
import argparse
import base64
import binascii
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re

from research_runners.noaa_coops_beryl_matagorda_v0 import values

STATION = "8726520"
START = "2024-10-09 00:00"
END = "2024-10-11 23:54"
BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
QUERY = ("begin_date=20241009&end_date=20241011&station=8726520"
         "&datum=MLLW&units=metric&time_zone=gmt&format=json"
         "&application=OpenCatastrophe-data")
PINS = {
    "water_level": (53983, "f83c3878e1cc01cb380ce6e390b7f7cf6844e5de464f6359385b7d613f201d24"),
    "predictions": (27297, "391513dd75caa60f53a8c045b022bec0b50e607d03c8ec023dd433c0697124d5"),
}
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures/noaa_coops_milton_st_petersburg"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def source_url(product):
    need(product in PINS, "fixed NOAA product")
    return BASE + "?" + QUERY + "&product=" + product + (
        "&interval=6" if product == "predictions" else "")


def pinned_json(path, product):
    size, expected_sha = PINS[product]
    # Bounded lossless transport; no reserialization before hashing original bytes.
    with Path(path).open("rb") as stream:
        encoded = stream.read(size * 2 + 1)
    need(len(encoded) <= size * 2, "oversized fixture transport")
    try:
        raw = base64.b64decode(b"".join(encoded.splitlines()), validate=True)
    except binascii.Error as exc:
        raise ValueError("invalid base64 fixture") from exc
    need(len(raw) == size and sha256(raw).hexdigest() == expected_sha,
         "NOAA original byte pin mismatch")
    return json.loads(raw)


def compare(observed, predictions):
    """Read exact source roles; controls deliberately reject gaps and bad flags."""
    need(type(observed) is dict and set(observed) == {"metadata", "data"}
         and observed["metadata"] == {"id": STATION, "name": "St. Petersburg",
                                      "lat": "27.7606", "lon": "-82.6269"},
         "unexpected NOAA station or observation envelope")
    need(type(predictions) is dict and set(predictions) == {"predictions"}
         and type(predictions["predictions"]) is list and type(observed["data"]) is list,
         "unexpected prediction/observation envelope")
    inferred = set()
    for row in observed["data"]:
        need(type(row) is dict and set(row) == {"t", "v", "s", "f", "q"},
             "observation row schema")
        need(row["q"] == "v" and row["f"] in ("0,0,0,0", "1,0,0,0"),
             "preliminary or unsupported quality flags")
        need(type(row["s"]) is str and re.fullmatch(r"[0-9]+\.[0-9]{1,3}", row["s"]),
             "invalid reported sample sigma")
        need(type(row["t"]) is str and type(row["v"]) is str,
             "missing or non-string source value")
        if row["f"] == "1,0,0,0":
            inferred.add(row["t"])
    for row in predictions["predictions"]:
        need(type(row) is dict and set(row) == {"t", "v"}, "prediction row schema")
    # Existing CO-OPS exact decimal/timestamp type and duplicate validator.
    # The original strict unflagged Beryl path is not modified; the separate
    # documented inferred quality flag is admitted above, never silently erased.
    obs = values(observed["data"], verified=False)
    pred = values(predictions["predictions"], verified=False)
    first, last = (datetime.strptime(t, "%Y-%m-%d %H:%M") for t in (START, END))
    expected = [(first+i*timedelta(minutes=6)).strftime("%Y-%m-%d %H:%M")
                for i in range((last-first)//timedelta(minutes=6)+1)]
    need(set(expected) == obs.keys() == pred.keys(), "missing or foreign six-minute timestamp")
    residual = {t: obs[t]-pred[t] for t in expected}

    def at(t):
        return {"utc": t, "water_level_m_mllw": str(obs[t]),
                "prediction_m_mllw": str(pred[t]), "observed_minus_prediction_m": str(residual[t]),
                "quality": "verified_inferred" if t in inferred else "verified_unflagged"}

    def summary(times):
        need(bool(times), "no eligible sample")
        return {
            "count": len(times),
            "negative_water_level_count": sum(obs[t] < 0 for t in times),
            "negative_residual_count": sum(residual[t] < 0 for t in times),
            "min_water_level": at(min(times, key=obs.get)),
            "max_water_level": at(max(times, key=obs.get)),
            "min_residual": at(min(times, key=residual.get)),
            "max_residual": at(max(times, key=residual.get)),
        }

    return {
        "schema": "noaa-coops-milton-st-petersburg-source-pair-v0",
        "station": observed["metadata"], "event_context": "NHC AL142024; temporal context only",
        "datum": "MLLW (local station datum)", "unit": "m", "time_zone": "UTC",
        "interval_minutes": 6, "first_utc": START, "last_utc": END,
        "expected_pairs": len(expected), "missing_pairs": 0,
        "all_verified_including_inferred": summary(expected),
        "unflagged_verified_only": summary([t for t in expected if t not in inferred]),
        "inferred_rows": [at(t) for t in expected if t in inferred],
        "input_pins": {p: {"response_bytes": n, "sha256": h, "url": source_url(p)}
                       for p, (n, h) in PINS.items()},
        "as_known_at_event": None, "prediction_issue_vintage": None,
        "station_water_depth_above_ground": None,
        "local_flood_extent": None, "insured_loss": None, "calibrated_event_probability": None,
        "scope": ("retrospective matched station heights minus astronomical tide prediction; "
                  "not isolated storm-surge attribution, inundation, flood model validation or loss")
    }


def replay(directory=FIXTURES):
    return compare(pinned_json(Path(directory)/"water_level.json.b64", "water_level"),
                   pinned_json(Path(directory)/"predictions.json.b64", "predictions"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", choices=tuple(PINS))
    p.add_argument("--fixtures", type=Path, default=FIXTURES)
    a = p.parse_args()
    if a.url:
        print(source_url(a.url))
    else:
        print(json.dumps(replay(a.fixtures), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
