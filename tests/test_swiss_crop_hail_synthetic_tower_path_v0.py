# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Fictional CHF event-path and tower arithmetic regressions."""
from fractions import Fraction
import unittest
from research_runners import swiss_crop_hail_synthetic_tower_path_v0 as subject
from research_runners.swiss_crop_hail_synthetic_occurrence_xl_v0 import demo as occurrence_demo


def f(row, key):
    return Fraction(**row[key])


class SyntheticTowerPathTests(unittest.TestCase):
    def layer(self):
        return {"attachment_ct": 10, "limit_ct": 20, "reinstatements": 1,
                "base_premium_ct": 5, "rate_bps": 10000}

    def test_demo_conservation_and_exhaustion(self):
        result = subject.demo()
        self.assertEqual(f(result, "insured_ct"), 12000000)
        self.assertEqual(f(result, "ceded_ct"), 5000000)
        self.assertEqual(f(result, "net_ct"), 7000000)
        self.assertEqual(f(result, "ri_premium_ct"), 300000)
        self.assertEqual([f(e, "ceded_ct") for e in result["events"]], [3500000, 1500000, 0])
        self.assertFalse(result["annual_ep_authorized"])

    def test_partial_reinstatement_and_exact_premium(self):
        events = [{"day": i, "realised_insured_ct": value}
                  for i, value in enumerate((30, Fraction(21, 2), 30), 1)]
        result = subject.tower_path(events, [self.layer()])
        self.assertEqual(f(result, "ceded_ct"), 40)
        self.assertEqual(f(result, "ri_premium_ct"), 5)
        self.assertEqual(f(result["events"][1]["layers"][0], "incremental_ri_premium_ct"), Fraction(1, 8))
        self.assertEqual(f(result["events"][2]["layers"][0], "remaining_capacity_ct"), 0)

    def test_selects_outcome_not_expectation_or_prior_net(self):
        report = occurrence_demo()
        self.assertEqual(subject.choose_outcome(report, 3), 4500000)
        for bad in (-1, 4, True):
            with self.assertRaises(ValueError):
                subject.choose_outcome(report, bad)
        with self.assertRaises(ValueError):
            subject.choose_outcome(dict(report, currency="EUR"), 3)

    def test_rejects_bad_order_overlap_and_mean_shape(self):
        layer = self.layer()
        event = {"day": 1, "realised_insured_ct": 30}
        for events, layers in (([event, event], [layer]), ([event], [layer, layer]),
                               ([{"day": 1, "expected_insured_ct": 30}], [layer]),
                               ([dict(event, realised_insured_ct=True)], [layer]),
                               ([dict(event, day=367)], [layer]),
                               ([event], [dict(layer, limit_ct=0)])):
            with self.assertRaises(ValueError):
                subject.tower_path(events, layers)

    def test_no_reinstatement_and_gap(self):
        layer = dict(self.layer(), reinstatements=0)
        result = subject.tower_path([{"day": 1, "realised_insured_ct": 5},
                                     {"day": 2, "realised_insured_ct": 50},
                                     {"day": 3, "realised_insured_ct": 50}], [layer])
        self.assertEqual(f(result, "ceded_ct"), 20)
        self.assertEqual(f(result, "ri_premium_ct"), 0)
        self.assertEqual(f(result, "net_ct"), 85)


if __name__ == "__main__":
    unittest.main()
