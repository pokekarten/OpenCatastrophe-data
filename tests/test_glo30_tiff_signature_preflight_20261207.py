# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Deterministic synthetic tests; never claim an original DEM tile was read."""
import tempfile
import unittest
from pathlib import Path
from research_runners.glo30_tiff_signature_preflight_20261207 import inspect


class TestGlo30Signature(unittest.TestCase):
    def test_four_tiff_signatures(self):
        with tempfile.TemporaryDirectory() as tmp:
            tile = Path(tmp) / "tile.tif"
            for signature in ("49492a00", "4d4d002a", "49492b00", "4d4d002b"):
                tile.write_bytes(bytes.fromhex(signature) + b"synthetic")
                receipt = inspect(tile)
                self.assertEqual(receipt["bytes"], 13)
                self.assertFalse(receipt["geospatial_qc_passed"])
                self.assertFalse(receipt["model_input_approved"])

    def test_reject_invalid_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            tile = Path(tmp) / "tile.tif"
            tile.write_bytes(b"not-a-tiff")
            with self.assertRaises(ValueError):
                inspect(tile)

    def test_reject_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "real.tif"
            target.write_bytes(bytes.fromhex("49492a00"))
            link = Path(tmp) / "link.tif"
            link.symlink_to(target)
            with self.assertRaises(ValueError):
                inspect(link)


if __name__ == "__main__":
    unittest.main()
