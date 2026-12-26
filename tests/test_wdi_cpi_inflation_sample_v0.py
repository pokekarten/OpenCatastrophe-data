# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from research_runners import wdi_cpi_inflation_sample_v0 as intake

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/worldbank_wdi_cpi_inflation/jpn-ind-tha-fp-cpi-totl-zg-2022-2025.json.b64"

class WdiInflationTests(unittest.TestCase):
    def setUp(self):
        self.raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)

    def changed(self, edit):
        envelope = json.loads(self.raw)
        edit(envelope)
        return json.dumps(envelope, separators=(",", ":")).encode()

    def parse_changed(self, edit):
        raw = self.changed(edit)
        with patch.object(intake, "SOURCE_SHA256", hashlib.sha256(raw).hexdigest()):
            return intake.parse(raw)

    def test_exact_official_sample_and_precision(self):
        result = intake.parse(self.raw)
        self.assertEqual(len(self.raw), 2805)
        self.assertEqual(result["source_sha256"], intake.SOURCE_SHA256)
        self.assertEqual(result["indicator"], "FP.CPI.TOTL.ZG")
        self.assertEqual(result["countries"], ["IND", "JPN", "THA"])
        self.assertEqual(result["period"], ["2022", "2025"])
        self.assertEqual(result["source_last_updated"], "2026-12-16")
        values = {(r["country"], r["year"]): r for r in result["observations"]}
        self.assertEqual(len(values), 12)
        self.assertEqual({(c, y) for c in result["countries"] for y in ("2022","2023","2024","2025")}, set(values))
        self.assertEqual(values["THA","2025"]["value_decimal"], "-0.133634356480206")
        self.assertLess(values["THA","2025"]["value"], 0)
        self.assertEqual(values["JPN","2025"]["value_decimal"], "3.17253034260247")
        self.assertEqual(values["IND","2025"]["value_decimal"], "2.39884954182294")
        self.assertTrue(all(not row["missing"] for row in values.values()))
        json.dumps(result, allow_nan=False)

    def test_unknown_not_zero(self):
        for value, missing, decimal in ((None, True, None), (0, False, "0"), (-0.25, False, "-0.25")):
            with self.subTest(value=value):
                x = self.parse_changed(lambda e: e[1][0].update(value=value))["observations"][0]
                self.assertIs(x["missing"], missing)
                self.assertEqual(x["value"], value)
                self.assertEqual(x["value_decimal"], decimal)

    def test_byte_and_source_scope_rejections(self):
        with self.assertRaisesRegex(intake.WdiError, "SHA-256"):
            intake.parse(self.raw + b" ")
        for edit, reason in (
            (lambda e: e[0].update(lastupdated="2026-12-17"), "vintage"),
            (lambda e: e[0].update(pages=2), "coverage"),
            (lambda e: e[0].update(sourceid="3"), "coverage"),
            (lambda e: e[1].pop(), "coverage"),
            (lambda e: e[1][0].update(countryiso3code="USA"), "country"),
            (lambda e: e[1][0]["country"].update(id="XX"), "country"),
            (lambda e: e[1][0]["indicator"].update(id="FP.CPI.TOTL"), "indicator"),
            (lambda e: e[1][0].update(date=e[1][1]["date"]), "duplicate"),
            (lambda e: e[1][0].update(date="2021"), "window"),
            (lambda e: e[1][0].pop("value"), "explicit null"),
            (lambda e: e[1][0].update(unit="percent"), "unit"),
            (lambda e: e[1][0].update(decimal=0), "unit"),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(intake.WdiError, reason):
                self.parse_changed(edit)

    def test_nonfinite_boolean_and_text_not_admitted(self):
        for value in (float("nan"), float("inf"), float("-inf"), True, "2.5", 10**400):
            with self.subTest(value=value), self.assertRaisesRegex(intake.WdiError, "finite signed decimal"):
                self.parse_changed(lambda e: e[1][0].update(value=value))

if __name__ == "__main__":
    unittest.main()
