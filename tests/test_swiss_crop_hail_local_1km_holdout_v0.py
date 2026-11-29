# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic tests: no original provider files or network required."""
import builtins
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

    def test_missing_local_sources_block_before_verification(self):
        with patch.object(subject, "verify_local") as verify, patch.object(
                builtins, "__import__", side_effect=AssertionError("unexpected import")):
            with self.assertRaisesRegex(subject.Blocked, "exact four"):
                subject.run_local(())
            verify.assert_not_called()


if __name__ == "__main__":
    unittest.main()
