# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import json
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import patch

from research_runners import wdi_global_gdp_2020_v0 as gdp

ROOT = Path(__file__).resolve().parents[1]
GDP_FIXTURE = ROOT / "fixtures/worldbank_wdi_gdp_current_usd/global-ny-gdp-mktp-cd-2020.json.b64"
POP_FIXTURE = ROOT / "fixtures/worldbank_wdi_population/global-sp-poptotl-2020.json.b64"
CATALOG_FIXTURE = ROOT / "fixtures/worldbank_wdi_population/country-catalog.json.b64"


def source_bytes(path):
    return base64.b64decode(path.read_bytes().strip(), validate=True)


def pinned_gdp_source():
    return source_bytes(GDP_FIXTURE)


def make_changed_response(edit):
    envelope = json.loads(pinned_gdp_source(), parse_float=Decimal)
    edit(envelope)
    return gdp._json_number_dumps(envelope).encode("utf-8")


def parse_changed(raw):
    with patch.object(gdp, "SOURCE_SHA256", sha256(raw).hexdigest()):
        return gdp.parse(raw, source_bytes(POP_FIXTURE), source_bytes(CATALOG_FIXTURE))


class GlobalWdiGdpTests(unittest.TestCase):
    def test_actual_pinned_global_response_and_exact_decimal_values(self):
        raw = pinned_gdp_source()
        result = gdp.parse(raw, source_bytes(POP_FIXTURE), source_bytes(CATALOG_FIXTURE))
        self.assertEqual(sha256(raw).hexdigest(), gdp.SOURCE_SHA256)
        self.assertEqual(result["source"]["gdp_bytes"], 56405)
        self.assertEqual(result["coverage"]["catalog_countries"], 217)
        self.assertEqual(result["coverage"]["country_observed_values"], 210)
        self.assertEqual(result["coverage"]["country_explicit_null"],
                         ["ERI", "GIB", "MAF", "PRK", "SSD", "VGB", "YEM"])
        self.assertEqual(result["coverage"]["country_rows_omitted"], [])
        self.assertEqual(result["coverage"]["country_explicit_zero"], [])
        self.assertEqual(result["coverage"]["aggregate_iso3_rows_excluded"], 44)
        self.assertEqual(result["coverage"]["aggregate_blank_iso3_rows_excluded"], 5)
        self.assertEqual(result["coverage"]["aggregate_explicit_null_rows_excluded"], 1)
        rows = {row["country_iso3"]: row for row in result["countries"]}
        self.assertEqual(len(rows), 217)
        self.assertEqual(rows["USA"]["gdp_current_usd"], "21375281000000")
        self.assertEqual(rows["AFG"]["gdp_current_usd"], "19955929052.1496")
        self.assertEqual(rows["VGB"]["value_status"], "explicit_null")
        self.assertTrue(rows["VGB"]["missing"])
        self.assertNotIn("WLD", rows)
        self.assertNotIn("AFE", rows)
        self.assertEqual(result["join_key"], ["country_iso3", "year", "indicator", "source_vintage"])
        artifact = ROOT / "research_runners/wdi_global_gdp_2020_v0.json"
        self.assertEqual(artifact.read_text(encoding="utf-8"),
                         json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    def test_changed_exact_bytes_are_rejected(self):
        with self.assertRaisesRegex(gdp.GlobalGdpError, "SHA-256 mismatch"):
            gdp.parse(pinned_gdp_source() + b" ", source_bytes(POP_FIXTURE), source_bytes(CATALOG_FIXTURE))

    def test_omitted_row_is_distinct_from_null_and_zero(self):
        def omit(envelope):
            envelope[1] = [row for row in envelope[1] if row["countryiso3code"] != "AFG"]
            envelope[0]["total"] = len(envelope[1])
        result = parse_changed(make_changed_response(omit))
        afg = next(row for row in result["countries"] if row["country_iso3"] == "AFG")
        self.assertEqual(afg["value_status"], "row_omitted")
        self.assertIsNone(afg["gdp_current_usd"])
        self.assertEqual(result["coverage"]["country_rows_omitted"], ["AFG"])

        def zero(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "USA")["value"] = 0
        result = parse_changed(make_changed_response(zero))
        usa = next(row for row in result["countries"] if row["country_iso3"] == "USA")
        self.assertEqual(usa["gdp_current_usd"], "0")
        self.assertEqual(usa["value_status"], "observed")
        self.assertFalse(usa["missing"])
        self.assertEqual(result["coverage"]["country_explicit_zero"], ["USA"])

    def test_missing_value_and_foreign_identity_are_rejected(self):
        def missing_value(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "USA").pop("value")
        with self.assertRaisesRegex(gdp.GlobalGdpError, "explicit value or null"):
            parse_changed(make_changed_response(missing_value))

        def foreign(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "USA")["countryiso3code"] = "ZZZ"
        with self.assertRaisesRegex(gdp.GlobalGdpError, "foreign to catalog"):
            parse_changed(make_changed_response(foreign))

    def test_blank_codes_must_resolve_to_unique_catalog_aggregates(self):
        def blank_country(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "USA")["countryiso3code"] = ""
        with self.assertRaisesRegex(gdp.GlobalGdpError, "not a unique catalog aggregate"):
            parse_changed(make_changed_response(blank_country))

        def foreign_blank(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "")["country"]["id"] = "ZZZ"
        with self.assertRaisesRegex(gdp.GlobalGdpError, "not a unique catalog aggregate"):
            parse_changed(make_changed_response(foreign_blank))

        def wrong_name(envelope):
            next(row for row in envelope[1] if row["countryiso3code"] == "")["country"]["value"] = "wrong"
        with self.assertRaisesRegex(gdp.GlobalGdpError, "aggregate name mismatch"):
            parse_changed(make_changed_response(wrong_name))

        def double_aggregate(envelope):
            from copy import deepcopy
            catalog = json.loads(source_bytes(CATALOG_FIXTURE))[1]
            blank = deepcopy(next(row for row in envelope[1] if row["countryiso3code"] == ""))
            blank["countryiso3code"] = next(item["id"] for item in catalog
                                               if item["iso2Code"] == blank["country"]["id"])
            envelope[1].append(blank)
            envelope[0]["total"] = len(envelope[1])
        with self.assertRaisesRegex(gdp.GlobalGdpError, "response total mismatch"):
            parse_changed(make_changed_response(double_aggregate))

    def test_source_fixture_is_lossless(self):
        raw = pinned_gdp_source()
        self.assertEqual(base64.b64encode(raw) + b"\n", GDP_FIXTURE.read_bytes())


if __name__ == "__main__":
    unittest.main()
