# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline negative tests for OCRD receipt preflight (no network/Neon)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research"))
from ocrd_pair_receipt_preflight import validate

K = b"""fictional_source_building_location_count=10000
fictional_building_TIV_eur_reconciled=4826029500
original_fictional_OED_2025_source_zip_sha256="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
fictional_Kreis_count=53
original_historical_event_count=1
oasis_native_Kyrill_GUL_IL_RI_executed=false
distinct_original_rotated_XWS_grid_cells_used=79
"""
C = b"""public_2022_building_candidate_count=10000
fictional_building_tiv_eur=4826029500
source_original_2022_HU_derived_10k_archive_sha256="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
source_2022_NRW_counties=53
historical_2020_google_era5_hourly_gust_frames=96
public_2022_building_occupancy_as_of_2020_verified=false
source_2022_occupied_0p25deg_grid_cells=93
"""

class TestPairReceipt(unittest.TestCase):
    def test_baseline(self):
        result = validate(K, C)
        self.assertEqual(result["expected_rows_not_materialized"], 20000)
        self.assertEqual(result["status"], "receipt_consistency_only_no_row_join")

    def test_invalid_archive_digest_format(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", b"not-a-sha256"), C)

    def test_zero_grid_coverage(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"cells_used=79", b"cells_used=0"), C)

    def test_population_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"10000", b"9999"), C)

    def test_tiv_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"4826029500", b"4826029501"), C)

    def test_archive_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b'"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"', b'"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"'), C)

    def test_temporal_misclassification(self):
        with self.assertRaises(ValueError):
            validate(K, C.replace(b"verified=false", b"verified=true"))

    def test_native_loss_misclassification(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"executed=false", b"executed=true"), C)

if __name__ == "__main__":
    unittest.main()
