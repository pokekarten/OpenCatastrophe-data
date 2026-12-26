# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Exact World Bank global 2020 current-USD GDP reference (source only)."""
from __future__ import annotations

import json
from decimal import Decimal
from hashlib import sha256

from research_runners import wdi_global_population_2020_v0 as population_roster
from research_runners.wdi_population_sample_v0 import _parse_wdi, WdiError

SOURCE_URL = "https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?date=2020&format=json&per_page=500"
SOURCE_SHA256 = "ccc8bb28ab9bc05762946ed5dbc9a28593996ffcab12ff701a3b32af80e55ccd"
SOURCE_VINTAGE = "2026-12-16"
INDICATOR = "NY.GDP.MKTP.CD"


class GlobalGdpError(ValueError):
    """Pinned GDP source or identity is invalid."""


def _no_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise GlobalGdpError("duplicate JSON field")
        result[key] = value
    return result


def _json_number_dumps(value) -> str:
    """Serialize source Decimal numbers as exact JSON numeric lexemes."""
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is int:
        return str(value)
    if type(value) is Decimal:
        if not value.is_finite():
            raise GlobalGdpError("non-finite source number")
        return str(value)
    if type(value) is str:
        return json.dumps(value, ensure_ascii=False)
    if type(value) is list:
        return "[" + ",".join(_json_number_dumps(item) for item in value) + "]"
    if type(value) is dict:
        return "{" + ",".join(json.dumps(key, ensure_ascii=False) + ":" + _json_number_dumps(item)
                               for key, item in value.items()) + "}"
    raise GlobalGdpError("unsupported source JSON value")


