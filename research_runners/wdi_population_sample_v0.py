# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pinned World Bank WDI population API sample validator (source only)."""
from hashlib import sha256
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


def _parse_wdi(raw: bytes, *, source_sha256: str, indicator: str, unit: str, scope: str) -> dict:
    if type(raw) is not bytes or not raw:
        raise WdiError("source bytes missing")
    digest = sha256(raw).hexdigest()
    if digest != source_sha256:
        raise WdiError("source SHA-256 mismatch")
    try:
        envelope = json.loads(raw)
        meta, rows = envelope
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise WdiError("invalid WDI JSON envelope") from exc
    if type(meta) is not dict or type(rows) is not list:
        raise WdiError("metadata and observation array required")
    if (meta.get("total") != 3 or len(rows) != 3 or meta.get("lastupdated") != "2026-12-16"
            or meta.get("page") != 1 or meta.get("pages") != 1 or meta.get("sourceid") != "2"):
        raise WdiError("pinned response coverage or vintage changed")
    seen = set()
    observations = []
    for row in rows:
        if (type(row) is not dict or row.get("indicator", {}).get("id") != indicator
                or row.get("countryiso3code") != "USA"):
            raise WdiError("country or indicator mismatch")
        year = row.get("date")
        if type(year) is not str or not re.fullmatch(r"20\d{2}", year) or year in seen:
            raise WdiError("invalid or duplicate observation year")
        seen.add(year)
        if "value" not in row:
            raise WdiError("missing value field; explicit null required")
        value = row["value"]
        if value is not None and (type(value) is not int or value < 0):
            raise WdiError("observation value must be nonnegative integer or explicit null")
        if row.get("unit") != "" or type(row.get("decimal")) is not int or row["decimal"] != 0:
            raise WdiError("unexpected native unit metadata")
        observations.append({"year": year, "value": value, "missing": value is None})
    if seen != {"2022", "2023", "2024"}:
        raise WdiError("incomplete annual window")
    return {"country": "USA", "indicator": indicator, "unit": unit,
            "period": ["2022", "2024"], "source_last_updated": meta["lastupdated"],
            "source_sha256": digest, "observations": observations,
            "scope": scope}
