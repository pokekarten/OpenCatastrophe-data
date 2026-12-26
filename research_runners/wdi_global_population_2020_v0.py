# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Exact World Bank 2020 global population reference roster (source only)."""
from __future__ import annotations

import json
import re
from hashlib import sha256
from decimal import Decimal

from research_runners.wdi_population_sample_v0 import _parse_wdi, WdiError

POPULATION_URL = "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=2020&format=json&per_page=500"
COUNTRY_CATALOG_URL = "https://api.worldbank.org/v2/country?format=json&per_page=500"
POPULATION_SHA256 = "a9a4ec44756f15a402770cb5503ecd2352b517e9267c15db0959b62e5ee5f95f"
COUNTRY_CATALOG_SHA256 = "ba006d57b1fb243ff5a6d13a9fd1283e0a758ab6750cc4159eebbd454a98b462"
SOURCE_VINTAGE = "2026-12-16"
INDICATOR = "SP.POP.TOTL"


class GlobalWdiError(ValueError):
    """Pinned source or country identity is invalid."""


def _no_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise GlobalWdiError("duplicate JSON field")
        result[key] = value
    return result


def _load(raw: bytes, expected_sha: str, description: str):
    if type(raw) is not bytes or not raw:
        raise GlobalWdiError(description + " source bytes missing")
    if sha256(raw).hexdigest() != expected_sha:
        raise GlobalWdiError(description + " SHA-256 mismatch")
    try:
        return json.loads(raw, parse_float=Decimal, object_pairs_hook=_no_duplicate_pairs)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise GlobalWdiError(description + " invalid JSON") from exc