def parse(raw: bytes, population_raw: bytes, catalog_raw: bytes) -> dict:
    """Validate pinned GDP bytes and reuse the global population country roster.

    `population_raw` and `catalog_raw` are the exact pinned inputs already
    carried by the population companion PR. They establish the reviewed
    country/aggregate identity without copying the country catalog again.
    """
    try:
        roster = population_roster.parse(population_raw, catalog_raw)
    except (ValueError, TypeError) as exc:
        raise GlobalGdpError("pinned country roster rejected") from exc
    countries = {row["country_iso3"] for row in roster["countries"]}
    if type(raw) is not bytes or not raw:
        raise GlobalGdpError("GDP source bytes missing")
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise GlobalGdpError("GDP source SHA-256 mismatch")
    try:
        envelope = json.loads(raw, parse_float=Decimal, object_pairs_hook=_no_duplicate_pairs)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise GlobalGdpError("invalid GDP WDI JSON") from exc
    if type(envelope) is not list or len(envelope) != 2 or type(envelope[0]) is not dict or type(envelope[1]) is not list:
        raise GlobalGdpError("GDP response envelope invalid")
    meta, rows = envelope
    if (meta.get("page") != 1 or meta.get("pages") != 1 or meta.get("per_page") != 500
            or meta.get("total") != len(rows) or meta.get("sourceid") != "2"
            or meta.get("lastupdated") != SOURCE_VINTAGE):
        raise GlobalGdpError("GDP response coverage or vintage changed")

    # The pinned catalog was validated by the population owner above. Reuse
    # its aggregate classification and ISO2 identity; don't copy its bytes.
    catalog = json.loads(catalog_raw)
    catalog_by_code = {item["id"]: item for item in catalog[1]}
    catalog_by_iso2 = {item["iso2Code"]: item for item in catalog_by_code.values()}
    aggregate_codes = {code for code, item in catalog_by_code.items()
                       if item["region"]["id"] == "NA"}
    coded_rows = []
    blank_code_rows = []
    seen = set()
    blank_catalog_codes = set()
    for row in rows:
        if type(row) is not dict or type(row.get("country")) is not dict or type(row.get("indicator")) is not dict:
            raise GlobalGdpError("GDP country or indicator identity invalid")
        if row["indicator"].get("id") != INDICATOR or row.get("date") != "2020":
            raise GlobalGdpError("GDP indicator or year mismatch")
        if "value" not in row:
            raise GlobalGdpError("GDP row must preserve explicit value or null")
        value = row["value"]
        if value is not None and (type(value) not in (int, Decimal) or not Decimal(value).is_finite() or value < 0):
            raise GlobalGdpError("GDP must be finite nonnegative USD or explicit null")
        if row.get("unit") != "" or type(row.get("decimal")) is not int or row["decimal"] != 0:
            raise GlobalGdpError("GDP native unit metadata changed")
        code = row.get("countryiso3code")
        if type(code) is not str:
            raise GlobalGdpError("GDP ISO3 code invalid")
        if code == "":
            ident = row["country"].get("id")
            if type(ident) is not str or not ident:
                raise GlobalGdpError("GDP blank-code aggregate identity invalid")
            item = catalog_by_iso2.get(ident)
            if item is None or item["id"] not in aggregate_codes or item["id"] in blank_catalog_codes:
                raise GlobalGdpError("GDP blank-code row not a unique catalog aggregate")
            if type(row["country"].get("value")) is not str or row["country"]["value"].strip() != item["name"].strip():
                raise GlobalGdpError("GDP blank-code aggregate name mismatch")
            blank_catalog_codes.add(item["id"])
            blank_code_rows.append(row)
            continue
        if code not in catalog_by_code or code in seen:
            raise GlobalGdpError("GDP code is foreign to catalog or duplicated")
        catalog_item = catalog_by_code[code]
        if row["country"].get("id") != catalog_item.get("iso2Code"):
            raise GlobalGdpError("GDP ISO2/ISO3 identity mismatch")
        if code not in countries and code not in aggregate_codes:
            raise GlobalGdpError("GDP code is neither a country nor a classified aggregate")
        seen.add(code)
        coded_rows.append(row)
    if seen & countries != seen - aggregate_codes:
        raise GlobalGdpError("GDP country/aggregate identity mismatch")
    if len(rows) != meta["total"] or seen & blank_catalog_codes:
        raise GlobalGdpError("GDP response total mismatch")

    # Reuse the shared WDI row validator for all rows with an ISO3 code,
    # including aggregates. Blank-code aggregate rows were checked above.
    helper_meta = {"page": 1, "pages": 1, "per_page": len(coded_rows),
                   "total": len(coded_rows), "sourceid": meta["sourceid"],
                   "lastupdated": meta["lastupdated"]}
    helper_raw = _json_number_dumps([helper_meta, coded_rows]).encode("utf-8")
    helper_countries = tuple((row["countryiso3code"], row["country"]["id"])
                             for row in coded_rows)
    try:
        validated = _parse_wdi(
            helper_raw, source_sha256=sha256(helper_raw).hexdigest(), indicator=INDICATOR,
            unit="current US dollars (indicator definition)",
            scope="national annual GDP at current prices/current US dollars; not constant-price real GDP, geolocated exposure, insured value or loss",
            countries=helper_countries, years=("2020",), vintage=SOURCE_VINTAGE,
            value_kind="nonnegative_decimal", native_decimal=0, source_id="2")
    except WdiError as exc:
        raise GlobalGdpError("shared WDI validation rejected GDP response") from exc
    observations = {row["country"]: row for row in validated["observations"]}
    if set(observations) != seen:
        raise GlobalGdpError("shared WDI validation coverage mismatch")

    country_rows = []
    for code in sorted(countries):
        item = catalog_by_code[code]
        observation = observations.get(code)
        if observation is None:
            status = "row_omitted"
            value = None
        elif observation["missing"]:
            status = "explicit_null"
            value = None
        else:
            status = "observed"
            value = observation["value_decimal"]
        country_rows.append({
            "country_iso3": code,
            "country_iso2": item["iso2Code"],
            "country_name": item["name"],
            "year": 2020,
            "gdp_current_usd": value,
            "missing": status != "observed",
            "value_status": status,
        })
    actual_null = sorted(code for code in countries & seen if observations[code]["missing"])
    omitted = sorted(countries - seen)
    explicit_zero = sorted(code for code in countries & seen
                           if not observations[code]["missing"] and Decimal(observations[code]["value_decimal"]) == 0)
    aggregate_null = sum(observations[code]["missing"] for code in aggregate_codes & seen)
    aggregate_observed = aggregate_codes & seen
    return {
        "schema": "opencatastrophe.worldbank_wdi_gdp_current_usd_roster.v0",
        "indicator": INDICATOR,
        "year": 2020,
        "unit": "current US dollars (indicator definition)",
        "join_key": ["country_iso3", "year", "indicator", "source_vintage"],
        "source_vintage": SOURCE_VINTAGE,
        "country_definition": "Reuses the pinned population companion country catalog; region.id == NA aggregates excluded",
        "source": {
            "gdp_url": SOURCE_URL,
            "gdp_sha256": SOURCE_SHA256,
            "gdp_bytes": len(raw),
            "country_catalog_sha256": roster["source"]["country_catalog_sha256"],
            "world_bank_source_id": meta["sourceid"],
            "lastupdated": meta["lastupdated"],
        },
        "coverage": {
            "catalog_countries": len(countries),
            "country_observed_values": len(countries & seen) - len(actual_null),
            "country_explicit_null": actual_null,
            "country_rows_omitted": omitted,
            "country_explicit_zero": explicit_zero,
            "aggregate_iso3_rows_excluded": len(aggregate_observed),
            "aggregate_blank_iso3_rows_excluded": len(blank_code_rows),
            "aggregate_explicit_null_rows_excluded": aggregate_null + sum(row["value"] is None for row in blank_code_rows),
        },
        "scope": "Nominal GDP at current prices/current US dollars only. It is not inflation-adjusted real GDP and is not geolocated exposure, TIV, insured value, hazard, vulnerability or loss.",
        "countries": country_rows,
    }
