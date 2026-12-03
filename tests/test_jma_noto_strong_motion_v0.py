# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic acceleration and fail-closed schema controls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research_runners.jma_noto_strong_motion_v0 import analyze, replay

HEADER = ("SITE CODE= 42325 Synthetic\r\n LAT.=   37.3109\r\n LON.=  137.1473\r\n"
          " SAMPLING RATE= 100Hz\r\n UNIT  = gal(cm/s/s)\r\n"
          "INITIAL TIME = 2024 01 01 16 10 00\r\n NS,EW,UD\r\n")
FIXTURE = (HEADER + "-3.000,4.000,0.000\r\n0.000,0.000,-12.000\r\n").encode()


class StrongMotionTests(unittest.TestCase):
    def test_components_and_simultaneous_vector_peaks_are_separate(self):
        r = analyze(FIXTURE, "42325", samples=2)
        self.assertEqual(r["horizontal_vector_sample_peak"], {"gal": "5.000", "seconds_after_start": "0.00"})
        self.assertEqual(r["three_component_vector_sample_peak"], {"gal": "12.000", "seconds_after_start": "0.01"})
        self.assertEqual(r["absolute_sample_peak_by_component"]["UD"]["gal"], "12.000")

    def test_gates_bad_axes_rate_and_nonfinite_components(self):
        for a,b in ((b"NS,EW,UD", b"EW,NS,UD"), (b"100Hz", b"200Hz"), (b"-12.000", b"NaN")):
            with self.subTest(a=a), self.assertRaises(ValueError):
                analyze(FIXTURE.replace(a,b), "42325", samples=2)

    def test_fixture_cannot_be_substituted_for_original(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.csv"
            path.write_bytes(FIXTURE)
            with self.assertRaisesRegex(ValueError, "source bytes"):
                replay(path, "42325")
