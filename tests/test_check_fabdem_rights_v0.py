# SPDX-License-Identifier: Apache-2.0
import unittest
from scripts.check_fabdem_rights_v0 import check


class TestRights(unittest.TestCase):
    def test_block_and_transitive_flag(self):
        g = {"entries": [{"candidate_id": "uk.bristol.fabdem.v1-2",
                          "access_class_hint": "noncommercial",
                          "note": "CC BY-NC-SA 4.0"}]}
        u = {"entries": [{"candidate_id": "x", "access_class_hint": "",
                          "note": "Includes FABDEM"}]}
        result = check(g, u)
        self.assertEqual(result["commercial_model_use"],
                         "BLOCKED_UNLESS_SEPARATE_LICENSE")
        self.assertEqual(result["derivative_candidates"][0]["candidate_id"], "x")

    def test_fail_closed_missing_source(self):
        with self.assertRaises(ValueError):
            check({"entries": []}, {"entries": []})

    def test_fail_closed_changed_rights(self):
        with self.assertRaises(ValueError):
            check({"entries": [{"candidate_id": "uk.bristol.fabdem.v1-2",
                                "access_class_hint": "open",
                                "note": "unverified"}]},
                  {"entries": []})


if __name__ == "__main__":
    unittest.main()
