# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research_runners.nrw_ahr_reviewed_discharge_gap_v0 import inspect_archive, inspect_csv

HEADER = "station_name;station_no;dateTime;value[m³/s]\n"
STATION = "Ahrhütte-Neuhof;2718193000100;"
BEFORE = ("2021-07-14T00:50:00+01:00", "1.5")
AFTER = ("2021-07-17T01:00:00+01:00", "2")


def fixture(*rows):
    return (HEADER + "".join(f"{STATION}{at};{value}\n" for at, value in rows)).encode()


class ReviewedDischargeGapTests(unittest.TestCase):
    def test_gap_is_not_filled_and_offset_is_preserved(self):
        actual = inspect_csv(fixture(BEFORE, ("2021-07-14T00:51:00+01:00", "NA"), AFTER))
        self.assertEqual(actual["event_rows"], 0)
        self.assertEqual(actual["explicit_na_rows"], 1)
        self.assertIsNone(actual["nearest_row_before"]["value_m3_s"])
        self.assertEqual(actual["last_finite_before"]["at_utc"], "2021-07-13T23:50:00+00:00")
        self.assertEqual(actual["first_finite_after"]["at_utc"], "2021-07-17T00:00:00+00:00")
        self.assertFalse(actual["eligible_as_july_2021_event_holdout"])

    def test_counts_only_in_exact_half_open_window(self):
        actual = inspect_csv(fixture(BEFORE, ("2021-07-14T01:00:00+01:00", "0"), AFTER))
        self.assertEqual((actual["event_rows"], actual["event_finite_rows"]), (1, 1))
        self.assertFalse(actual["model_input_approved"])

    def test_bad_rows_are_rejected(self):
        for bad in (
            fixture(BEFORE, BEFORE, AFTER),
            fixture(BEFORE, ("2021-07-15T00:00:00", "NA"), AFTER),
            fixture(BEFORE, ("2021-07-15T00:00:00+02:00", "NA"), AFTER),
            fixture(BEFORE, ("2021-07-15T00:00:00+01:00", "NaN"), AFTER),
            fixture(BEFORE, ("2021-07-15T00:00:00+01:00", "-1"), AFTER),
            fixture(BEFORE, AFTER).replace(b"2718193000100", b"2718193000101"),
            fixture(BEFORE, AFTER).replace(b"dateTime", b"timestamp"),
            fixture(AFTER),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inspect_csv(bad)

    def test_rejects_unpinned_archive_before_unzip(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "not-original.zip"
            path.write_bytes(b"not original")
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                inspect_archive(path)


if __name__ == "__main__":
    unittest.main()
