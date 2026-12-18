#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded receipt preflight; does not establish row identity or original data."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import tomllib

# Reviewed aggregate scope; receipt claims do not verify original archive bytes.
REVIEWED_ARCHIVE_SHA256 = "5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757"
REVIEWED_TIV_EUR = 4_826_029_500

def _positive_int(value: object) -> bool:
    return type(value) is int and value > 0

def validate(kb: bytes, cb: bytes) -> dict:
    k, c = tomllib.loads(kb.decode()), tomllib.loads(cb.decode())
    archive_k = k["original_fictional_OED_2025_source_zip_sha256"]
    archive_c = c["source_original_2022_HU_derived_10k_archive_sha256"]
    checks = {
        "archive_hash_format": type(archive_k) is str and bool(re.fullmatch(r"[0-9a-f]{64}", archive_k)) and type(archive_c) is str and bool(re.fullmatch(r"[0-9a-f]{64}", archive_c)),
        "pinned_distinct_grid_coverage": type(k["distinct_original_rotated_XWS_grid_cells_used"]) is int and k["distinct_original_rotated_XWS_grid_cells_used"] == 79 and type(c["source_2022_occupied_0p25deg_grid_cells"]) is int and c["source_2022_occupied_0p25deg_grid_cells"] == 93,
        "population": type(k["fictional_source_building_location_count"]) is int and type(c["public_2022_building_candidate_count"]) is int and k["fictional_source_building_location_count"] == c["public_2022_building_candidate_count"] == 10000,
        "fictional_tiv": _positive_int(k["fictional_building_TIV_eur_reconciled"]) and _positive_int(c["fictional_building_tiv_eur"]) and k["fictional_building_TIV_eur_reconciled"] == c["fictional_building_tiv_eur"] == REVIEWED_TIV_EUR,
        "candidate_archive": archive_k == archive_c == REVIEWED_ARCHIVE_SHA256,
        "counties": type(k["fictional_Kreis_count"]) is int and type(c["source_2022_NRW_counties"]) is int and k["fictional_Kreis_count"] == c["source_2022_NRW_counties"] == 53,
        "event_support": type(k["original_historical_event_count"]) is int and k["original_historical_event_count"] == 1 and type(c["historical_2020_google_era5_hourly_gust_frames"]) is int and c["historical_2020_google_era5_hourly_gust_frames"] == 96,
        "counterfactual": type(c["public_2022_building_occupancy_as_of_2020_verified"]) is bool and not c["public_2022_building_occupancy_as_of_2020_verified"],
        "no_native_loss": type(k["oasis_native_Kyrill_GUL_IL_RI_executed"]) is bool and not k["oasis_native_Kyrill_GUL_IL_RI_executed"],
    }
    if not all(checks.values()):
        raise ValueError("receipt mismatch: " + ", ".join(x for x, ok in checks.items() if not ok))
    return {
        "schema": "ocrd-pair-receipt-preflight-v0",
        "status": "receipt_consistency_only_no_row_join",
        "checks": checks,
        "expected_rows_not_materialized": 20000,
        "kyrill_grid_cells": k["distinct_original_rotated_XWS_grid_cells_used"],
        "ciara_grid_cells": c["source_2022_occupied_0p25deg_grid_cells"],
        "source_sha256": {"kyrill_receipt": hashlib.sha256(kb).hexdigest(),
                          "ciara_receipt": hashlib.sha256(cb).hexdigest()},
        "limitations": [
            "Original archive bytes are not read or verified by the receipt check",
            "No proof of shared stable building IDs from aggregate receipts",
            "XWS rotated grid and ERA5 0.25 degree grid are distinct operators",
            "2022 building candidates with 2007/2020 weather are counterfactual",
            "No original row materialization, loss estimate or model admission",
        ],
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kyrill", type=Path, default=Path("research/observations/xws_kyrill_2007_nrw_10k_fictional_hazard_join_receipt_v0.toml"))
    parser.add_argument("--ciara", type=Path, default=Path("research/observations/ciara2020_nrw_hu22_10k_public_2022_2020_gust_counterfactual_receipt_v0.toml"))
    args = parser.parse_args()
    print(json.dumps(validate(args.kyrill.read_bytes(), args.ciara.read_bytes()), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
