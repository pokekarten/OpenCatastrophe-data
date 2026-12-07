# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic spatial-contract tests; no publisher data needed."""
import unittest

from research_runners.ahr_cems_gfz_positive_overlay_v0 import box, measure

try:
    import numpy as np
    from osgeo import gdal, ogr, osr
except ImportError:
    np = None


@unittest.skipIf(np is None, "optional numpy and system GDAL required")
class PositiveOverlay(unittest.TestCase):
    def setUp(self):
        osr.UseExceptions()
        self.target = osr.SpatialReference()
        self.target.ImportFromEPSG(4647)
        self.grid = (4, 1, 0., 0., 10., -9999.)
        self.forecast = np.array([[.2, .4, -9999., .5]])
        self.corrected = np.array([[.4, .4, .5, .5]])

    def run_measure(self, wet, support, **kwargs):
        return measure(ogr, gdal, np, self.target, wet, support, self.grid,
                       self.forecast, self.corrected, **kwargs)

    def test_partial_cells_exclude_outside_support_and_nodata(self):
        # Wet polygon: outside model at left, then 3 valid projections, with
        # only half a cell in support at right; the last cell is not observed.
        wet = box(ogr, -10, 0, 40, 10)
        support = box(ogr, -5, 0, 25, 10)
        result = self.run_measure(wet, support, crosscheck=True)
        self.assertEqual(result["native_projected_wet_area_m2"], 500)
        self.assertEqual(result["inside_own_provisional_support_m2"], 300)
        self.assertEqual(result["inside_native_model_rectangle_m2"], 250)
        self.assertEqual(result["both_model_depths_numeric_m2"], 200)
        self.assertEqual(result["wet_positive_cells_with_both_depths"], 2)
        self.assertEqual(result["area_share_at_or_above_model_depth_m"],
                         {"0.10": {"forecast": 1., "corrected_forecast": 1.},
                          "0.30": {"forecast": .5, "corrected_forecast": 1.}})
        self.assertEqual(result["quadrature_max_abs_share_difference"], 0)

    def test_unequal_wet_areas_are_not_counted_as_equal_cells(self):
        wet = support = box(ogr, 5, 0, 20, 10)
        result = self.run_measure(wet, support)
        self.assertEqual(result["both_model_depths_numeric_m2"], 150)
        self.assertEqual(result["wet_positive_cells_with_both_depths"], 2)
        self.assertAlmostEqual(result["area_share_at_or_above_model_depth_m"]["0.30"]["forecast"],
                               2 / 3)

    def test_shared_edge_is_not_positive_overlap(self):
        wet = box(ogr, 40, 0, 50, 10)
        support = box(ogr, 40, 0, 50, 10)
        with self.assertRaisesRegex(ValueError, "no positive-area overlap"):
            self.run_measure(wet, support)

    def test_common_nodata_area_is_not_a_zero_depth(self):
        wet = support = box(ogr, 20, 0, 30, 10)
        with self.assertRaisesRegex(ValueError, "no wet area with valid depth"):
            self.run_measure(wet, support)


if __name__ == "__main__":
    unittest.main()
