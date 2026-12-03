# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import tempfile
import unittest

from research_runners.gsi_noto_scarp_overlay_v0 import SCARP, cell_value, verified


class TinyGrid:
    shape = (2, 2)
    values = ((0.0, float("nan")), (0.25, 1.0))
    def __getitem__(self, xy):
        y, x = xy
        return self.values[y][x]


class ScarpPlacementTest(unittest.TestCase):
    def test_pixel_classes_and_axes(self):
        for xy, result in (
            ((0, 0), ("model_zero", (0, 0))),
            ((1, 0), ("model_nodata", (0, 1))),
            ((0.99, 1.01), ("model_positive", (1, 0))),
            ((1.99, 1.99), ("model_positive", (1, 1))),
            ((-0.01, 1), ("outside", None)),
            ((1, -0.01), ("outside", None)),
            ((2, 0), ("outside", None)),
        ):
            self.assertEqual(cell_value(TinyGrid(), *xy), result)

    def test_rejects_nonfinite_projection_and_invalid_fraction(self):
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            cell_value(TinyGrid(), float("nan"), 0)
        grid = TinyGrid()
        grid.values = ((-1.0, 2.0), (float("inf"), 0))
        for xy in ((0, 0), (1, 0), (0, 1)):
            with self.assertRaisesRegex(ValueError, "outside"):
                cell_value(grid, *xy)

    def test_original_pinning_precedes_format_or_gdal(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "counterfeit.gpkg"
            for payload in (b"not a database", bytes(SCARP[0])):
                path.write_bytes(payload)
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    verified(path, SCARP)
