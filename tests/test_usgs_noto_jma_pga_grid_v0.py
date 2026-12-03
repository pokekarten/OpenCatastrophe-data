# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic grid type, shape and interpolation controls."""
from decimal import Decimal as D
import unittest

from research_runners.usgs_noto_jma_pga_grid_v0 import bilinear, parse_grid

TINY = b"""<shakemap_grid xmlns="http://earthquake.usgs.gov/eqcenter/shakemap"
             event_id="us6000m0xl" shakemap_version="10">
<grid_specification nlon="2" nlat="2"/>
<grid_field index="1" name="LON" units="dd"/><grid_field index="2" name="LAT" units="dd"/>
<grid_field index="3" name="PGA" units="%g"/><grid_data>
 1 4 20
 2 4 30
 1 3 10
 2 3 20
</grid_data></shakemap_grid>"""


class GridTests(unittest.TestCase):
    def test_interpolation_and_exact_edges(self):
        grid = parse_grid(TINY, dimensions=(2,2))
        self.assertEqual(bilinear(D("1.5"),D("3.5"),*grid), D(20))
        self.assertEqual(bilinear(D(2),D(4),*grid), D(30))
        with self.assertRaisesRegex(ValueError, "no extrapolation"):
            bilinear(D("2.001"),D(4),*grid)

    def test_incomplete_duplicate_wrong_unit_and_stale_vintage(self):
        for trial in (TINY.replace(b" 2 3 20", b""),
                      TINY.replace(b" 2 3 20", b" 1 3 20"),
                      TINY.replace(b'="%g"', b'="g"'),
                      TINY.replace(b'="10"', b'="9"')):
            with self.subTest(trial=trial), self.assertRaises(ValueError):
                parse_grid(trial, dimensions=(2,2))
