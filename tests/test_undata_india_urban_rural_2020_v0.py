# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import base64
import csv
import io
import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile
import unittest

from research_runners import undata_brazil_urban_rural_2020_v0 as undata


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures/undata_india_urban_rural/undata-pop-table1-india-export.zip.b64"


def source_bytes():
    return base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)


def source_csv():
    with ZipFile(io.BytesIO(source_bytes())) as archive:
        return archive.read(undata.INDIA_SOURCE_MEMBER)


def parse_csv_records(records):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerows(records)
    csv_bytes = buffer.getvalue().encode("utf-8")
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(undata.INDIA_SOURCE_MEMBER, csv_bytes)
    raw_zip = output.getvalue()
    with patch.object(undata, "INDIA_SOURCE_ZIP_SHA256", sha256(raw_zip).hexdigest()), \
            patch.object(undata, "INDIA_SOURCE_CSV_SHA256", sha256(csv_bytes).hexdigest()):
        return undata.parse_india(raw_zip)


class UndataIndiaUrbanRuralTests(unittest.TestCase):
    def test_actual_pinned_source_exact_rows_and_separate_total(self):
        raw = source_bytes()
        result = undata.parse_india(raw)
        self.assertEqual(sha256(raw).hexdigest(), undata.INDIA_SOURCE_ZIP_SHA256)
        self.assertEqual(result["source"]["csv_sha256"], undata.INDIA_SOURCE_CSV_SHA256)
        self.assertEqual(result["source"]["country_filter_code"], "356")
        self.assertEqual(result["source"]["country_name"], "India")
        self.assertEqual(result["source"]["table_code"], "1")
        self.assertEqual(result["coverage"]["data_rows_in_pinned_country_export"], 456)
        self.assertEqual(result["coverage"]["aggregate_rows"], 1)
        self.assertEqual(result["coverage"]["target_rows_present"], 2)
        self.assertEqual(result["coverage"]["target_explicit_blank"], [])
        self.assertEqual(result["coverage"]["target_rows_omitted"], [])
        self.assertEqual(result["coverage"]["cross_country_aggregate_rows"], 0)
        self.assertEqual(result["coverage"]["separate_total_record_status"], "reported")
        urban, rural = result["areas"]
        self.assertEqual((urban["area"], urban["year"], urban["sex"]), ("Urban", 2020, "Both Sexes"))
        self.assertEqual((urban["value_persons"], rural["value_persons"]), ("463049000", "890329000"))
        self.assertEqual((urban["record_type"], urban["reliability"], urban["source_year"]),
                         ("Estimate - de facto", "Final figure, incomplete/questionable reliability", 2021))
        self.assertEqual(urban["value_status"], "reported")
        self.assertNotEqual(urban["value_status"], "observed")
        self.assertEqual(urban["source_footnote_ids"], ["1", "2"])
        self.assertIn("Indian-held part of Jammu and Kashmir", urban["source_footnotes"]["1"])
        self.assertEqual(urban["source_footnotes"]["2"], "Data are projections based on the 2011 Population Census.")
        total = result["separate_total_record"]
        self.assertEqual(total["area"], "Total")
        self.assertEqual(total["value_persons"], "1353378000")
        self.assertEqual(total["record_type"], "Estimate - de facto")
        self.assertEqual(total["source_year"], 2021)
        self.assertNotIn("Total", [row["area"] for row in result["areas"]])
        self.assertIn("cross-country aggregates excluded", result["country_scope"])
        self.assertIn("not buildings", result["not_exposure"])
        artifact = ROOT / "research_runners/undata_india_urban_rural_2020_v0.json"
        self.assertEqual(artifact.read_text(encoding="utf-8"),
                         json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    def test_changed_archive_bytes_rejected(self):
        with self.assertRaisesRegex(undata.UNDataError, "ZIP SHA-256"):
            undata.parse_india(source_bytes() + b" ")

    def test_foreign_country_and_duplicate_target_rejected(self):
        records = list(csv.reader(io.StringIO(source_csv().decode("utf-8"), newline=""), strict=True))
        foreign = [list(row) for row in records]
        target = next(i for i, row in enumerate(foreign)
                      if len(row) == 10 and row[:4] == ["India", "2020", "Urban", "Both Sexes"])
        foreign[target][0] = "Thailand"
        with self.assertRaisesRegex(undata.UNDataError, "foreign country"):
            parse_csv_records(foreign)
        duplicate = [list(row) for row in records]
        duplicate.insert(target + 1, list(duplicate[target]))
        with self.assertRaisesRegex(undata.UNDataError, "duplicate 2020"):
            parse_csv_records(duplicate)

    def test_blank_zero_and_omitted_stay_distinct(self):
        records = list(csv.reader(io.StringIO(source_csv().decode("utf-8"), newline=""), strict=True))
        target = next(i for i, row in enumerate(records)
                      if len(row) == 10 and row[:4] == ["India", "2020", "Urban", "Both Sexes"])
        blank = [list(row) for row in records]
        blank[target][7] = ""
        self.assertEqual(parse_csv_records(blank)["areas"][0]["value_status"], "explicit_blank")
        zero = [list(row) for row in records]
        zero[target][7] = "0"
        zero_urban = parse_csv_records(zero)["areas"][0]
        self.assertEqual((zero_urban["value_persons"], zero_urban["value_status"]), ("0", "reported"))
        omitted = [list(row) for row in records]
        omitted.pop(target)
        omitted_urban = parse_csv_records(omitted)["areas"][0]
        self.assertEqual(omitted_urban["value_status"], "row_omitted")
        self.assertIsNone(omitted_urban["value_persons"])

    def test_base64_fixture_is_lossless(self):
        self.assertEqual(base64.b64encode(source_bytes()) + b"\n", FIXTURE.read_bytes())


if __name__ == "__main__":
    unittest.main()
