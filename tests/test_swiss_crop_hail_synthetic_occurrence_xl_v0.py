# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exact synthetic occurrence distribution regression, no provider inputs."""
from fractions import Fraction
import unittest
from research_runners import swiss_crop_hail_synthetic_occurrence_xl_v0 as subject


def fraction(row):
    return Fraction(row["numerator"], row["denominator"])


class SyntheticOccurrenceTests(unittest.TestCase):
    def test_demo_distribution_and_nonlinear_cession(self):
        report = subject.demo()
        rows = report["outcomes"]
        self.assertEqual([fraction(r["probability"]) for r in rows],
                         [Fraction(3, 8), Fraction(3, 8), Fraction(1, 8), Fraction(1, 8)])
        self.assertEqual([fraction(r["insured_ct"]) for r in rows], [0, 1500000, 3000000, 4500000])
        self.assertEqual([fraction(r["ceded_ct"]) for r in rows], [0, 0, 1000000, 1500000])
        self.assertEqual(fraction(report["expected"]["insured_ct"]), 1500000)
        self.assertEqual(fraction(report["expected"]["ceded_ct"]), 312500)
        self.assertEqual(fraction(report["expected"]["net_ct"]), 1187500)
        self.assertFalse(report["annual_ep_authorized"])
        self.assertTrue(report["conditional_independence_assumed"])

    def fixture(self, n=2):
        positions = [{"id": f"SYNTH-{i}", "cell": "A", "crop": "wheat", "value_ct": 1,
                      "deductible_ct": 0, "limit_ct": 1} for i in range(n)]
        return positions, {"A": 30}, {"wheat": [(0, 0, 0), (30, 5000, 5000)]}

    def test_equal_joint_states_merge_and_fractional_centimes_conserve(self):
        result = subject.occurrence_xl(*self.fixture(), attachment_ct=0, limit_ct=1)
        self.assertEqual([fraction(r["probability"]) for r in result["outcomes"]],
                         [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)])
        self.assertEqual([fraction(r["insured_ct"]) for r in result["outcomes"]], [0, Fraction(1, 2), 1])
        self.assertEqual(fraction(result["expected"]["ceded_ct"]), Fraction(1, 2))
        self.assertEqual(fraction(result["expected"]["net_ct"]), 0)

    def test_zero_and_certain_damage(self):
        positions, hazard, curves = self.fixture()
        for p, expected in ((0, 0), (10000, 1)):
            curves["wheat"][-1] = (30, p, 5000)
            result = subject.occurrence_xl(positions, hazard, curves, attachment_ct=0, limit_ct=0)
            self.assertEqual(len(result["outcomes"]), 1)
            self.assertEqual(fraction(result["outcomes"][0]["probability"]), 1)
            self.assertEqual(fraction(result["expected"]["net_ct"]), expected)

    def test_bounds_and_existing_validation(self):
        for positions, hazard, curves, attachment, limit in [
            (*self.fixture(13), 0, 1), (*self.fixture(), -1, 1), (*self.fixture(), 0, True),
            (self.fixture()[0], {}, self.fixture()[2], 0, 1),
        ]:
            with self.assertRaises(ValueError):
                subject.occurrence_xl(positions, hazard, curves, attachment_ct=attachment, limit_ct=limit)

    def test_maximum_distinct_states_and_order_invariance(self):
        positions, hazard, curves = self.fixture(12)
        for i, row in enumerate(positions):
            row["value_ct"] = 2 ** (i + 1)
            row["limit_ct"] = row["value_ct"]
        report = subject.occurrence_xl(positions, hazard, curves, attachment_ct=100, limit_ct=100)
        self.assertEqual(len(report["outcomes"]), 4096)
        self.assertEqual(sum(fraction(r["probability"]) for r in report["outcomes"]), 1)
        self.assertEqual(report, subject.occurrence_xl(positions[::-1], hazard, curves,
                                                       attachment_ct=100, limit_ct=100))


if __name__ == "__main__":
    unittest.main()
