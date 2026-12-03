# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic UTC endpoint, quality and source pin checks."""
from datetime import datetime, timedelta
import unittest

from research_runners import dwd_helgoland_feb2022_v0 as subject


def rows():
    return [["2115", (datetime(2022, 2, 18) + timedelta(minutes=10 * i)).strftime("%Y%m%d%H%M"),
             "3", "12.5", "3", "5", "250", "eor"] for i in range(289)]


class HelgolandTests(unittest.TestCase):
    def test_preceding_intervals_exclude_opening_stamp_include_final_stamp(self):
        data = rows()
        data[0][3] = "90"
        data[-1][3] = "31.1"
        got = subject.window(data)
        self.assertEqual(got["intervals"], 288)
        self.assertEqual(got["peak_fx_10_m_s"], "31.1")
        self.assertEqual(got["peak_interval_ends_utc_and_direction"],
                         [{"stamp_utc": "202202200000", "direction_deg": "250"}])

    def test_missing_is_not_calm_and_duplicate_is_rejected(self):
        data = rows()
        data[1][3] = "-999"
        got = subject.window(data)
        self.assertEqual((got["missing_fx_10"], got["observed_fx_10"]), (1, 287))
        self.assertEqual(got["peak_fx_10_m_s"], "12.5")
        data[2][1] = data[1][1]
        with self.assertRaisesRegex(ValueError, "missing, duplicated"):
            subject.window(data)

    def test_requires_ten_metres_through_both_days_and_exact_archives(self):
        text = ("header\n2115;Helgoland;7.89;54.17;4.36;10;20210728;20231027;"
                "Fixture sensor;synthetic;eor;\n")
        self.assertEqual(subject.instrument(text)["above_ground_m"], "10")
        for changed in (text.replace(";10;", ";20;"), text.replace("20231027", "20220218")):
            with self.assertRaisesRegex(ValueError, "10 m"):
                subject.instrument(changed)
        with self.assertRaisesRegex(ValueError, "pinned"):
            subject.replay(b"x" * subject.SIZE, b"x" * subject.META_SIZE)

    def test_thresholds_tied_peaks_and_unknown_peak_direction(self):
        data = rows()
        for i, gust in enumerate(("24.999", "25", "29.999", "30", "32.699", "32.7", "32.7"), 1):
            data[i][3] = gust
        data[7][6] = "-999"
        got = subject.window(data)
        self.assertEqual(got["counts_at_or_above_m_s"], {"25": 6, "30": 4, "32.7": 2})
        self.assertEqual(got["peak_fx_10_m_s"], "32.7")
        self.assertEqual(got["peak_interval_ends_utc_and_direction"], [
            {"stamp_utc": "202202180100", "direction_deg": "250"},
            {"stamp_utc": "202202180110", "direction_deg": None},
        ])

    def test_invalid_station_direction_and_empty_observation_window(self):
        for column, value, message in ((0, "2116", "station"), (6, "361", "direction"),
                                       (3, "Infinity", "speed"), (2, "?", "quality")):
            with self.subTest(column=column, value=value):
                data = rows()
                data[1][column] = value
                with self.assertRaisesRegex(ValueError, message):
                    subject.window(data)
        data = rows()
        for row in data:
            row[3] = "-999"
        with self.assertRaisesRegex(ValueError, "no valid FX_10"):
            subject.window(data)
