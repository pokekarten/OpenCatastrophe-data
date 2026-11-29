# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Local-only selected-event threshold cross-validation, not annual loss validation."""
from __future__ import annotations

import argparse
from datetime import date
from fractions import Fraction
import json
from pathlib import Path
import zipfile

from research_runners.swiss_crop_hail_asset_preflight_v0 import Blocked
from research_runners.swiss_crop_hail_zenodo_original_acquire_v0 import parse_local_files, verify_local
from research_runners.swiss_crop_hail_original_1km_skill_pilot_v0 import (
    SOURCE_ASSETS, THRESHOLDS, CROPS, archive_member_index, open_member,
    inspect_hazard, exposure_and_observed, radar_to_exposure_centroids, run_skill,
)
from research_runners.swiss_crop_hail_verification_support_v0 import contingency_metrics

COUNT_KEYS = ("hits", "false_alarms", "misses", "correct_negatives")


def _sum_counts(scores):
    return tuple(sum(s[k] for s in scores) for k in COUNT_KEYS)


def _hss_exact(counts):
    a, b, c, d = counts
    denom = (a + c) * (c + d) + (a + b) * (b + d)
    return Fraction(2 * (a * d - b * c), denom) if denom else None


SKILL_RECEIPT = (
    Path(__file__).resolve().parents[1]
    / "research/observations/swiss_crop_hail_original_1_2_4_8km_binary_skill_v0.jsonc"
)


def load_1km_reference():
    """Use the prior original-data receipt, without duplicating its counts."""
    try:
        lines = SKILL_RECEIPT.read_text(encoding="utf-8").splitlines()
        if (len(lines) < 3 or not lines[0].startswith("# SPDX-FileCopyrightText:")
                or not lines[1].startswith("# SPDX-License-Identifier:")):
            raise Blocked("missing original skill receipt header")
        data = json.loads("\n".join(lines[2:]))
    except (OSError, ValueError) as exc:
        raise Blocked("original skill receipt unreadable") from exc
    if (data.get("schema_version") != "OC_SWISS_CROP_HAIL_ORIGINAL_1_2_4_8KM_BINARY_SKILL_V0"
            or data.get("cross_validated_or_heldout") is not False):
        raise Blocked("wrong original in-sample skill receipt")
    rows = data.get("research_records")
    if not isinstance(rows, list) or len(rows) != 48:
        raise Blocked("incomplete original skill receipt")
    reference = {}
    for row in rows:
        if row.get("grid_resolution_km") != 1:
            continue
        key = (row.get("crop"), row.get("hazard"))
        if key in reference:
            raise Blocked("duplicate original 1 km skill family")
        reference[key] = row
    if set(reference) != {(crop, var) for crop in CROPS for var in THRESHOLDS}:
        raise Blocked("incomplete original 1 km skill families")
    return reference


def require_in_sample_parity(per_day, thresholds, n_cells, reference):
    """Exact contingency equality at every threshold, before holdout scoring."""
    if (reference.get("selected_event_count") != len(per_day)
            or reference.get("exposed_grid_centroids_per_event") != n_cells
            or reference.get("evaluated_binary_grid_event_cells") != len(per_day) * n_cells
            or reference.get("excluded_positive_gridded_event_cells") != 0):
        raise Blocked("historical 1 km evaluation population differs")
    scores = reference.get("scores")
    if not isinstance(scores, dict) or set(scores) != {str(t) for t in thresholds}:
        raise Blocked("historical 1 km threshold grid differs")
    for threshold in thresholds:
        key = str(threshold)
        expected = tuple(scores[key].get(k) for k in COUNT_KEYS)
        if any(type(n) is not int or n < 0 for n in expected):
            raise Blocked("invalid historical 1 km contingency counts")
        if _sum_counts([per_day[day][key] for day in per_day]) != expected:
            raise Blocked("historical 1 km contingency parity failed")


def _training_threshold(per_day, training_days, thresholds):
    training = {}
    for threshold in thresholds:
        counts = _sum_counts([per_day[day][str(threshold)] for day in training_days])
        score = _hss_exact(counts)
        if score is not None:
            training[threshold] = score
    if not training:
        raise Blocked("no defined training HSS for holdout fold")
    return max(training, key=lambda threshold: (training[threshold], -threshold))


