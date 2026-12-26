# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
from hashlib import sha256
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from research_runners import undata_brazil_urban_rural_2020_v0 as undata

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures/undata_brazil_urban_rural/undata-pop-table1-brazil-export.zip.b64"
URBAN_ROW = (b'"Brazil","2020","Urban","Both Sexes","Estimate - de jure",'
             b'"Final figure, incomplete/questionable reliability","2024",'
             b'"184379265.764216","1,3,4","1,3,4"\r\n')


def source_bytes():
    return base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)


def source_csv():
    with ZipFile(io.BytesIO(source_bytes())) as archive:
        return archive.read(undata.SOURCE_MEMBER)


def make_zip(csv_bytes):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(undata.SOURCE_MEMBER, csv_bytes)
    return buffer.getvalue()


def parse_revised_zip(raw):
    with ZipFile(io.BytesIO(raw)) as archive:
        csv_digest = sha256(archive.read(undata.SOURCE_MEMBER)).hexdigest()
    with patch.object(undata, "SOURCE_ZIP_SHA256", sha256(raw).hexdigest()), \
            patch.object(undata, "SOURCE_CSV_SHA256", csv_digest):
        return undata.parse(raw)


class UndataBrazilUrbanRuralTests(unittest.TestCase):
    def test_actual_pinned_source_and_exact_2020_rows(self):
        raw = source_bytes()
        result = undata.parse(raw)
        self.assertEqual(sha256(raw).hexdigest(), undata.SOURCE_ZIP_SHA256)
        self.assertEqual(result["source"]["csv_sha256"], "5a9ebf4141922a7a2a28e371607c31f847de039c12371d1262f609ddde0b2fd8")
        self.assertEqual(result["source"]["country_filter_code"], "76")
        self.assertEqual(result["coverage"]["data_rows_in_pinned_country_export"], 347)
        self.assertEqual(result["coverage"]["aggregate_rows"], 0)
        self.assertEqual(result["coverage"]["target_rows_present"], 2)
        self.assertEqual(result["coverage"]["target_explicit_blank"], [])
        self.assertEqual(result["coverage"]["target_rows_omitted"], [])
        urban, rural = result["areas"]
        self.assertEqual((urban["area"], urban["year"], urban["sex"]), ("Urban", 2020, "Both Sexes"))
        self.assertEqual(urban["value_persons"], "184379265.764216")
        self.assertEqual(rural["value_persons"], "27376426.235784")
        self.assertEqual(urban["record_type"], "Estimate - de jure")
        self.assertEqual(urban["source_year"], 2024)
        self.assertIn("questionable reliability", urban["reliability"])
        self.assertIn("2010-2060", urban["source_footnotes"]["3"])
        self.assertEqual(urban["source_footnotes"]["4"], "Unrevised data.")
        self.assertFalse(urban["missing"])
        self.assertIn("TIV", result["not_exposure"])
        artifact = ROOT / "research_runners/undata_brazil_urban_rural_2020_v0.json"
        self.assertEqual(artifact.read_text(encoding="utf-8"),
                         json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    def test_changed_archive_bytes_rejected(self):
        with self.assertRaisesRegex(undata.UNDataError, "ZIP SHA-256"):
            undata.parse(source_bytes() + b" ")

    def test_explicit_blank_zero_and_omitted_row_are_distinct(self):
        csv_bytes = source_csv()
        self.assertEqual(csv_bytes.count(b'"184379265.764216"'), 1)
        blank = make_zip(csv_bytes.replace(b'"184379265.764216"', b'""', 1))
        result = parse_revised_zip(blank)
        urban = result["areas"][0]
        self.assertEqual(urban["value_status"], "explicit_blank")
        self.assertTrue(urban["missing"])
        self.assertIsNone(urban["value_persons"])

        zero = make_zip(csv_bytes.replace(b'"184379265.764216"', b'"0"', 1))
        result = parse_revised_zip(zero)
        urban = result["areas"][0]
        self.assertEqual(urban["value_persons"], "0")
        self.assertEqual(urban["value_status"], "reported")
        self.assertFalse(urban["missing"])

        omitted = make_zip(csv_bytes.replace(URBAN_ROW, b"", 1))
        result = parse_revised_zip(omitted)
        urban = result["areas"][0]
        self.assertEqual(urban["value_status"], "row_omitted")
        self.assertIsNone(urban["value_persons"])
        self.assertEqual(result["coverage"]["target_rows_omitted"], ["Urban"])

    def test_foreign_country_and_duplicate_target_rejected(self):
        foreign_csv = source_csv().replace(b'"Brazil","2020","Urban","Both Sexes"',
                                           b'"Kenya","2020","Urban","Both Sexes"', 1)
        with self.assertRaisesRegex(undata.UNDataError, "foreign country"):
            parse_revised_zip(make_zip(foreign_csv))
        duplicate_csv = source_csv().replace(URBAN_ROW, URBAN_ROW + URBAN_ROW, 1)
        with self.assertRaisesRegex(undata.UNDataError, "duplicate 2020"):
            parse_revised_zip(make_zip(duplicate_csv))

    def test_base64_fixture_is_lossless(self):
        self.assertEqual(base64.b64encode(source_bytes()) + b"\n", FIXTURE.read_bytes())


if __name__ == "__main__":
    unittest.main()
