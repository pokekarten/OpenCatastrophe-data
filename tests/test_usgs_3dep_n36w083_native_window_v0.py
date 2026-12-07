# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic regressions for the fixed sparse GeoTIFF replay boundaries."""
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from research_runners.usgs_3dep_n36w083_native_window_v0 import (
    CROP, span, verified, window_block,
)


class NativeTileBoundaryTests(unittest.TestCase):
    def test_native_window_lies_in_one_block(self):
        self.assertEqual(window_block(CROP), 188)
        with self.assertRaisesRegex(ValueError, "outside one"):
            window_block((6655, 4170, 2, 1))
        with self.assertRaisesRegex(ValueError, "invalid"):
            window_block((10812, 0, 1, 1))

    def test_byte_count_and_hash_gate(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "range.bin"
            path.write_bytes(b"abc")
            self.assertEqual(verified(path, (3, sha256(b"abc").hexdigest())), b"abc")
            for bad in ((2, sha256(b"ab").hexdigest()), (3, sha256(b"xyz").hexdigest())):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    verified(path, bad)

    def test_rejects_non_tiff_prefix(self):
        with self.assertRaisesRegex(ValueError, "classic TIFF"):
            span(b"not a tiff")
