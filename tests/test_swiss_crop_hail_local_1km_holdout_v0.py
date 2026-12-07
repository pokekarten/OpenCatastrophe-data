# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic tests: no original provider files or network required."""
import builtins
from datetime import date
import unittest
from unittest.mock import patch

from research_runners import swiss_crop_hail_local_1km_holdout_v0 as subject
from tests.test_swiss_crop_hail_original_1km_skill_pilot_v0 import FakeIntensity


class EventHoldoutTests(unittest.TestCase):
    def fixture(self):
        import numpy as np
        hazard = {"variable": "MESHS", "dates": (100, 200, 300),
                  "csr": FakeIntensity([[20, 30, 0], [20, 30, 0], [20, 30, 0]])}
        observed = {100: np.asarray([True, True, False]),
                    200: np.asarray([False, True, False]),
                    300: np.asarray([False, True, False])}
        return hazard, np.arange(3), observed

    def test_training_excludes_heldout_event_and_counts_conserve(self):
        hazard, selected, observed = self.fixture()
        report = subject.event_holdout("wheat", hazard, selected, observed)
        self.assertEqual([f["selected_threshold"] for f in report["folds"]], [30, 20, 20])
        self.assertTrue(all(f["training_event_count"] == 2 for f in report["folds"]))
        self.assertEqual([report["pooled_heldout_metrics"][k] for k in subject.COUNT_KEYS], [3, 2, 1, 3])
        self.assertFalse(report["independent_external_validation"])
        self.assertFalse(report["cat_model_admitted"])

    def test_exact_tie_chooses_lower_threshold(self):
        hazard, selected, observed = self.fixture()
        hazard["csr"] = FakeIntensity([[60, 60, 0]] * 3)
        report = subject.event_holdout("wheat", hazard, selected, observed)
        self.assertEqual([f["selected_threshold"] for f in report["folds"]], [20] * 3)

    def test_one_event_or_empty_support_blocks(self):
        hazard, selected, observed = self.fixture()
        for selection, days in ((selected, {100: observed[100]}), ([], observed)):
            with self.assertRaises(subject.Blocked):
                subject.event_holdout("wheat", hazard, selection, days)

    def test_grouped_year_excludes_all_days_and_conserves_counts(self):
        import numpy as np
        days = tuple(date(y, 6, d).toordinal() for y, d in ((2017, 1), (2017, 2), (2019, 1), (2021, 1)))
        hazard = {"variable": "MESHS", "dates": days,
                  "csr": FakeIntensity([[20, 30, 0]] * 4)}
        observed = {day: np.asarray([i < 2, True, False]) for i, day in enumerate(days)}
        report = subject.event_holdout("wheat", hazard, np.arange(3), observed,
                                      include_year_holdout=True)["year_grouped_holdout"]
        folds = report["folds"]
        self.assertEqual([f["heldout_year"] for f in folds], [2017, 2019, 2021])
        self.assertEqual([f["selected_threshold"] for f in folds], [30, 20, 20])
        self.assertEqual(folds[0]["heldout_event_ordinals"], list(days[:2]))
        self.assertEqual([f["training_event_count"] for f in folds], [2, 3, 3])
        self.assertTrue(all(f["heldout_year"] not in f["training_years"] for f in folds))
        self.assertEqual([report["pooled_heldout_metrics"][k] for k in subject.COUNT_KEYS], [4, 2, 2, 4])
        self.assertEqual(report["threshold_stability"]["fold_count"], 3)
        self.assertEqual(report["threshold_stability"]["selected_threshold_frequency"]["20"], 2)
        self.assertFalse(report["complete_year_observation"])
        self.assertFalse(report["annual_frequency_validated"])
        # Changing held-out truth cannot change its training-selected threshold.
        for day in days[:2]:
            observed[day] = np.asarray([False, True, False])
        modified = subject.event_holdout("wheat", hazard, np.arange(3), observed,
                                        include_year_holdout=True)["year_grouped_holdout"]
        self.assertEqual(modified["folds"][0]["selected_threshold"], folds[0]["selected_threshold"])

    def test_year_group_requires_multiple_valid_years(self):
        for days, reason in (({100: {}, 200: {}}, "at least two"),
                             ({0: {}, 100: {}}, "invalid original"),
                             ({1.5: {}, 100: {}}, "integer original")):
            with self.subTest(days=days), self.assertRaisesRegex(subject.Blocked, reason):
                subject._year_holdout(days, (20,), 1)

    def test_reference_covers_all_original_1km_families(self):
        reference = subject.load_1km_reference()
        self.assertEqual(len(reference), 12)
        for (crop, hazard), row in reference.items():
            # Reuse actual published aggregate counts, not invented source data.
            self.assertEqual(row["crop"], crop)
            self.assertEqual(set(row["scores"]), {str(t) for t in subject.THRESHOLDS[hazard]})
            for score in row["scores"].values():
                self.assertEqual(sum(score[k] for k in subject.COUNT_KEYS),
                                 row["evaluated_binary_grid_event_cells"])

    def test_parity_requires_exact_counts_not_just_population(self):
        hazard, selected, observed = self.fixture()
        scores = subject.run_skill("wheat", hazard, selected, observed)["threshold_metrics"]
        reference = {"selected_event_count": 3, "exposed_grid_centroids_per_event": 3,
                     "evaluated_binary_grid_event_cells": 9,
                     "excluded_positive_gridded_event_cells": 0, "scores": scores}
        report = subject.event_holdout("wheat", hazard, selected, observed, reference=reference)
        self.assertTrue(report["historical_in_sample_contingency_parity"])
        wrong = dict(reference, selected_event_count=2)
        with self.assertRaisesRegex(subject.Blocked, "population differs"):
            subject.event_holdout("wheat", hazard, selected, observed, reference=wrong)
        scores["20"]["hits"] -= 1
        scores["20"]["misses"] += 1
        with self.assertRaisesRegex(subject.Blocked, "contingency parity failed"):
            subject.event_holdout("wheat", hazard, selected, observed, reference=reference)

    def test_multiresolution_reference_and_excluded_counts(self):
        rows = subject.load_reference()
        self.assertEqual(len(rows), 48)
        for var in subject.THRESHOLDS:
            self.assertEqual(sum(row["excluded_positive_gridded_event_cells"]
                                 for (_, hazard, _), row in rows.items() if hazard == var), 550)

    def test_coarse_parity_preserves_excluded_observations(self):
        hazard, selected, observed = self.fixture()
        scores = subject.run_skill("wheat", hazard, selected, observed)["threshold_metrics"]
        reference = {"selected_event_count": 3, "exposed_grid_centroids_per_event": 3,
                     "evaluated_binary_grid_event_cells": 9,
                     "excluded_positive_gridded_event_cells": 7, "scores": scores}
        report = subject.event_holdout("wheat", hazard, selected, observed,
                                      resolution_km=2, excluded=7, reference=reference)
        self.assertEqual(report["grid_resolution_km"], 2)
        self.assertEqual(report["excluded_positive_gridded_event_cells"], 7)
        self.assertTrue(report["outside_support_positives_not_scored"])
        with self.assertRaisesRegex(subject.Blocked, "population differs"):
            subject.event_holdout("wheat", hazard, selected, observed,
                                  resolution_km=2, excluded=0, reference=reference)
        with self.assertRaisesRegex(subject.Blocked, "invalid excluded"):
            subject.event_holdout("wheat", hazard, selected, observed, excluded=7)

    def test_stability_and_all_fixed_threshold_baselines(self):
        hazard, selected, observed = self.fixture()
        report = subject.event_holdout("wheat", hazard, selected, observed)
        stats = report["threshold_stability"]
        self.assertEqual(stats["selected_threshold_frequency"], {"20": 2, "30": 1, "40": 0, "60": 0})
        self.assertEqual(stats["distinct_selected_thresholds"], 2)
        self.assertEqual((stats["min_selected_threshold"], stats["max_selected_threshold"]), (20, 30))
        self.assertEqual(stats["defined_hss_fold_count"], 3)
        self.assertTrue(stats["range_is_not_a_confidence_interval"])
        self.assertFalse(stats["independent_fold_samples"])
        self.assertEqual(report["threshold_unit"], "mm")
        self.assertEqual(report["fixed_threshold_selected_event_baselines"],
                         subject.run_skill("wheat", hazard, selected, observed)["threshold_metrics"])
        self.assertTrue(report["baseline_threshold_not_selected_on_heldout_truth"])

    def test_stability_retains_undefined_hss_without_inventing_zero(self):
        undefined = subject.contingency_metrics(0, 0, 0, 5)
        defined = subject.contingency_metrics(0, 1, 1, 0)
        folds = [{"selected_threshold": 20, "heldout_metrics": undefined},
                 {"selected_threshold": 30, "heldout_metrics": defined}]
        summary = subject._fold_stability(folds, (20, 30))
        self.assertEqual(summary["undefined_hss_fold_count"], 1)
        self.assertEqual(summary["min_defined_fold_hss"], -1)
        self.assertEqual(summary["max_defined_fold_hss"], -1)
        only_undefined = subject._fold_stability(folds[:1], (20, 30))
        self.assertEqual(only_undefined["defined_hss_fold_count"], 0)
        self.assertIsNone(only_undefined["min_defined_fold_hss"])
        self.assertIsNone(only_undefined["max_defined_fold_hss"])

    def test_missing_local_sources_block_before_verification(self):
        with patch.object(subject, "verify_local") as verify, patch.object(
                builtins, "__import__", side_effect=AssertionError("unexpected import")):
            with self.assertRaisesRegex(subject.Blocked, "exact four"):
                subject.run_local(())
            verify.assert_not_called()


if __name__ == "__main__":
    unittest.main()
