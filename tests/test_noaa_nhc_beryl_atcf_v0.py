# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic ATCF minute, threshold and quadrant controls."""
import unittest

from research_runners.noaa_nhc_beryl_atcf_v0 import parse, summarize

SAMPLE = (
    "AL,02,2024070808,40,BEST,0,180N,0700W,75,980,HU,34,NEQ,40,41,20,10\n"
    "AL,02,2024070808,40,BEST,0,180N,0700W,75,980,HU,64,NEQ,20,21,0,0\n"
)


class BerylTests(unittest.TestCase):
    def test_minute_preserved_and_quadrants_are_not_circles(self):
        r = summarize(SAMPLE)
        self.assertEqual(r["texas_landfall_utc"], "2024-07-08T08:40:00Z")
        self.assertEqual(r["texas_landfall_center_lat_lon_degrees"], [18.0, -70.0])
        self.assertEqual(r["texas_landfall_quadrant_radii_nm"]["64"], (20, 21, 0, 0))
        self.assertFalse(r["wind_footprint_validated"])

    def test_synoptic_blank_minute_and_placeholder_do_not_emit_zero_radii(self):
        t = "AL,02,2024070806,,BEST,0,180N,0700W,30,980,TD,0,,0,0,0,0\n"
        pts, c = parse(t)
        self.assertIsNone(pts["2024-07-08T06:00:00Z"][1][0])
        self.assertEqual(c[0], 1)

    def test_duplicate_mislabeled_forecast_or_non_nested_radius_rejected(self):
        for case in (SAMPLE+SAMPLE, SAMPLE.replace("BEST", "OFCL"),
                     SAMPLE.replace("20,21,0,0", "50,21,0,0")):
            with self.subTest(case=case), self.assertRaises(ValueError):
                parse(case)
