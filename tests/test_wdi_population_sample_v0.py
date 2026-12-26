# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from research_runners import wdi_population_sample_v0 as wdi

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/worldbank_wdi_population/usa-sp-poptotl-2022-2024.json.b64"
KENYA_POPULATION = Path(__file__).resolve().parents[1] / "fixtures/worldbank_wdi_population/kenya-sp-poptotl-2020.json.b64"
KENYA_GDP = Path(__file__).resolve().parents[1] / "fixtures/worldbank_wdi_population/kenya-ny-gdp-mktp-cd-2020.json.b64"
KENYA_REFERENCE = Path(__file__).resolve().parents[1] / "research_runners/kenya_wdi_reference_2020.json"


class WdiPopulationSampleTests(unittest.TestCase):
    def test_actual_pinned_source_sample(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        result = wdi.parse(raw)
        self.assertEqual(result["source_sha256"], "6e9ec9c290adc19e46ce4226d8d78a757368227b2eb0e697075818f65999af5b")
        self.assertEqual([x["year"] for x in result["observations"]], ["2024", "2023", "2022"])
        self.assertEqual([x["value"] for x in result["observations"]], [340003797, 336755052, 333996304])
        self.assertFalse(any(x["missing"] for x in result["observations"]))

    def test_mutated_hash_bad_identity_duplicate_and_null_rejected_or_preserved(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        with self.assertRaisesRegex(wdi.WdiError, "SHA-256"):
            wdi.parse(raw + b" ")
        envelope = json.loads(raw)
        envelope[1][0]["countryiso3code"] = "CAN"
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(changed).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "country or indicator"):
                wdi.parse(changed)
        envelope = json.loads(raw)
        envelope[1][1]["date"] = envelope[1][0]["date"]
        dup = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(dup).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "duplicate"):
                wdi.parse(dup)
        envelope = json.loads(raw)
        envelope[1][0]["value"] = None
        missing = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(missing).hexdigest()):
            self.assertTrue(wdi.parse(missing)["observations"][0]["missing"])

    def test_absent_value_not_explicit_null_and_wrong_page(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        for edit, message in (
            (lambda e: e[1][0].pop("value"), "explicit null"),
            (lambda e: e[0].update(pages=2), "coverage"),
            (lambda e: e[1][0].update(decimal=1), "unit"),
        ):
            envelope = json.loads(raw)
            edit(envelope)
            changed = json.dumps(envelope, separators=(",", ":")).encode()
            with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(changed).hexdigest()):
                with self.assertRaisesRegex(wdi.WdiError, message):
                    wdi.parse(changed)

    def test_actual_kenya_population_and_gdp_same_country_year_reference(self):
        population_raw = base64.b64decode(KENYA_POPULATION.read_bytes().strip(), validate=True)
        gdp_raw = base64.b64decode(KENYA_GDP.read_bytes().strip(), validate=True)
        self.assertEqual((len(population_raw), hashlib.sha256(population_raw).hexdigest()),
                         (284, wdi.KENYA_POPULATION_SHA256))
        self.assertEqual((len(gdp_raw), hashlib.sha256(gdp_raw).hexdigest()),
                         (295, wdi.KENYA_GDP_SHA256))
        result = wdi.kenya_reference(population_raw, gdp_raw)
        self.assertEqual(result["join_key"], {"country_iso3": "KEN", "year": "2020"})
        self.assertEqual(result["source_vintage"], "2026-12-16")
        self.assertEqual((result["population"]["indicator"], result["population"]["unit"],
                          result["population"]["value"], result["population"]["missing"]),
                         ("SP.POP.TOTL", "persons (indicator definition)", 52217334, False))
        self.assertEqual((result["gdp"]["indicator"], result["gdp"]["unit"],
                          result["gdp"]["value"], result["gdp"]["missing"]),
                         ("NY.GDP.MKTP.CD", "current US$ (indicator definition)", "100657505750.545", False))
        self.assertEqual(json.loads(KENYA_REFERENCE.read_bytes()), result)

    def test_kenya_hash_identity_value_and_null_controls(self):
        population_raw = base64.b64decode(KENYA_POPULATION.read_bytes().strip(), validate=True)
        gdp_raw = base64.b64decode(KENYA_GDP.read_bytes().strip(), validate=True)
        with self.assertRaisesRegex(wdi.WdiError, "SHA-256"):
            wdi.parse_kenya_population(population_raw + b" ")
        envelope = json.loads(population_raw)
        envelope[1][0]["countryiso3code"] = "GHA"
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "KENYA_POPULATION_SHA256", hashlib.sha256(changed).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "country or indicator"):
                wdi.parse_kenya_population(changed)
        envelope = json.loads(gdp_raw)
        envelope[1][0]["value"] = -1
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "KENYA_GDP_SHA256", hashlib.sha256(changed).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "finite nonnegative decimal"):
                wdi.parse_kenya_gdp(changed)
        envelope = json.loads(population_raw)
        envelope[1][0]["value"] = None
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "KENYA_POPULATION_SHA256", hashlib.sha256(changed).hexdigest()):
            self.assertTrue(wdi.parse_kenya_population(changed)["observations"][0]["missing"])
        envelope[1][0].pop("value")
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "KENYA_POPULATION_SHA256", hashlib.sha256(changed).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "explicit null"):
                wdi.parse_kenya_population(changed)


if __name__ == "__main__":
    unittest.main()
