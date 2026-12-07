# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import unittest

from research_runners.ahr_building_damage_raters_v0 import R3_NONBUILDING, replay, summarize


class DamageRatings(unittest.TestCase):
    def test_explicit_d0_is_not_missing_or_not_a_building(self):
        r = summarize([("D0", "", R3_NONBUILDING, "", "")])
        self.assertEqual(r["rater_token_counts"]["DmgGrd_R1"], {"D0": 1})
        self.assertEqual(r["rater_token_counts"]["DmgGrd_R2"], {"missing": 1})
        self.assertEqual(r["rater_token_counts"]["DmgGrd_R3"], {"not_a_building": 1})
        self.assertEqual(r["buildings_by_number_of_direct_ordinal_ratings"], {1: 1})
        self.assertFalse(r["model_input_approved"])

    def test_later_demolition_stays_distinct_from_direct_d5_d6(self):
        r = summarize([("D6", "D5b", "D5", "A", "1")])
        self.assertEqual(r["buildings_by_number_of_direct_ordinal_ratings"], {2: 1})
        self.assertEqual(r["rater_2_later_demolition_flag_count"], 1)
        self.assertEqual(r["analysed_flag_count"], 1)

    def test_unknown_codes_and_disallowed_rater_demolition_rejected(self):
        for row in [("D5b", "D6", "D6", "", ""), ("", "unknown", "", "", ""),
                    ("", "", "D1", "yes", ""), ("", "", "D1", "", "true")]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])

    def test_other_archive_rejected_before_decode(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            replay(b"not the dataset")
