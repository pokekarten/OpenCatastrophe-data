# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from research_runners.cwon_produced_capital_2020_v0 import (
    CwonError,
    ROSTER_PATH,
    SOURCE_SHA256,
    _strict_object,
    classify_cell,
    parse,
    read_roster,
    validate_document,
)


class CwonProducedCapital2020Tests(unittest.TestCase):
    def test_exact_workbook_receipt_and_country_roster(self):
        result = read_roster()
        rows = result["observations"]
        self.assertEqual(len(rows), 151)
        self.assertEqual(len({row["country_code"] for row in rows}), 151)
        self.assertEqual(result["coverage"], {
            "workbook_country_rows_2020": 151,
            "observed": 151,
            "source_explicit_null": 0,
            "numeric_zero": 0,
            "omitted_within_workbook_roster": 0,
        })
        self.assertEqual(result["source"]["sha256"], SOURCE_SHA256)
        self.assertEqual(result["source"]["workbook_codebook_series"], "NW.PCA.TO.IN.CD")
        self.assertEqual(result["source"]["workbook_field"], "pk_cd")
        self.assertEqual(result["source"]["unit"], "current US$")
        by_code = {row["country_code"]: row for row in rows}
        self.assertEqual(by_code["JPN"]["country_name"], "Japan")
        self.assertEqual(by_code["JPN"]["value_usd"], "33373817613083")
        self.assertEqual(by_code["USA"]["value_usd"], "95776681675539.4")
        self.assertNotIn("WLD", by_code)
        self.assertNotIn("EAS", by_code)
        self.assertNotIn("SSF", by_code)

    def test_exact_artifact_bytes_are_pinned(self):
        raw = ROSTER_PATH.read_bytes()
        self.assertEqual(parse(raw), read_roster())
        with self.assertRaisesRegex(CwonError, "altered"):
            parse(raw + b" ")

    def test_source_null_and_observed_zero_stay_distinct(self):
        self.assertEqual(classify_cell(None), {
            "value_usd": None,
            "availability": "source_explicit_null",
        })
        self.assertEqual(classify_cell(0), {"value_usd": "0", "availability": "observed"})
        document = copy.deepcopy(read_roster())
        document["observations"][0].update(value_usd=None, availability="source_explicit_null")
        document["coverage"].update(observed=150, source_explicit_null=1)
        self.assertEqual(validate_document(document)["coverage"]["source_explicit_null"], 1)
        document["observations"][0].update(value_usd="0", availability="observed")
        document["coverage"].update(observed=151, source_explicit_null=0, numeric_zero=1)
        self.assertEqual(validate_document(document)["coverage"]["numeric_zero"], 1)

    def test_bad_cells_and_incoherent_missingness_rejected(self):
        for bad in (True, -1, float("nan"), float("inf"), "0"):
            with self.subTest(bad=bad), self.assertRaises(CwonError):
                classify_cell(bad)
        document = copy.deepcopy(read_roster())
        document["observations"][0].update(value_usd=None, availability="observed")
        with self.assertRaisesRegex(CwonError, "decimal string"):
            validate_document(document)

    def test_duplicate_json_fields_rejected(self):
        with self.assertRaisesRegex(CwonError, "duplicate JSON key"):
            json.loads('{"schema":"one","schema":"two"}', object_pairs_hook=_strict_object)


if __name__ == "__main__":
    unittest.main()
