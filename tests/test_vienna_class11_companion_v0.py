# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path
import tempfile
import unittest

from research_runners import vienna_class11_companion_v0 as companion


class CompanionTests(unittest.TestCase):
    def test_duplicates_not_assigned_or_used_in_differences(self):
        row = (1, 100, (0, 10, 0, 10))
        shifted = (1, 101, (0, 10, 0, 12))
        l = {(1, 1): [row], (1, 2): [row, row], (1, 3): [row]}
        r = {(1, 1): [shifted], (1, 2): [row], (1, 3): [row, row]}
        got = companion.comparison(l, r)
        self.assertEqual(got["one_to_one_pairs"], 1)
        self.assertEqual(got["excluded_ambiguous_keys"], 2)
        self.assertEqual(got["max_native_area_difference_square_units"], 1)
        self.assertEqual(got["max_native_envelope_difference_units"], 2)
        self.assertEqual(got["subclass_absent_or_unequal_pairs"], 0)

    def test_mismatch_and_absence_separated(self):
        row = (1, 100, (0, 10, 0, 10))
        with self.assertRaisesRegex(ValueError, "key sets differ"):
            companion.comparison({(1, 1): [row]}, {(1, 2): [row]})
        got = companion.comparison({(1, 1): [row]}, {(1, 1): [(None, *row[1:])]})
        self.assertEqual(got["subclass_absent_or_unequal_pairs"], 1)

    def test_wrong_bytes_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "foreign.zip"
            source.write_bytes(b"synthetic")
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                companion.exact_archive(source, companion.GPKG, root)
            self.assertEqual(list(root.iterdir()), [source])
