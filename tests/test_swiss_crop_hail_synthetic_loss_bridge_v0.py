# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Independent arithmetic checks on invented CHF scenarios only."""
import unittest
from research_runners import swiss_crop_hail_synthetic_loss_bridge_v0 as subject


class SyntheticHailLossTests(unittest.TestCase):
    def fixture(self):
        return ([{"id": "SYNTH-1", "cell": "A", "crop": "wheat", "value_ct": 10000,
                  "deductible_ct": 1000, "limit_ct": 1500}],
                {"A": 30}, {"wheat": [(0, 0, 0), (30, 5000, 4000)]})

    def test_exact_expected_financial_loss_not_terms_on_mean(self):
        report = subject.scenario(*self.fixture())
        self.assertEqual(report["expected_ground_up_ct"], {"numerator": 2000, "denominator": 1})
        self.assertEqual(report["expected_insured_ct"], {"numerator": 750, "denominator": 1})
        for flag in ("realised_loss_samples", "vulnerability_calibrated", "annual_ep_authorized", "cat_model_admitted"):
            self.assertIs(report[flag], False)

    def test_zero_hazard_and_inclusive_threshold(self):
        positions, hazard, curves = self.fixture()
        for mm in (0, 29):
            hazard["A"] = mm
            self.assertEqual(subject.scenario(positions, hazard, curves)["expected_insured_ct"]["numerator"], 0)
        hazard["A"] = 30
        self.assertEqual(subject.scenario(positions, hazard, curves)["expected_insured_ct"]["numerator"], 750)

    def test_missing_hazard_duplicate_and_invalid_values(self):
        for defect in ("missing", "duplicate", "bool", "negative", "wrong_id", "curve", "range"):
            positions, hazard, curves = self.fixture()
            if defect == "missing": hazard.clear()
            if defect == "duplicate": positions.append(dict(positions[0]))
            if defect == "bool": positions[0]["value_ct"] = True
            if defect == "negative": positions[0]["deductible_ct"] = -1
            if defect == "wrong_id": positions[0]["id"] = "REAL-1"
            if defect == "curve": curves["wheat"].append((40, 1000, 4000))
            if defect == "range": hazard["A"] = 161
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                subject.scenario(positions, hazard, curves)

    def test_demo_exact_totals(self):
        report = subject.demo()
        self.assertEqual(report["total_synthetic_value_ct"], 30000000)
        self.assertEqual(report["expected_ground_up_ct"]["numerator"], 3000000)
        self.assertEqual(report["expected_insured_ct"]["numerator"], 1500000)


if __name__ == "__main__":
    unittest.main()
