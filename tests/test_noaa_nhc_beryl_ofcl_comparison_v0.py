# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from io import StringIO
import unittest

from research_runners.noaa_nhc_beryl_ofcl_comparison_v0 import collect, compare, valid_time


class PairedAdvisoryScopeTests(unittest.TestCase):
    def test_exact_synoptic_pairs_and_signed_intensity(self):
        forecasts = {("2024070700", 24): (271, -957, 75),
                     ("2024070700", 36): (293, -962, 75),
                     ("2024070712", 12): (271, -957, 65),
                     ("2024070712", 24): (293, -962, 70)}
        best = {("2024070800", 0): (271, -957, 60), ("2024070812", 0): (293, -962, 70)}
        result = compare(forecasts, best)
        self.assertEqual([x["signed_vmax_difference_kt"] for x in result], [15, 5, 5, 0])
        self.assertEqual([x["spherical_center_distance_km"] for x in result], [0, 0, 0, 0])
        self.assertEqual(valid_time("2024070712", 24), "2024070812")
        del best[("2024070812", 0)]
        with self.assertRaisesRegex(ValueError, "interpolation forbidden"):
            compare(forecasts, best)

    def test_ignores_analysis_row_and_rejects_duplicate_threshold(self):
        row = "AL,02,2024070700,03,OFCL,24,271N,957W,75,0,HU,34,NEQ\n"
        analysis = row.replace(",24,", ",3,")
        self.assertEqual(collect(StringIO(analysis + row), True),
                         {("2024070700",24): (271,-957,75)})
        with self.assertRaisesRegex(ValueError, "duplicate ATCF"):
            collect(StringIO(row + row), True)

    def test_rejects_conflicting_fixes_across_thresholds(self):
        first = "AL,02,2024070712,03,OFCL,12,271N,957W,75,0,HU,34,NEQ\n"
        second = first.replace(",34,", ",50,").replace(",75,", ",77,")
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            collect(StringIO(first + second), True)
