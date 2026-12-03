# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from research_runners import dwd_bernd_kall_ahrweiler_hourly_v0 as dwd


class DWDHourlyBerndTests(unittest.TestCase):
    def test_partial_zero_is_not_a_daily_total(self):
        end = dwd.DAY
        x = dwd.window({end: Decimal("0.0"), end - dwd.HOUR: None}, end, 3)
        self.assertEqual((x["numeric"], x["explicit_missing"], x["absent"]), (1, 1, 1))
        self.assertEqual(x["observed_subtotal_mm"], "0.0")
        self.assertIsNone(x["total_mm"])

    def test_preserves_report_window_and_later_alternative(self):
        start = dwd.DAY - 2 * dwd.HOUR * 24
        kall = {start + i * dwd.HOUR: Decimal("0.0") for i in range(97)}
        kall[dwd.REPORT_48H_END + dwd.HOUR] = Decimal("165.7")
        result = dwd.summarize(kall, {})
        ref = result["kall_event_report_comparison"][-1]
        self.assertEqual(ref["end_utc_label"], "2021-07-14T21:00:00+00:00")
        self.assertFalse(ref["matches_same_label"])
        self.assertEqual(result["kall_48h_one_hour_later_diagnostic"]["total_mm"], "165.7")
        self.assertFalse(result["substitution_authorized"])

    def test_parser_keeps_utc_and_rejects_bad_rows(self):
        header = ";".join(dwd.HEADERS)
        row = "2497;2021071420;3;0.0;0;0;eor"
        self.assertEqual(dwd.parse([header, row], "02497"), {dwd.REPORT_END: Decimal("0.0")})
        for bad in (row.replace("2497", "3490"), row.replace("0.0", "nan")):
            with self.assertRaises(ValueError):
                dwd.parse([header, bad], "02497")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            dwd.parse([header, row, row], "02497")

    def test_wrong_archive_never_enters_csv_parser(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "wrong.zip"
            path.write_bytes(b"not original data")
            with self.assertRaisesRegex(ValueError, "size/SHA-256"):
                dwd.read_archive(path, "02497")
