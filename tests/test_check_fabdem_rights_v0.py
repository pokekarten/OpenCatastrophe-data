# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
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


    def test_duplicate_gis(self):
        entry = {"candidate_id": "uk.bristol.fabdem.v1-2",
                 "access_class_hint": "noncommercial", "note": ""}
        with self.assertRaisesRegex(ValueError, "Duplicate candidate ID in GIS"):
            check({"entries": [entry, dict(entry)]}, {"entries": []})

    def test_duplicate_upstream(self):
        entry = {"candidate_id": "x", "note": "Includes FABDEM"}
        with self.assertRaisesRegex(ValueError, "Duplicate candidate ID in upstream"):
            check({"entries": []}, {"entries": [entry, dict(entry)]})

    def test_duplicate_across_inventories(self):
        entry = {"candidate_id": "x"}
        with self.assertRaisesRegex(ValueError, "Duplicate candidate IDs across inventories"):
            check({"entries": [entry]}, {"entries": [dict(entry)]})

    def test_blank_id(self):
        with self.assertRaisesRegex(ValueError, "Invalid candidate ID"):
            check({"entries": [{"candidate_id": " "}]}, {"entries": []})


if __name__ == "__main__":
    unittest.main()
