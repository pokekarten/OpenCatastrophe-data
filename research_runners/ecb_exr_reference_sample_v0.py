# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Pinned ECB reference-rate sample; informational, no transaction fixing."""
import csv
import hashlib
import io
import re
from datetime import date, timedelta
from decimal import Decimal

SOURCE_URL = "https://data-api.ecb.europa.eu/service/data/EXR/D.JPY+INR+THB.EUR.SP00.A?startPeriod=2025-12-22&endPeriod=2025-12-28&format=csvdata"
SOURCE_SHA256 = "7af32a3af753f736118889d5543afc99d20c3b922b0e5bfc7426c530105e97bd"
SOURCE_LAST_MODIFIED = "2026-12-24T14:57:06Z"
SOURCE_RETRIEVED = "2026-12-26T01:34:29Z"
CURRENCIES = {"JPY": 2, "INR": 4, "THB": 4}
DAYS = tuple((date(2025, 12, 22) + timedelta(days=i)).isoformat() for i in range(7))
OBSERVED = set(DAYS[:3])
FIELDS = "KEY,FREQ,CURRENCY,CURRENCY_DENOM,EXR_TYPE,EXR_SUFFIX,TIME_PERIOD,OBS_VALUE,OBS_STATUS,OBS_CONF,OBS_PRE_BREAK,OBS_COM,TIME_FORMAT,BREAKS,COLLECTION,COMPILING_ORG,DISS_ORG,DOM_SER_IDS,PUBL_ECB,PUBL_MU,PUBL_PUBLIC,UNIT_INDEX_BASE,COMPILATION,COVERAGE,DECIMALS,NAT_TITLE,SOURCE_AGENCY,SOURCE_PUB,TITLE,TITLE_COMPL,UNIT,UNIT_MULT".split(",")

class SourceError(ValueError):
    pass

def _observations(raw: bytes) -> dict:
    """Semantic validation independent of raw pin; exact decimal strings retained."""
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
        if reader.fieldnames != FIELDS:
            raise SourceError("unexpected ECB schema")
        result = {}
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise SourceError("wrong field count")
            c, day = row["CURRENCY"], row["TIME_PERIOD"]
            if c not in CURRENCIES or day not in OBSERVED or (c, day) in result:
                raise SourceError("unexpected/duplicate series or observation date")
            expected = {"KEY": f"EXR.D.{c}.EUR.SP00.A", "FREQ": "D",
                        "CURRENCY_DENOM": "EUR", "EXR_TYPE": "SP00", "EXR_SUFFIX": "A",
                        "UNIT": c, "UNIT_MULT": "0", "DECIMALS": str(CURRENCIES[c]),
                        "OBS_STATUS": "A", "OBS_CONF": "F", "TIME_FORMAT": "P1D",
                        "SOURCE_AGENCY": "4F0"}
            if any(row[k] != v for k,v in expected.items()):
                raise SourceError("series/units/status/precision mismatch")
            q = row["OBS_VALUE"]
            if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1," + str(CURRENCIES[c]) + r"})?", q) or Decimal(q) <= 0:
                raise SourceError("invalid positive ECB reference quote")
            result[c, day] = {"rate_decimal": q, "status": row["OBS_STATUS"], "confidentiality": row["OBS_CONF"]}
        if set(result) != {(c, d) for c in CURRENCIES for d in OBSERVED}:
            raise SourceError("pinned observed roster incomplete")
        return result
    except (UnicodeError, csv.Error) as exc:
        raise SourceError("invalid CSV") from exc

def parse(raw: bytes) -> dict:
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise SourceError("ECB raw SHA mismatch")
    observed = _observations(raw)
    rows = []
    for c in sorted(CURRENCIES):
        for d in DAYS:
            row = observed.get((c,d))
            rows.append({"series_id": f"EXR.D.{c}.EUR.SP00.A", "currency": c, "base_currency": "EUR",
                         "date": d, "unit": f"{c} per EUR", "series_decimals": CURRENCIES[c],
                         "availability": "observed" if row else "not_published_in_pinned_response",
                         **(row or {"rate_decimal": None, "status": None, "confidentiality": None})})
    return {"source": "ECB statistics", "source_url": SOURCE_URL, "sha256": SOURCE_SHA256,
            "retrieved_at": SOURCE_RETRIEVED, "http_last_modified": SOURCE_LAST_MODIFIED,
            "historical_publication_timestamp": None, "informational_only": True,
            "transaction_fixing_allowed": False, "observed_count": len(observed),
            "unknown_count": len(rows)-len(observed), "rows": rows}
