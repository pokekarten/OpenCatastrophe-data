# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic LCDv2 coverage controls, without provider calls."""
import unittest
from urllib.parse import parse_qs, urlsplit

from research_runners.noaa_asheville_helene_hourly_support_v0 import diagnose, source_url

HEADER = b"STATION,DATE,REPORT_TYPE,SOURCE,HourlyPrecipitation\n"
BASE = b"USW00003812,2024-09-27T"


class HourlySupportTests(unittest.TestCase):
    def test_numeric_zero_trace_blank_absent_and_special_are_not_equivalent(self):
        rows = [b"01:54:00,FM-15,343,0.0", b"02:54:00,FM-15,343,T",
                b"03:54:00,FM-15,223,", b"03:36:00,FM-16,343,7.0"]
        r = diagnose(HEADER + b"".join(BASE + row + b"\n" for row in rows))
        d = r["fm15_by_published_date"]["2024-09-27"]
        self.assertEqual((d["numeric_slots"], d["explicit_zero_slots"], d["trace_slots"],
                          d["blank_slots"], len(d["unreported_hour_labels"])), (1, 1, 1, 1, 21))
        self.assertEqual(d["numeric_subtotal_mm_not_daily_reconstruction"], "0.0")
        self.assertFalse(r["special_reports_summed"])
        self.assertFalse(r["event_total_reconstructed"])

    def test_duplicate_routine_hour_and_suspect_token_rejected(self):
        for rows in ([b"01:54:00,FM-15,343,1.1", b"01:52:00,FM-15,343,1.1"],
                     [b"01:54:00,FM-15,343,1.1s"]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                diagnose(HEADER + b"".join(BASE + row + b"\n" for row in rows))

    def test_query_is_bounded_to_station_days_and_hourly_precipitation(self):
        q = parse_qs(urlsplit(source_url()).query)
        self.assertEqual(q["stations"], ["USW00003812"])
        self.assertEqual(q["startDate"], ["2024-09-25"])
        self.assertEqual(q["endDate"], ["2024-09-27"])
        self.assertEqual(q["dataTypes"], ["HourlyPrecipitation"])
