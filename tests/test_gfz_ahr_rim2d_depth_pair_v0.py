# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import unittest

from research_runners import gfz_ahr_rim2d_depth_pair_v0 as target

GRID = (4, 1, 100.0, 200.0, 10.0, -9999.0)


def raster(values, origin=100):
    return (
        f"ncols 4\nnrows 1\nxllcorner {origin}\nyllcorner 200\ncellsize 10\n"
        f"NODATA_value -9999\n{values}\n"
    ).encode()


class AhrPairTests(unittest.TestCase):
    def test_exact_common_support_excludes_nodata_and_keeps_threshold_boundaries(self):
        actual = target.compare(raster("0 -9999 .09 .3"), raster(".1 .5 .1 .29"), GRID)
        self.assertEqual(actual["valid_in_both_grid_cells"], 3)
        self.assertEqual(actual["nodata_cells_by_scenario"], {"forecast": 1, "corrected_forecast": 0})
        self.assertEqual(actual["wet_cells_by_threshold_m_on_common_raster_support"], {
            ">0": {"forecast": 2, "corrected_forecast": 3, "both": 2},
            ">=0.10": {"forecast": 1, "corrected_forecast": 3, "both": 1},
            ">=0.30": {"forecast": 1, "corrected_forecast": 0, "both": 0},
        })
        self.assertFalse(actual["observed_accuracy_scored"])

    def test_offset_grid_cannot_be_compared(self):
        with self.assertRaisesRegex(ValueError, "same declared grid"):
            target.compare(raster("0 0 0 0"), raster("0 0 0 0", origin=101), GRID)

    def test_invalid_depths_and_rows_are_rejected(self):
        for bad in ("0 -1 0 0", "0 nan 0 0", "0 0 0", "0 0 0 0\n1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                target.compare(raster("0 0 0 0"), raster(bad), GRID)

    def test_wrong_archive_is_rejected_before_decode(self):
        with self.assertRaisesRegex(ValueError, "pinned GFZ archive"):
            target.audit(b"not original")


if __name__ == "__main__":
    unittest.main()
