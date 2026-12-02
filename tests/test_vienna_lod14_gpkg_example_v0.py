# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import math
import struct
import unittest

from research_runners.vienna_lod14_gpkg_example_v0 import inspect, inspect_polygon


def polygon(points, epsg=31256):
    return (
        b"GP\x00\x03" + struct.pack("<i4d", epsg, 0, 10, 0, 10)
        + struct.pack("<BIII", 1, 3, 1, len(points))
        + b"".join(struct.pack("<dd", *p) for p in points)
    )


class ViennaGpkgExampleTests(unittest.TestCase):
    def setUp(self):
        self.points = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]

    def test_exact_xy_polygon_area(self):
        self.assertEqual(inspect_polygon(polygon(self.points)), 100)

    def test_rejects_bad_crs_length_and_open_ring(self):
        raw = polygon(self.points)
        for invalid in (polygon(self.points, 4326), raw + b"x", raw[:-1],
                        polygon(self.points[:-1]), polygon(self.points[:-1] + [(0, 1)])):
            with self.subTest(n=len(invalid)), self.assertRaises(ValueError):
                inspect_polygon(invalid)

    def test_rejects_nonfinite_and_nonpositive(self):
        for points in (self.points[:2] + [(math.inf, 10)] + self.points[3:],
                       [(0, 0), (1, 0), (2, 0), (0, 0)]):
            with self.assertRaises(ValueError):
                inspect_polygon(polygon(points))

    def test_refuses_unpinned_archive_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "sample bytes"):
            inspect(b"PK\x03\x04")


if __name__ == "__main__":
    unittest.main()
