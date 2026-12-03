# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from decimal import Decimal
import unittest

from research_runners.usdm_kern_2022_q3_area_v0 import DATES, parse, reconcile, summarize


def synthetic(*values):
    return tuple(map(Decimal, values))


class USDMAreaViewsTests(unittest.TestCase):
    def test_rounding_and_interval_clipping(self):
        cumulative = synthetic("0","100","100","100","90.50","80.10")
        categorical = synthetic("0","0","0","9.49","10.40","80.10")
        self.assertEqual(reconcile(cumulative, categorical, 471),
                         (Decimal("470.60"), Decimal("470.57")))
        result = summarize(dict.fromkeys(DATES,cumulative), dict.fromkeys(DATES,categorical),
                           dict.fromkeys(DATES,471))
        self.assertEqual(result["weeks"][0]["map_date"], "2022-06-28")
        self.assertEqual(result["weeks"][0]["days_in_requested_window"], 4)
        self.assertEqual(result["weeks"][-1]["days_in_requested_window"], 4)
        self.assertEqual(result["total_valid_days_in_window"], 92)

    def test_rejects_non_nested_inconsistent_and_misreported(self):
        c = synthetic("0","100","100","100","90","80")
        k = synthetic("0","0","0","10","10","80")
        for bad_c,bad_k,d in (
            (synthetic("0","100","99","100","90","80"), k, 470),
            (c,synthetic("0","0","0","9","11","80"),470),
            (c,k,471),
        ):
            with self.assertRaises(ValueError):
                reconcile(bad_c,bad_k,d)

    def test_exact_week_key_and_county_identity(self):
        rows = [f"CA,Kern County,06029,{week:%Y%m%d},470" for week in sorted(DATES)]
        header = "State,County,FIPS,MapDate,DSCI\n"
        self.assertEqual(len(parse(header + "\n".join(rows), "dsci")), 14)
        for bad in (rows[:-1], rows + rows[:1],
                    [rows[0].replace("06029", "06039"), *rows[1:]]):
            with self.assertRaises(ValueError):
                parse(header + "\n".join(bad), "dsci")
