# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import tempfile
import unittest
from pathlib import Path

from research_runners import noaa_atlas14_asheville_point_ams_v0 as atlas


def fixture():
    matrix = [[str(9 + j + 2 * i) for j in range(9)] for i in range(19)]
    lines = ["Point precipitation frequency estimates (millimeters)",
             "NOAA Atlas 14 Volume 2 Version 3", "Data type: Precipitation depth",
             "Time series type: Annual maximum", "Project area: Ohio River Basin",
             "Location name (ESRI Maps): None", "Station Name: None",
             "Latitude: 35.4317 Degree", "Longitude: -82.5378 Degree", "",
             "PRECIPITATION FREQUENCY ESTIMATES",
             "by duration for AEP:, " + ",".join(f"'1/{n}" for n in atlas.AEP_DENOMINATORS)]
    lines.extend(f"{d}:, " + ",".join(r) for (d, _), r in zip(atlas.DURATIONS, matrix, strict=True))
    lo = [[str(int(s) - 1) for s in row] for row in matrix]
    hi = [[str(int(s) + 2) for s in row] for row in matrix]
    table = ("result = 'values';\nlat = '35.4317';\nlon = '-82.5378';\n"
             "type = 'pf';\nser = 'ams';\ndatatype = 'depth';\nunit = 'metric';\n"
             "volume = '2';\nversion = '3';\nfile = 'orb_ams.h5';\n"
             f"quantiles = {matrix};\nlower = {lo};\nupper = {hi};")
    return "\n".join(lines), table


class Atlas14PointTests(unittest.TestCase):
    def test_exact_key_and_uncertainty(self):
        ref = atlas.build_reference(*fixture())
        self.assertEqual(len(ref), 171)
        self.assertEqual(ref[1440, 100], (31, 32, 34))
        self.assertNotIn((1439, 100), ref)
        self.assertNotIn((1440, 99), ref)

    def test_rejects_different_product_and_point(self):
        raw, table = fixture()
        for bad in [table.replace("ser = 'ams'", "ser = 'pds'"),
                    table.replace("unit = 'metric'", "unit = 'english'"),
                    table.replace("lat = '35.4317'", "lat = '35.4358'")]:
            with self.assertRaisesRegex(ValueError, "identity differs"):
                atlas.build_reference(raw, bad)

    def test_cross_delivery_mismatch_and_uncontained_interval(self):
        raw, table = fixture()
        with self.assertRaisesRegex(ValueError, "quantiles disagree"):
            atlas.build_reference(raw.replace("5-min:, 9,", "5-min:, 8,"), table)
        with self.assertRaisesRegex(ValueError, "bounds do not contain"):
            atlas.build_reference(raw, table.replace("upper = [['11'", "upper = [['8'", 1))

    def test_refuses_arbitrary_response(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "not-source.txt"
            path.write_text("<html>error</html>")
            with self.assertRaisesRegex(ValueError, "size/SHA-256"):
                atlas._read_pinned(path, atlas.CSV_PIN)