def parse(population_raw: bytes, catalog_raw: bytes) -> dict:
    """Validate the exact pinned API bytes and return country-only 2020 values.

    The WDI endpoint also returns aggregate groups. The separately pinned
    country catalog marks these with region.id == "NA"; they are counted and
    excluded. Records without an ISO3 code are separately accounted for.
    """
    population = _load(population_raw, POPULATION_SHA256, "population")
    catalog = _load(catalog_raw, COUNTRY_CATALOG_SHA256, "country catalog")
    if type(population) is not list or len(population) != 2 or type(population[0]) is not dict or type(population[1]) is not list:
        raise GlobalWdiError("population response envelope invalid")
    if type(catalog) is not list or len(catalog) != 2 or type(catalog[0]) is not dict or type(catalog[1]) is not list:
        raise GlobalWdiError("country catalog envelope invalid")

    pop_meta, rows = population
    if (pop_meta.get("page") != 1 or pop_meta.get("pages") != 1 or pop_meta.get("per_page") != 500
            or pop_meta.get("total") != len(rows) or pop_meta.get("sourceid") != "2"
            or pop_meta.get("lastupdated") != SOURCE_VINTAGE):
        raise GlobalWdiError("population response coverage or vintage changed")
    cat_meta, catalog_rows = catalog
    if (cat_meta.get("page") != 1 or cat_meta.get("pages") != 1 or cat_meta.get("per_page") != "500"
            or cat_meta.get("total") != len(catalog_rows)):
        raise GlobalWdiError("country catalog coverage changed")

    catalog_by_code = {}
    catalog_by_iso2 = {}
    actual = set()
    aggregates = set()
    for item in catalog_rows:
        if type(item) is not dict or type(item.get("region")) is not dict:
            raise GlobalWdiError("country catalog identity invalid")
        code, iso2 = item.get("id"), item.get("iso2Code")
        region = item["region"].get("id")
        if type(code) is not str or not re.fullmatch(r"[A-Z]{3}", code) or type(iso2) is not str or not iso2:
            raise GlobalWdiError("country catalog code invalid")
        if code in catalog_by_code or iso2 in catalog_by_iso2 or type(region) is not str or not region:
            raise GlobalWdiError("duplicate or unclassified country catalog code")
        catalog_by_code[code] = item
        catalog_by_iso2[iso2] = item
        (aggregates if region == "NA" else actual).add(code)
    if len(catalog_by_code) != cat_meta["total"]:
        raise GlobalWdiError("country catalog total mismatch")

    coded_rows = []
    blank_code_rows = []
    observed_codes = set()
    blank_catalog_codes = set()
    for row in rows:
        if type(row) is not dict or type(row.get("country")) is not dict or type(row.get("indicator")) is not dict:
            raise GlobalWdiError("population row identity invalid")
        if row["indicator"].get("id") != INDICATOR or row.get("date") != "2020":
            raise GlobalWdiError("population indicator or year mismatch")
        if "value" not in row:
            raise GlobalWdiError("population row must preserve explicit value or null")
        value = row["value"]
        if value is not None and (type(value) is not int or value < 0):
            raise GlobalWdiError("population value must be a nonnegative integer or explicit null")
        if row.get("unit") != "" or type(row.get("decimal")) is not int or row["decimal"] != 0:
            raise GlobalWdiError("population native unit metadata changed")
        code = row.get("countryiso3code")
        if type(code) is not str:
            raise GlobalWdiError("population ISO3 code invalid")
        if code == "":
            ident = row["country"].get("id")
            if type(ident) is not str or not ident:
                raise GlobalWdiError("blank-code aggregate identity invalid")
            item = catalog_by_iso2.get(ident)
            # A missing ISO3 in the indicator response is not itself evidence
            # that this is an aggregate. Resolve the unique catalog ISO2 role.
            if item is None or item["id"] not in aggregates or item["id"] in blank_catalog_codes:
                raise GlobalWdiError("blank-code row not a unique catalog aggregate")
            if type(row["country"].get("value")) is not str or row["country"]["value"].strip() != item["name"].strip():
                raise GlobalWdiError("blank-code aggregate name mismatch")
            blank_catalog_codes.add(item["id"])
            blank_code_rows.append(row)
            continue
        if code not in catalog_by_code or code in observed_codes:
            raise GlobalWdiError("population country code absent from catalog or duplicated")
        item = catalog_by_code[code]
        if row["country"].get("id") != item.get("iso2Code"):
            raise GlobalWdiError("population ISO2/ISO3 identity mismatch")
        observed_codes.add(code)
        coded_rows.append(row)
    if len(rows) != pop_meta["total"] or observed_codes & blank_catalog_codes:
        raise GlobalWdiError("population row coverage invalid")
    if observed_codes - (actual | aggregates):
        raise GlobalWdiError("population code is not classified by country catalog")

    # Reuse the repository's shared WDI row validator for every row with an
    # ISO3 code, including aggregates. The unclassified blank-code group rows
    # are validated above and remain excluded from country-level output.
    helper_meta = {"page": 1, "pages": 1, "per_page": len(coded_rows),
                   "total": len(coded_rows), "sourceid": pop_meta["sourceid"],
                   "lastupdated": pop_meta["lastupdated"]}
    helper_raw = json.dumps([helper_meta, coded_rows], ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
    dynamic_countries = tuple((row["countryiso3code"], row["country"]["id"]) for row in coded_rows)
    validated = _parse_wdi(
        helper_raw, source_sha256=sha256(helper_raw).hexdigest(), indicator=INDICATOR,
        unit="persons (indicator definition)",
        scope="national annual population reference; not geolocated exposure, insured value, hazard or loss",
        countries=dynamic_countries, years=("2020",), vintage=SOURCE_VINTAGE,
        value_kind="nonnegative_integer", native_decimal=0, source_id="2")
    observations = {entry["country"]: entry for entry in validated["observations"]}
    if set(observations) != observed_codes:
        raise GlobalWdiError("shared WDI validation coverage mismatch")

    country_rows = []
    for code in sorted(actual):
        item = catalog_by_code[code]
        observation = observations.get(code)
        country_rows.append({
            "country_iso3": code,
            "country_iso2": item["iso2Code"],
            "country_name": item["name"],
            "year": 2020,
            "population_persons": None if observation is None else observation["value"],
            "missing": observation is None or observation["missing"],
        })

    actual_observed = actual & observed_codes
    actual_omitted = sorted(actual - observed_codes)
    actual_null = sorted(code for code in actual_observed if observations[code]["missing"])
    aggregate_observed = aggregates & observed_codes
    aggregate_null = sum(observations[code]["missing"] for code in aggregate_observed)
    return {
        "schema": "opencatastrophe.worldbank_wdi_population_roster.v0",
        "indicator": INDICATOR,
        "year": 2020,
        "unit": "persons (indicator definition)",
        "join_key": ["country_iso3", "year", "indicator", "source_vintage"],
        "source_vintage": SOURCE_VINTAGE,
        "country_definition": "World Bank country catalog records whose region.id is not NA; aggregates excluded",
        "source": {
            "population_url": POPULATION_URL,
            "population_sha256": POPULATION_SHA256,
            "population_bytes": len(population_raw),
            "country_catalog_url": COUNTRY_CATALOG_URL,
            "country_catalog_sha256": COUNTRY_CATALOG_SHA256,
            "country_catalog_bytes": len(catalog_raw),
            "world_bank_source_id": pop_meta["sourceid"],
            "lastupdated": pop_meta["lastupdated"],
        },
        "coverage": {
            "catalog_countries": len(actual),
            "catalog_aggregate_entries": len(aggregates),
            "country_observations": len(actual_observed),
            "country_omitted_from_indicator_response": actual_omitted,
            "country_explicit_null": actual_null,
            "aggregate_iso3_rows_excluded": len(aggregate_observed),
            "aggregate_blank_iso3_rows_excluded": len(blank_code_rows),
            "aggregate_explicit_null_rows_excluded": aggregate_null + sum(row["value"] is None for row in blank_code_rows),
        },
        "scope": "National annual population reference only. It is not geolocated exposure, TIV, insured value, hazard, vulnerability or loss; do not infer or substitute those quantities.",
        "countries": country_rows,
    }
