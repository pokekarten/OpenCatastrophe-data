# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Read the pinned CWON 2024 2020 produced-capital country roster."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re


ROSTER_PATH = (
    Path(__file__).resolve().parents[1]
    / "research/observations/cwon_produced_capital_2020_current_usd_v0.json"
)
ROSTER_SHA256 = "38870d475607f7ecf25173af4816cf607e7d56b069b0aa07081a59bcc7a9b741"
SOURCE_SHA256 = "b0e03e865c18783ec1ace8313ad201b5f4b54c5574b6a93260ab7daff32a2278"
SOURCE_BYTES = 4550824
SOURCE_URL = (
    "https://datacatalogfiles.worldbank.org/ddh-published-v2/0042066/9/"
    "DR0084043/CWON%202024%20Country%20Tool%20012225.xlsx"
)
SOURCE_CATALOG_URL = "https://datacatalog.worldbank.org/search/dataset/0042066/wealth-accounting"
SOURCE_SERIES = "NW.PCA.TO.IN.CD"
SOURCE_FIELD = "pk_cd"
ROW_FIELDS = {"country_code", "country_name", "year", "value_usd", "availability"}
TOP_FIELDS = {
    "schema", "source", "period", "scope", "interpretation",
    "source_value_semantics", "coverage", "observations",
}


class CwonError(ValueError):
    """Invalid CWON roster or source-value semantics."""


def _strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CwonError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value):
    raise CwonError(f"invalid JSON constant: {value}")


def classify_cell(value):
    """Keep an explicit workbook blank distinct from an observed numeric zero."""
    if value is None:
        return {"value_usd": None, "availability": "source_explicit_null"}
    if type(value) not in (int, float):
        raise CwonError("produced-capital cell must be numeric or explicit null")
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise CwonError("invalid produced-capital number") from exc
    if not number.is_finite() or number < 0:
        raise CwonError("produced-capital value must be finite and nonnegative")
    return {"value_usd": str(number), "availability": "observed"}


def validate_document(document):
    """Validate the pinned table structure and source-specific row semantics."""
    if type(document) is not dict or set(document) != TOP_FIELDS:
        raise CwonError("CWON roster top-level fields mismatch")
    if document["schema"] != "cwon-produced-capital-country-roster-v0" or document["period"] != 2020:
        raise CwonError("unsupported CWON roster schema or year")
    source = document["source"]
    if type(source) is not dict or (
        source.get("dataset_id") != "0042066"
        or source.get("sha256") != SOURCE_SHA256
        or source.get("bytes") != SOURCE_BYTES
        or source.get("url") != SOURCE_URL
        or source.get("catalog_url") != SOURCE_CATALOG_URL
        or source.get("workbook_codebook_series") != SOURCE_SERIES
        or source.get("workbook_field") != SOURCE_FIELD
        or source.get("unit") != "current US$"
        or source.get("license") != "CC-BY-4.0"
    ):
        raise CwonError("CWON source identity or measure mismatch")
    if type(document["observations"]) is not list or len(document["observations"]) != 151:
        raise CwonError("expected the 151-row workbook country scope")
    seen = set()
    statuses = {"observed": 0, "source_explicit_null": 0}
    zeros = 0
    ordered = []
    for row in document["observations"]:
        if type(row) is not dict or set(row) != ROW_FIELDS:
            raise CwonError("CWON observation fields mismatch")
        code = row["country_code"]
        name = row["country_name"]
        if type(code) is not str or re.fullmatch(r"[A-Z]{3}", code) is None:
            raise CwonError("invalid source country code")
        if type(name) is not str or not name.strip() or code in seen:
            raise CwonError("empty country name or duplicate country code")
        if type(row["year"]) is not int or row["year"] != 2020:
            raise CwonError("unexpected observation year")
        seen.add(code)
        ordered.append(code)
        if row["availability"] == "source_explicit_null":
            if row["value_usd"] is not None:
                raise CwonError("explicit-null status requires a null value")
            statuses["source_explicit_null"] += 1
        elif row["availability"] == "observed":
            value = row["value_usd"]
            if type(value) is not str or re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value) is None:
                raise CwonError("observed value must be a nonnegative decimal string")
            if Decimal(value) == 0:
                zeros += 1
            statuses["observed"] += 1
        else:
            raise CwonError("unknown availability state")
    if ordered != sorted(ordered):
        raise CwonError("country rows must be sorted by source country code")
    coverage = document["coverage"]
    if type(coverage) is not dict or coverage != {
        "workbook_country_rows_2020": 151,
        "observed": statuses["observed"],
        "source_explicit_null": statuses["source_explicit_null"],
        "numeric_zero": zeros,
        "omitted_within_workbook_roster": 0,
    }:
        raise CwonError("CWON coverage summary does not reconcile")
    return document


def parse(raw):
    """Read the compact derived roster, bound to its exact output bytes."""
    if type(raw) is not bytes or len(raw) > 100_000 or sha256(raw).hexdigest() != ROSTER_SHA256:
        raise CwonError("CWON roster bytes missing, oversized, or altered")
    try:
        document = json.loads(raw, object_pairs_hook=_strict_object, parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CwonError("invalid CWON roster JSON") from exc
    return validate_document(document)


def read_roster(path=ROSTER_PATH):
    path = Path(path)
    with path.open("rb") as stream:
        raw = stream.read(100_001)
    return parse(raw)
