# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline contract regression for the two NRW 10k historical receipts."""
from pathlib import Path
import tomllib
import unittest

OBS = Path(__file__).resolve().parents[1] / "research" / "observations"
K = "xws_kyrill_2007_nrw_10k_fictional_hazard_join_receipt_v0.toml"
C = "ciara2020_nrw_hu22_10k_public_2022_2020_gust_counterfactual_receipt_v0.toml"

class NRWReceiptContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (OBS / K).open("rb") as f:
            cls.k = tomllib.load(f)
        with (OBS / C).open("rb") as f:
            cls.c = tomllib.load(f)

    def test_reference_aggregates_not_site_identity(self):
        self.assertEqual(self.k["fictional_source_building_location_count"], 10000)
        self.assertEqual(self.c["public_2022_building_candidate_count"], 10000)
        self.assertEqual(self.k["fictional_Kreis_count"], self.c["source_2022_NRW_counties"])
        self.assertEqual(self.k["fictional_building_TIV_eur_reconciled"], self.c["fictional_building_tiv_eur"])
        self.assertEqual(self.k["original_fictional_OED_2025_source_zip_sha256"], self.c["source_original_2022_HU_derived_10k_archive_sha256"])

    def test_nested_threshold_values_do_not_override_top_level(self):
        self.assertEqual(self.c["public_2022_building_candidate_count"], 10000)
        self.assertEqual(self.c["fictional_building_tiv_eur"], 4826029500)
        self.assertEqual(self.c["threshold_mps"]["40"]["public_2022_building_candidate_count"], 0)
        self.assertEqual(self.c["threshold_mps"]["40"]["fictional_building_tiv_eur"], 0)

    def test_threshold_monotonicity(self):
        previous = None
        for threshold in ("25", "30", "35", "40"):
            r = self.c["threshold_mps"][threshold]
            current = (r["public_2022_building_candidate_count"], r["fictional_building_tiv_eur"], r["occupied_grid_cells"])
            if previous is not None:
                self.assertTrue(all(a <= b for a, b in zip(current, previous)))
            previous = current
        self.assertLess(self.c["source_occupied_cell_96h_peak_gust_mps_max"], 35)
        self.assertGreater(self.c["source_occupied_cell_96h_peak_gust_mps_min"], 30)

    def test_operator_and_scientific_guards(self):
        self.assertEqual(self.k["distinct_original_rotated_XWS_grid_cells_used"], 79)
        self.assertEqual(self.c["source_2022_occupied_0p25deg_grid_cells"], 93)
        self.assertFalse(self.c["public_2022_building_occupancy_as_of_2020_verified"])
        self.assertFalse(self.k["actual_RV_insured_risks_or_addresses_observed"])
        self.assertFalse(self.c["German_wind_vulnerability_native_GUL_IL_RI_OEP_AEP_admitted"])
        self.assertFalse(self.k["gross_net_OEP_AEP_authorized"])

if __name__ == "__main__":
    unittest.main()
