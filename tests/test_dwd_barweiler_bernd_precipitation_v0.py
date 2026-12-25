# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from research_runners import dwd_barweiler_bernd_precipitation_v0 as dwd


class DWDBarweilerTests(unittest.TestCase):
    def test_depth_to_water_equivalent_conversion(self):
        self.assertEqual(dwd.millimeters_to_liters_per_square_meter(Decimal("87.66")), Decimal("87.66"))
        self.assertEqual(dwd.millimeters_to_liters_per_square_meter(Decimal("0.00")), Decimal("0.00"))
        ten = dwd.parse([";".join(dwd.HEADERS[10]),
                         "3660;202107140010;3;0;5.21;0;eor",
                         "3660;202107140020;3;0;-999;1;eor",
                         "3660;202107201000;3;0;0.00;0;eor"], 10)
        window = dwd._window(ten, 10)
        self.assertEqual(window["partial_observed_equivalent_liters_per_square_meter"], "5.21")
        self.assertEqual(window["cells"][0]["liters_per_square_meter"], "5.21")
        self.assertIsNone(window["cells"][1]["liters_per_square_meter"])
        for invalid in (Decimal("-999"), Decimal("-0.01"), Decimal("NaN"), Decimal("Infinity")):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "finite nonnegative"):
                dwd.millimeters_to_liters_per_square_meter(invalid)

    def test_exact_zero_distinct_from_missing_and_absent(self):
        ten = dwd.parse([";".join(dwd.HEADERS[10]),
                         "3660;202107140010;3;0;0.00;0;eor",
                         "3660;202107140020;3;10;-999;1;eor",
                         "3660;202107201000;3;0;0.00;0;eor"], 10)
        x = dwd._window(ten, 10)
        self.assertEqual(x["numeric_count"], 1)
        self.assertEqual(x["explicit_missing_count"], 1)
        self.assertEqual(x["absent_count"], 142)
        self.assertFalse(x["complete_day"])
        self.assertEqual([r["status"] for r in x["cells"][:3]],
                         ["numeric", "explicit_missing", "absent"])
        self.assertEqual(x["partial_observed_equivalent_liters_per_square_meter"], "0.00")
        self.assertEqual([r["liters_per_square_meter"] for r in x["cells"][:3]],
                         ["0.00", None, None])

    def test_six_slots_needed_for_aggregation(self):
        future = dwd.END + timedelta(hours=1)
        hour = dwd.START + timedelta(hours=1)
        ten = {dwd.START + timedelta(minutes=m): Decimal(int(m == 0)) for m in range(0, 61, 10)}
        ten[future] = Decimal(0)
        hourly = {hour: Decimal(1), future: Decimal(0)}
        x = dwd.compare(ten, hourly)["hourly_vs_ten_minute_utc_label_comparisons"]
        self.assertEqual(x["-60"]["sum_abs_difference_mm"], "0")
        self.assertEqual(x["-50"]["sum_abs_difference_mm"], "1")
        del ten[dwd.START + timedelta(minutes=10)]
        with self.assertRaisesRegex(ValueError, "no complete"):
            dwd.compare(ten, hourly)

    def test_refuses_duplicate_and_wrong_station(self):
        header = ";".join(dwd.HEADERS[60])
        row = "3660;2021071401;3;0.0;0;0;eor"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            dwd.parse([header, row, row], 60)
        with self.assertRaisesRegex(ValueError, "station"):
            dwd.parse([header, row.replace("3660", "0000")], 60)

    def test_wrong_archive_never_reaches_parser(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "missing.zip"
            path.write_bytes(b"not original data")
            with self.assertRaisesRegex(ValueError, "size/SHA-256"):
                dwd.read_archive(path, 10)
