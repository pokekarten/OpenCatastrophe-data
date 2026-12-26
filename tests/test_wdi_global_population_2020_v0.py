# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import json
from pathlib import Path
import unittest
from hashlib import sha256
from unittest.mock import patch

from research_runners import wdi_global_population_2020_v0 as wdi

ROOT = Path(__file__).resolve().parents[1]
POPULATION = ROOT / "fixtures/worldbank_wdi_population/global-sp-poptotl-2020.json.b64"
CATALOG = ROOT / "fixtures/worldbank_wdi_population/country-catalog.json.b64"


def source_bytes(path):
    return base64.b64decode(path.read_bytes().strip(), validate=True)


class GlobalWdiPopulationTests(unittest.TestCase):
    def test_actual_pinned_global_source_and_country_only_roster(self):
        result = wdi.parse(source_bytes(POPULATION), source_bytes(CATALOG))
        self.assertEqual(result["source"]["population_sha256"], "a9a4ec44756f15a402770cb5503ecd2352b517e9267c15db0959b62e5ee5f95f")
        self.assertEqual(result["source"]["country_catalog_sha256"], "ba006d57b1fb243ff5a6d13a9fd1283e0a758ab6750cc4159eebbd454a98b462")
        self.assertEqual(result["coverage"]["catalog_countries"], 217)
        self.assertEqual(result["coverage"]["catalog_aggregate_entries"], 79)
        self.assertEqual(result["coverage"]["country_observations"], 217)
        self.assertEqual(result["coverage"]["country_omitted_from_indicator_response"], [])
        self.assertEqual(result["coverage"]["country_explicit_null"], [])
        self.assertEqual(result["coverage"]["aggregate_iso3_rows_excluded"], 44)
        self.assertEqual(result["coverage"]["aggregate_blank_iso3_rows_excluded"], 5)
        self.assertEqual(result["coverage"]["aggregate_explicit_null_rows_excluded"], 1)
        by_code = {row["country_iso3"]: row for row in result["countries"]}
        self.assertEqual(len(by_code), 217)
        self.assertEqual(by_code["KEN"]["population_persons"], 52217334)
        self.assertEqual(by_code["KEN"]["year"], 2020)
        self.assertNotIn("WLD", by_code)
        self.assertNotIn("AFE", by_code)
        self.assertTrue(all(row["missing"] is False for row in result["countries"]))
        self.assertEqual(result["join_key"], ["country_iso3", "year", "indicator", "source_vintage"])
        artifact = ROOT / "research_runners/wdi_global_population_2020_v0.json"
        self.assertEqual(artifact.read_text(encoding="utf-8"), json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    def test_changed_source_bytes_and_catalog_are_rejected(self):
        with self.assertRaisesRegex(wdi.GlobalWdiError, "SHA-256 mismatch"):
            wdi.parse(source_bytes(POPULATION) + b" ", source_bytes(CATALOG))
        with self.assertRaisesRegex(wdi.GlobalWdiError, "SHA-256 mismatch"):
            wdi.parse(source_bytes(POPULATION), source_bytes(CATALOG) + b" ")

    def test_blank_codes_must_resolve_to_distinct_catalog_aggregates(self):
        population_raw = source_bytes(POPULATION)
        catalog_raw = source_bytes(CATALOG)
        for identity, name, message in (
            ("KE", "Kenya", "not a unique catalog aggregate"),
            ("??", "Unknown", "not a unique catalog aggregate"),
            ("ZH", "Africa Eastern and Southern", "row coverage invalid"),
            ("XD", "Wrong name", "name mismatch"),
        ):
            source = json.loads(population_raw)
            row = next(x for x in source[1] if x["countryiso3code"] == "" and x["country"]["id"] == "XD")
            row["country"] = {"id": identity, "value": name}
            raw = json.dumps(source).encode("utf-8")
            # Deliberately re-pin ONLY this semantic mutant to exercise
            # catalogue checks behind the immutable byte guard.
            with self.subTest(identity=identity, name=name), patch.object(wdi, "POPULATION_SHA256", sha256(raw).hexdigest()):
                with self.assertRaisesRegex(wdi.GlobalWdiError, message):
                    wdi.parse(raw, catalog_raw)

    def test_base64_fixtures_are_exact_and_lossless(self):
        self.assertEqual(base64.b64encode(source_bytes(POPULATION)) + b"\n", POPULATION.read_bytes())
        self.assertEqual(base64.b64encode(source_bytes(CATALOG)) + b"\n", CATALOG.read_bytes())


if __name__ == "__main__":
    unittest.main()
