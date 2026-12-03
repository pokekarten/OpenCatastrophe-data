# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import csv
import io
import tempfile
import unittest
from pathlib import Path

from research_runners import noaa_ghcnh_asheville_helene_wind_v0 as wind


def rows(specs):
    base = ["STATION", "DATE", "Year", "Month", "Day", "Hour", "Minute",
            "LATITUDE", "LONGITUDE", "ELEVATION"]
    file = io.StringIO()
    writer = csv.writer(file, delimiter="|")
    writer.writerow(base + [f + s for f in wind.FIELDS for s in wind.SUFFIXES])
    for minute, speed, gust, flag in specs:
        writer.writerow([wind.STATION, f"{wind.DAY}T10:{minute}:00", 2024, 9, 27,
                         10, minute, *wind.SITE, speed, "V", "5", "FM16", "343",
                         "723150-03812", gust, "", flag, "FM16", "343", "723150-03812"])
    file.seek(0)
    return file


class AshevilleWindTests(unittest.TestCase):
    def test_irregular_reports_missing_and_tied_peak(self):
        result = wind.summarize(rows([("50", "7.7", "20.6", "5"),
                                      ("29", "0", "", ""),
                                      ("36", "7.7", "20.6", "5")]))
        self.assertEqual(result["peaks"]["wind_gust"]["utc"], "2024-09-27T10:36:00Z")
        self.assertEqual(result["counts"]["wind_gust"]["blank"], 1)
        self.assertEqual(result["counts"]["wind_speed"]["343/5/FM16"], 3)
        self.assertEqual(result["report_hours_utc"], 1)

    def test_refuses_suspect_gust(self):
        with self.assertRaisesRegex(ValueError, "unqualified wind_gust"):
            wind.summarize(rows([("36", "7.7", "20.6", "6")]))

    def test_refuses_duplicate_report(self):
        with self.assertRaisesRegex(ValueError, "duplicate report"):
            wind.summarize(rows([("36", "7.7", "20.6", "5")] * 2))

    def test_refuses_any_nonoriginal_input(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "not-original.psv"
            path.write_bytes(b"<html>not an archive asset</html>")
            with self.assertRaisesRegex(ValueError, "size/SHA-256"):
                wind.replay(path)
