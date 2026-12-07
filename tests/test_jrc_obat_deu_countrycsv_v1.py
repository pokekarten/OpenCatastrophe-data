# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Synthetic CSV cases for the exact JRC Germany CountryStats replay."""

import csv
import io
import unittest

from research_runners import jrc_obat_deu_countrycsv_v1 as scan


def fixture():
    rows = []
    for key in ("TOTAL", *sorted(scan.ADM1 - {"TOTAL"})):
        row = dict.fromkeys(scan.HEADER, "0")
        row.update(country="DEU", adm1=key)
        if key in {"TOTAL", "XXX"}:
            row.update(Footprint_count_Use_0="1", Footprint_count_Epoch_0="1",
                       Surface_sum_ha="0.5", Footprint_surface_ha_Use_0="0.5",
                       Footprint_surface_ha_Epoch_0="0.5")
        rows.append(row)
    return rows


def encode(rows, header=scan.HEADER):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=header, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


class CountryCsvTest(unittest.TestCase):
    def test_exact_column_and_geographic_roster(self):
        q = scan.validate_csv(encode(fixture()))
        self.assertEqual((q["row_count"], q["column_count"], q["named_adm1_count"]), (18, 39, 16))
        self.assertEqual((q["total_footprints"], q["xxx_footprints"], q["exact_national_count_lanes"]), (1, 1, 9))

    def test_unknown_or_missing_or_duplicate_region(self):
        raw = fixture()
        for bad in (raw[:-1], raw + raw[-1:], [{**raw[0], "adm1": "Unknown"}, *raw[1:]]):
            with self.subTest(n=len(bad)):
                with self.assertRaises(ValueError):
                    scan.validate_csv(encode(bad))

    def test_wrong_country(self):
        rows = fixture()
        rows[1]["country"] = "AUT"
        with self.assertRaisesRegex(ValueError, "country/ADM1"):
            scan.validate_csv(encode(rows))

    def test_reordered_or_missing_header(self):
        for header in (scan.HEADER[:-1], tuple(reversed(scan.HEADER))):
            with self.assertRaisesRegex(ValueError, "schema"):
                scan.validate_csv(encode(fixture(), header))

    def test_float_or_nonfinite_or_exponent_count(self):
        for invalid in ("1.0", "nan", "-0", "1e2", "Infinity"):
            rows = fixture()
            rows[0][scan.USE[0]] = invalid
            with self.subTest(value=invalid):
                with self.assertRaisesRegex(ValueError, "numeric"):
                    scan.validate_csv(encode(rows))

    def test_usage_epoch_inconsistency_within_row(self):
        rows = fixture()
        rows[0][scan.EPOCH[0]] = "2"
        with self.assertRaisesRegex(ValueError, "usage/epoch footprint counts"):
            scan.validate_csv(encode(rows))

    def test_key_XXX_remains_in_national_reconciliation(self):
        rows = fixture()
        rows[0][scan.USE[0]] = rows[0][scan.EPOCH[0]] = "0"
        with self.assertRaisesRegex(ValueError, "ADM1 count"):
            scan.validate_csv(encode(rows))

    def test_hectare_or_quantile_error(self):
        for name, val, reason in ((scan.USE_AREA[0], "5000", "class|area"),
                                  (scan.HEIGHT[2], "3", "statistic order")):
            rows = fixture()
            rows[0][name] = val
            with self.assertRaisesRegex(ValueError, reason):
                scan.validate_csv(encode(rows))

    def test_original_digest_and_size_are_mandatory(self):
        for bad in (b"", b"0" * scan.ARCHIVE_BYTES):
            with self.assertRaisesRegex(ValueError, "archive identity"):
                scan.inspect_archive(bad)


if __name__ == "__main__":
    unittest.main()
