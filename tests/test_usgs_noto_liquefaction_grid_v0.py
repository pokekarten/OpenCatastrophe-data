# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic grid-reader regressions, without copying external cells."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research_runners import usgs_noto_liquefaction_grid_v0 as runner

try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipIf(np is None, "NumPy unavailable")
class NotoGroundFailure(unittest.TestCase):
    def arrays(self):
        a = np.array([[.4, np.nan, 0.], [0., .1, .2]])
        sigma = np.where(np.isnan(a), np.nan, .05)
        x = np.array([10.5, 11.5, 12.5])
        y = np.array([33.5, 34.5])
        return a, a.copy(), sigma, x, y, (10., 1., 0., 35., 0., -1.)

    def test_tiff_centers_place_peak_in_northern_row(self):
        result = runner.bind_array_evidence(*self.arrays())
        self.assertEqual(result["max_cell_center_4326"], [10.5, 34.5])
        self.assertEqual((result["positive_model_cells"], result["zero_model_cells"],
                          result["nan_nodata_cells"]), (3, 2, 1))
        self.assertFalse(result["model_input_approved"])

    def test_wrong_axis_or_flipped_values_fail(self):
        m, p, s, x, y, affine = self.arrays()
        with self.assertRaisesRegex(ValueError, "axes"):
            runner.bind_array_evidence(m, p, s, x, y[::-1], affine)
        with self.assertRaisesRegex(ValueError, "native row order"):
            runner.bind_array_evidence(m, p[::-1], s, x, y, affine)

    def test_uncertainty_or_fraction_bounds_and_masks(self):
        m, p, s, x, y, affine = self.arrays()
        s[0, 1] = 0.
        with self.assertRaisesRegex(ValueError, "coverage"):
            runner.bind_array_evidence(m, p, s, x, y, affine)
        m, p, s, x, y, affine = self.arrays()
        m[0, 0] = p[0, 0] = 1.01
        with self.assertRaisesRegex(ValueError, "bounds"):
            runner.bind_array_evidence(m, p, s, x, y, affine)

    def test_changed_original_bytes_never_reach_gdal_decoder(self):
        with TemporaryDirectory() as loc:
            root = Path(loc)
            (root / runner.TIF).write_bytes(b"not original")
            with self.assertRaisesRegex(ValueError, "original identity"):
                runner.replay(root)
