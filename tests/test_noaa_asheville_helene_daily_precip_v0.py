# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline synthetic controls for the pinned NOAA station-day replay."""
import unittest
from urllib.parse import parse_qs, urlsplit

from research_runners.noaa_asheville_helene_daily_precip_v0 import (
    DAYS,
    STATION,
    diagnose,
    source_url,
)


def records():
    return ["STATION,DATE,PRCP,PRCP_ATTRIBUTES\n"] + [
        f'{STATION},{day},{index}.1,",,W,2400"\n' for index, day in enumerate(DAYS)
    ]


class DailyPrecipTests(unittest.TestCase):
    def test_exact_decimal_sum_but_no_subdaily_coverage(self):
        result = diagnose("".join(records()).encode())
        self.assertEqual(result["event_window_reported_date_sum_mm"], "6.3")
        self.assertFalse(result["subdaily_coverage_proven"])
        self.assertFalse(result["helene_only_attribution_proven"])

    def test_missing_duplicate_flag_wrong_unit_shape_and_missing_value(self):
        rows = records()
        for candidate in (
            rows[:-1],
            rows + rows[-1:],
            [*rows[:-1], rows[-1].replace(",,W", ",X,W")],
            [*rows[:-1], rows[-1].replace("5.1", "5.11")],
            [*rows[:-1], rows[-1].replace("5.1", "")],
        ):
            with self.subTest(candidate=candidate[-1]), self.assertRaises(ValueError):
                diagnose("".join(candidate).encode())

    def test_url_is_single_station_and_metric(self):
        query = parse_qs(urlsplit(source_url()).query)
        self.assertEqual(query["stations"], [STATION])
        self.assertEqual(query["dataTypes"], ["PRCP"])
        self.assertEqual(query["units"], ["metric"])
