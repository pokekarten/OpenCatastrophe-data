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
original_fictional_OED_2025_source_zip_sha256="5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757"
fictional_Kreis_count=53
original_historical_event_count=1
oasis_native_Kyrill_GUL_IL_RI_executed=false
distinct_original_rotated_XWS_grid_cells_used=79
"""
C = b"""public_2022_building_candidate_count=10000
fictional_building_tiv_eur=4826029500
source_original_2022_HU_derived_10k_archive_sha256="5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757"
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
            validate(K.replace(b"5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757", b"not-a-sha256"), C)

    def test_zero_grid_coverage(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"cells_used=79", b"cells_used=0"), C)

    def test_nonzero_grid_coverage_drift(self):
        for altered_k, altered_c in ((K.replace(b"cells_used=79", b"cells_used=78"), C), (K, C.replace(b"grid_cells=93", b"grid_cells=94"))):
            with self.subTest(k=altered_k, c=altered_c):
                with self.assertRaises(ValueError):
                    validate(altered_k, altered_c)

    def test_numeric_receipt_fields_reject_booleans_and_floats(self):
        invalid_pairs = (
            (K.replace(b"cells_used=79", b"cells_used=true"), C),
            (K.replace(b"original_historical_event_count=1", b"original_historical_event_count=true"), C),
            (K.replace(b"4826029500", b"4826029500.0"), C),
            (K, C.replace(b"source_2022_occupied_0p25deg_grid_cells=93", b"source_2022_occupied_0p25deg_grid_cells=93.0")),
        )
        for invalid_k, invalid_c in invalid_pairs:
            with self.subTest(k=invalid_k, c=invalid_c):
                with self.assertRaises(ValueError):
                    validate(invalid_k, invalid_c)

    def test_provenance_flags_require_boolean_literals(self):
        invalid_c = C.replace(b"verified=false", b"verified=0")
        with self.assertRaises(ValueError):
            validate(K, invalid_c)

    def test_population_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"10000", b"9999"), C)

    def test_tiv_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"4826029500", b"4826029501"), C)

    def test_archive_mismatch(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b'"5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757"', b'"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"'), C)

    def test_correlated_archive_substitution_is_not_original_evidence(self):
        original = b"5b0055ce71314f7d7baf4f67008cd4abba3df28a4bce0690bbe9521a3cc35757"
        for substitute in (b"0" * 64, b"f" * 64):
            with self.subTest(substitute=substitute), self.assertRaisesRegex(ValueError, "candidate_archive"):
                validate(K.replace(original, substitute), C.replace(original, substitute))

    def test_correlated_tiv_change_is_not_the_reviewed_roster(self):
        for substitute in (b"4826029501", b"4826029499"):
            with self.subTest(substitute=substitute), self.assertRaisesRegex(ValueError, "fictional_tiv"):
                validate(K.replace(b"4826029500", substitute), C.replace(b"4826029500", substitute))

    def test_temporal_misclassification(self):
        with self.assertRaises(ValueError):
            validate(K, C.replace(b"verified=false", b"verified=true"))

    def test_native_loss_misclassification(self):
        with self.assertRaises(ValueError):
            validate(K.replace(b"executed=false", b"executed=true"), C)

if __name__ == "__main__":
    unittest.main()
