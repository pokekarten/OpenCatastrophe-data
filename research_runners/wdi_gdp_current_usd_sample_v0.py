"""Pinned World Bank WDI GDP sample validator (source intake only)."""
from hashlib import sha256
import json
import re

SOURCE_URL = "https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.CD?date=2022%3A2024&format=json&per_page=10"
SOURCE_SHA256 = "fe13e9f5309a02204ea38fb1c61e0cace2004674df45f610a0f323f19f471058"


class WdiGdpError(ValueError):
    pass


def parse(raw: bytes) -> dict:
    if type(raw) is not bytes or not raw:
        raise WdiGdpError("source bytes missing")
    digest = sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise WdiGdpError("source SHA-256 mismatch")
    try:
        envelope = json.loads(raw)
        meta, rows = envelope
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise WdiGdpError("invalid WDI JSON envelope") from exc
    if type(meta) is not dict or type(rows) is not list:
        raise WdiGdpError("metadata and observation array required")
    if (meta.get("sourceid") != "2" or meta.get("total") != 3 or len(rows) != 3
            or meta.get("lastupdated") != "2026-12-16"):
        raise WdiGdpError("pinned source, coverage or vintage changed")
    seen = set()
    observations = []
    for row in rows:
        if (type(row) is not dict or row.get("indicator", {}).get("id") != "NY.GDP.MKTP.CD"
                or row.get("countryiso3code") != "USA"):
            raise WdiGdpError("country or indicator mismatch")
        year = row.get("date")
        if type(year) is not str or not re.fullmatch(r"20\d{2}", year) or year in seen:
            raise WdiGdpError("invalid or duplicate observation year")
        seen.add(year)
        value = row.get("value")
        if value is not None and (type(value) is not int or value < 0):
            raise WdiGdpError("GDP value must be nonnegative integer or explicit null")
        if row.get("unit") != "" or type(row.get("decimal")) is not int:
            raise WdiGdpError("unexpected native unit metadata")
        observations.append({"year": year, "value": value, "missing": value is None})
    if seen != {"2022", "2023", "2024"}:
        raise WdiGdpError("incomplete annual window")
    return {
        "country": "USA",
        "indicator": "NY.GDP.MKTP.CD",
        "unit": "current US dollars (indicator definition)",
        "period": ["2022", "2024"],
        "source_last_updated": meta["lastupdated"],
        "source_sha256": digest,
        "observations": observations,
        "scope": "national annual GDP at current prices/current US$; not constant-price real GDP, geolocated exposure, insured value or loss",
    }
