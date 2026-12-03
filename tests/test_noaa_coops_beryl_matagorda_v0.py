# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic verification, pairing and datum request controls."""
from copy import deepcopy
import unittest
from urllib.parse import parse_qs, urlsplit

from research_runners.noaa_coops_beryl_matagorda_v0 import compare, source_url

START, END = "2024-07-07 18:00", "2024-07-07 18:06"
O = {"metadata": {"id": "8773767"},
     "data": [{"t": t, "v": v, "q": "v", "f": "0,0,0,0"} for t,v in ((START,"0.842"),(END,"0.800"))]}
P = {"predictions": [{"t": t, "v": v} for t,v in ((START,"0.000"),(END,"-0.5"))]}


class MatagordaTests(unittest.TestCase):
    def test_matched_water_level_and_residual_peak_can_differ(self):
        r = compare(O, P, start=START, end=END)
        self.assertEqual(r["peak_water_level"]["utc"], START)
        self.assertEqual(r["peak_residual"]["utc"], END)
        self.assertEqual(r["peak_residual"]["observed_minus_prediction_m"], "1.300")

    def test_preliminary_missing_and_duplicate_rows_fail_closed(self):
        prelim = deepcopy(O)
        prelim["data"][0]["q"] = "p"
        duplicate = {"predictions": P["predictions"] + P["predictions"][:1]}
        for o,p in ((prelim,P), (O,duplicate), (O,{"predictions":P["predictions"][:1]})):
            with self.subTest(o=o,p=p), self.assertRaises(ValueError):
                compare(o,p,start=START,end=END)

    def test_products_use_identical_datum_and_time_with_interval_only_on_tide(self):
        w,p = [parse_qs(urlsplit(source_url(x)).query) for x in ("water_level","predictions")]
        for query in (w,p):
            self.assertEqual(query["station"], ["8773767"])
            self.assertEqual(query["datum"], ["MHHW"])
            self.assertEqual(query["time_zone"], ["gmt"])
        self.assertNotIn("interval", w)
        self.assertEqual(p["interval"], ["6"])