def _year_holdout(per_day, thresholds, n_cells):
    """Group all selected event days in the same Gregorian year into one fold."""
    groups = {}
    for day in sorted(per_day):
        if type(day) is not int:
            raise Blocked("expected integer original event ordinal")
        try:
            year = date.fromordinal(day).year
        except (ValueError, OverflowError) as exc:
            raise Blocked("invalid original event ordinal") from exc
        groups.setdefault(year, []).append(day)
    if len(groups) < 2:
        raise Blocked("year holdout requires at least two selected event years")
    folds = []
    for year, heldout in groups.items():
        training_years = [y for y in groups if y != year]
        training_days = [day for y in training_years for day in groups[y]]
        best = _training_threshold(per_day, training_days, thresholds)
        counts = _sum_counts([per_day[day][str(best)] for day in heldout])
        if sum(counts) != len(heldout) * n_cells:
            raise Blocked("heldout year population does not conserve")
        folds.append({"heldout_year": year, "heldout_event_ordinals": heldout,
                      "training_years": training_years,
                      "training_event_count": len(training_days),
                      "selected_threshold": best, "heldout_metrics": contingency_metrics(*counts)})
    counts = _sum_counts([fold["heldout_metrics"] for fold in folds])
    if sum(counts) != len(per_day) * n_cells:
        raise Blocked("pooled heldout year population does not conserve")
    return {"grouping": "gregorian_year_of_selected_event_days",
            "folds": folds, "pooled_heldout_metrics": contingency_metrics(*counts),
            "complete_year_observation": False,
            "annual_frequency_validated": False, "independent_external_validation": False}


def event_holdout(crop, hazard, selected, observed, *, include_year_holdout=False, reference=None):
    """Tune HSS on other selected event days; score the excluded day once.

    Undefined training HSS is not a candidate. Exact-score ties select the
    smaller threshold. Pool held-out counts, not fold HSS averages.
    """
    if len(observed) < 2 or not len(selected):
        raise Blocked("holdout requires at least two selected event days and nonempty support")
    thresholds = THRESHOLDS[hazard["variable"]]
    dates = sorted(observed)
    per_day = {day: run_skill(crop, hazard, selected, {day: observed[day]})["threshold_metrics"]
               for day in dates}
    if reference is not None:
        require_in_sample_parity(per_day, thresholds, len(selected), reference)
    folds = []
    for day in dates:
        best = _training_threshold(per_day, [other for other in dates if other != day], thresholds)
        folds.append({"heldout_event_ordinal": day, "training_event_count": len(dates) - 1,
                      "selected_threshold": best, "heldout_metrics": per_day[day][str(best)]})
    counts = _sum_counts([fold["heldout_metrics"] for fold in folds])
    if sum(counts) != len(dates) * len(selected):
        raise Blocked("heldout population does not conserve")
    report = {"crop": crop, "hazard": hazard["variable"], "grid_resolution_km": 1,
            "folds": folds, "pooled_heldout_metrics": contingency_metrics(*counts),
            "historical_in_sample_contingency_parity": reference is not None,
            "selected_historical_event_days_only": True,
            "independent_external_validation": False, "annual_frequency_validated": False,
            "insured_loss_validated": False, "cat_model_admitted": False}
    if include_year_holdout:
        report["year_grouped_holdout"] = _year_holdout(per_day, thresholds, len(selected))
    return report


def run_local(pairs):
    if len(pairs) != len(SOURCE_ASSETS) or {a for a, _ in pairs} != set(SOURCE_ASSETS):
        raise Blocked("exact four original radar and crop data assets required")
    identity = verify_local(pairs)
    try:
        import h5py
        import numpy as np
    except ImportError as exc:
        raise Blocked("local holdout requires the reviewed scientific dependencies") from exc
    reference = load_1km_reference()
    sources = dict(pairs)
    results = []
    with (h5py.File(sources["radar_meshs_h5"], "r") as mesh,
          h5py.File(sources["radar_poh_h5"], "r") as poh,
          zipfile.ZipFile(sources["exposure_zip"]) as expzip,
          zipfile.ZipFile(sources["damage_zip"]) as damagezip):
        hazards = (inspect_hazard(mesh, "MESHS"), inspect_hazard(poh, "POH"))
        a, b = hazards
        if a["dates"] != b["dates"] or any(not np.allclose(a[k], b[k], rtol=0, atol=1e-8) for k in ("lat", "lon")):
            raise Blocked("MESHS and POH original event/grid axes differ")
        exnames = archive_member_index(expzip.namelist(), "exposure")
        dmnames = archive_member_index(damagezip.namelist(), "damage")
        for crop in CROPS:
            with (open_member(expzip, exnames[f"exposure_CH_{crop}_1km.h5"]) as ex,
                  open_member(damagezip, dmnames[f"hail_damage_CH_{crop}_1km.h5"]) as dm):
                coords, observed, _ = exposure_and_observed(ex, dm, a["dates"])
            selected, _ = radar_to_exposure_centroids(a["lat"], a["lon"], coords)
            for hazard in hazards:
                results.append(event_holdout(
                    crop, hazard, selected, observed, include_year_holdout=True,
                    reference=reference[crop, hazard["variable"]]))
    return {"schema_version": "swiss-crop-hail-local-1km-event-holdout-v0",
            "source_identity": identity, "results": results,
            "provider_requests_performed": 0, "source_bytes_committed": False,
            "historical_2021_exposure_support_only": True, "cat_model_admitted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-file", action="append", required=True, metavar="ASSET=PATH")
    args = parser.parse_args()
    try:
        print(json.dumps(run_local(parse_local_files(args.local_file)), sort_keys=True))
    except (Blocked, OSError, KeyError) as exc:
        parser.exit(2, f"BLOCKED: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
