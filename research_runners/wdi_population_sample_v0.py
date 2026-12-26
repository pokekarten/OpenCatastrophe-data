# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pinned World Bank WDI population API sample validator (source only)."""
from hashlib import sha256
from decimal import Decimal
import math
import json
import re

SOURCE_URL = "https://api.worldbank.org/v2/country/USA/indicator/SP.POP.TOTL?date=2022%3A2024&format=json&per_page=10"
SOURCE_SHA256 = "6e9ec9c290adc19e46ce4226d8d78a757368227b2eb0e697075818f65999af5b"


class WdiError(ValueError):
    pass


def parse(raw: bytes) -> dict:
    return _parse_wdi(raw, source_sha256=SOURCE_SHA256, indicator="SP.POP.TOTL",
                      unit="persons (indicator definition)",
                      scope="national annual population indicator; not geolocated exposure, insured value, hazard or loss")


def _parse_wdi(raw: bytes, *, source_sha256: str, indicator: str, unit: str, scope: str,
               countries=(("USA", "US"),), years=("2022", "2023", "2024"),
               vintage="2026-12-16", value_kind="nonnegative_integer", native_decimal=0,
               source_id="2") -> dict:
    """Shared pinned World Bank indicator API validator; existing WDI shape is stable."""
    if type(raw) is not bytes or not raw:
        raise WdiError("source bytes missing")
    digest = sha256(raw).hexdigest()
    if digest != source_sha256:
        raise WdiError("source SHA-256 mismatch")
    try:
        meta, rows = json.loads(raw, parse_float=Decimal)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise WdiError("invalid WDI JSON envelope") from exc
    if type(meta) is not dict or type(rows) is not list:
        raise WdiError("metadata and observation array required")
    country_ids = dict(countries)
    expected = {(c, year) for c in country_ids for year in years}
    if (type(meta.get("total")) is not int or meta["total"] != len(expected)
            or len(rows) != len(expected) or meta.get("lastupdated") != vintage
            or type(meta.get("page")) is not int or meta["page"] != 1
            or type(meta.get("pages")) is not int or meta["pages"] != 1 or meta.get("sourceid") != source_id):
        raise WdiError("pinned response coverage or vintage changed")
    if value_kind not in ("nonnegative_integer", "signed_decimal", "nonnegative_decimal"):
        raise WdiError("unknown value kind")
    seen = set()
    observations = []
    for row in rows:
        if type(row) is not dict or type(row.get("indicator")) is not dict or type(row.get("country")) is not dict:
            raise WdiError("country or indicator mismatch")
        country = row.get("countryiso3code")
        if (type(country) is not str or country not in country_ids
                or row["country"].get("id") != country_ids[country]
                or row["indicator"].get("id") != indicator):
            raise WdiError("country or indicator mismatch")
        year = row.get("date")
        if type(year) is not str or not re.fullmatch(r"20\d{2}", year) or (country, year) in seen:
            raise WdiError("invalid or duplicate observation year")
        seen.add((country, year))
        if "value" not in row:
            raise WdiError("missing value field; explicit null required")
        value = row["value"]
        observation = {"year": year, "value": value, "missing": value is None}
        if value_kind == "nonnegative_integer":
            if value is not None and (type(value) is not int or value < 0):
                raise WdiError("observation value must be nonnegative integer or explicit null")
        else:
            if value is not None:
                if (type(value) not in (int, Decimal) or not Decimal(value).is_finite()
                        or (value_kind == "nonnegative_decimal" and value < 0)):
                    raise WdiError("observation value must be finite "+("nonnegative" if value_kind=="nonnegative_decimal" else "signed")+" decimal or explicit null")
                try:
                    numeric = float(value)
                except OverflowError as exc:
                    raise WdiError("observation value must be finite "+("nonnegative" if value_kind=="nonnegative_decimal" else "signed")+" decimal or explicit null") from exc
                if not math.isfinite(numeric):
                    raise WdiError("observation value must be finite "+("nonnegative" if value_kind=="nonnegative_decimal" else "signed")+" decimal or explicit null")
                observation["value"] = numeric
                observation["value_decimal"] = str(value)
            else:
                observation["value_decimal"] = None
        if (row.get("unit") != "" or type(row.get("decimal")) is not int
                or row["decimal"] != native_decimal):
            raise WdiError("unexpected native unit metadata")
        if len(country_ids) != 1:
            observation["country"] = country
        observations.append(observation)
    if seen != expected:
        raise WdiError("incomplete annual window")
    result = {"indicator": indicator, "unit": unit,
              "period": [min(years), max(years)], "source_last_updated": meta["lastupdated"],
              "source_sha256": digest, "observations": observations, "scope": scope}
    if len(country_ids) == 1:
        return {"country": next(iter(country_ids)), **result}
    return {"countries": sorted(country_ids), **result}
