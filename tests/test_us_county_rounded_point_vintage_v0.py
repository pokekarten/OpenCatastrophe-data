# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from decimal import Decimal as D
from pathlib import Path
import os
import unittest

from research_runners.us_county_rounded_point_vintage_v0 import audit, match_rounded_point
try:
    from shapely.geometry import box
except ImportError:
    box = None

@unittest.skipIf(box is None, "optional reviewed geometry runtime unavailable")
class RoundedCountyTest(unittest.TestCase):
    def test_unique_envelope(self):
        self.assertEqual(match_rounded_point(D("1.50"), D("1.50"), {"a": box(1,1,2,2)}), {"candidates":["a"],"conditional_county":"a"})

    def test_boundary_and_partial(self):
        geos={"a":box(0,0,1,1), "b":box(1,0,2,1)}
        self.assertEqual(match_rounded_point(D("1.00"),D("0.50"),geos), {"candidates":["a","b"],"conditional_county":None})
        self.assertEqual(match_rounded_point(D("0.00"),D("0.50"),geos), {"candidates":["a"],"conditional_county":None})

    def test_precision_and_no_hit(self):
        with self.assertRaises(ValueError):
            match_rounded_point(D("1.001"),D("1.50"),{"a":box(1,1,2,2)})
        self.assertIsNone(match_rounded_point(D("5.00"),D("5.00"),{"a":box(1,1,2,2)})["conditional_county"])

    @unittest.skipUnless(os.environ.get("TIGER_VINTAGE_ROOT"), "local original files not present")
    def test_actual_originals(self):
        root=Path(os.environ["TIGER_VINTAGE_ROOT"])
        x=audit(root/"tiger-county-2025.zip",root/"tiger-county-2026.zip")
        self.assertEqual(x["selected_county_count"],92)
        self.assertEqual(sum(x["synthetic_point_outcomes"].values()),92)
        self.assertFalse(x["actual_asset_geolocation_demonstrated"])
