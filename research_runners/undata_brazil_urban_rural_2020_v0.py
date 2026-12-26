# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pinned UNdata Brazil urban/rural population context for 2020."""
from __future__ import annotations

import csv
import io
import json
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import PurePosixPath
from zipfile import BadZipFile, ZipFile

SOURCE_URL = (
    "https://data.un.org/legacy/Handlers/DownloadHandler.ashx?"
    "DataFilter=tableCode%3a1%3bcountryCode%3a76&DataMartId=POP&Format=csv"
)
SOURCE_PAGE_URL = "https://data.un.org/Data.aspx?d=POP&f=tableCode%3A1%3BcountryCode%3A76"
TERMS_URL = "https://data.un.org/Host.aspx?Content=UNdataUse"
SOURCE_ZIP_SHA256 = "a1dc8437d36aba9f83507b1b4aedd3dcb8b2ab65da757d32059d6c3751752ed2"
SOURCE_CSV_SHA256 = "5a9ebf4141922a7a2a28e371607c31f847de039c12371d1262f609ddde0b2fd8"
SOURCE_MEMBER = "UNdata_Export_20261226_081457609.csv"
SOURCE_EXPORT_STAMP = "20261226_081457609"
COUNTRY_FILTER_CODE = "76"
COUNTRY_NAME = "Brazil"
TABLE_CODE = "1"
YEAR = "2020"
DATA_HEADER = [
    "Country or Area", "Year", "Area", "Sex", "Record Type", "Reliability",
    "Source Year", "Value", "Value Footnotes", "Value Footnotes",
]


class UNDataError(ValueError):
    """Pinned UNdata source or selected row is invalid."""


def _parse_decimal(value: str) -> Decimal | None:
    if value == "":
        return None
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise UNDataError("invalid population number") from exc
    if not result.is_finite() or result < 0:
        raise UNDataError("population value must be finite and nonnegative")
    return result


def parse(raw_zip: bytes) -> dict:
    """Validate exact UNdata export and project Brazil's 2020 area counts."""
    if type(raw_zip) is not bytes or not raw_zip:
        raise UNDataError("source bytes missing")
    digest = sha256(raw_zip).hexdigest()
    if digest != SOURCE_ZIP_SHA256:
        raise UNDataError("source ZIP SHA-256 mismatch")
    try:
        with ZipFile(io.BytesIO(raw_zip)) as archive:
            infos = archive.infolist()
            if len(infos) != 1 or infos[0].filename != SOURCE_MEMBER:
                raise UNDataError("unexpected UNdata archive member")
            info = infos[0]
            if (info.file_size > 100_000 or info.compress_size > 20_000
                    or PurePosixPath(info.filename).is_absolute()
                    or ".." in PurePosixPath(info.filename).parts):
                raise UNDataError("UNdata archive member outside size/path bounds")
            csv_bytes = archive.read(info)
    except (BadZipFile, OSError, RuntimeError) as exc:
        raise UNDataError("invalid UNdata ZIP source") from exc
    csv_digest = sha256(csv_bytes).hexdigest()
    if csv_digest != SOURCE_CSV_SHA256:
        raise UNDataError("source CSV SHA-256 mismatch")
    try:
        text = csv_bytes.decode("utf-8", errors="strict")
        records = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise UNDataError("invalid UTF-8/CSV source") from exc
    if not records or records[0] != DATA_HEADER:
        raise UNDataError("unexpected source table header")
    try:
        separator = records.index([], 1)
    except ValueError as exc:
        raise UNDataError("missing footnote section separator") from exc
    data_rows = records[1:separator]
    if not data_rows or len(data_rows) > 1_000:
        raise UNDataError("country export row count outside bound")

    footnote_header_index = separator + 1
    if footnote_header_index >= len(records) or records[footnote_header_index] != ["footnoteSeqID", "Footnote"]:
        raise UNDataError("UNdata footnote header changed")
    footnotes: dict[str, str] = {}
    for row in records[footnote_header_index + 1:]:
        if len(row) != 2 or not row[0].isdigit() or not row[1] or row[0] in footnotes:
            raise UNDataError("invalid or duplicate footnote row")
        footnotes[row[0]] = row[1]
    if set(footnotes) != {"1", "2", "3", "4", "5"}:
        raise UNDataError("UNdata footnote inventory changed")

    targets: dict[str, list[dict]] = {"Total": [], "Urban": [], "Rural": []}
    for row in data_rows:
        if len(row) != len(DATA_HEADER) or row[0] != COUNTRY_NAME:
            raise UNDataError("foreign country or malformed source record")
        country, year, area, sex, record_type, reliability, source_year, value, footnote_a, footnote_b = row
        if not year.isdigit() or not source_year.isdigit() or footnote_a != footnote_b:
            raise UNDataError("invalid year, source year, or repeated footnote column")
        amount = _parse_decimal(value)
        footnote_ids = [] if not footnote_a else footnote_a.split(",")
        if any(not number.isdigit() or number not in footnotes for number in footnote_ids):
            raise UNDataError("unknown source footnote reference")
        if area not in targets or sex not in {"Both Sexes", "Male", "Female"}:
            raise UNDataError("unexpected country area or sex category")
        if year == YEAR and sex == "Both Sexes":
            targets[area].append({
                "area": area,
                "year": int(year),
                "sex": sex,
                "record_type": record_type,
                "reliability": reliability,
                "source_year": int(source_year),
                "value_persons": None if amount is None else str(amount),
                "missing": amount is None,
                "value_status": "explicit_blank" if amount is None else "reported",
                "source_footnote_ids": footnote_ids,
                "source_footnotes": {number: footnotes[number] for number in footnote_ids},
            })
    for area, matches in targets.items():
        if len(matches) > 1:
            raise UNDataError("duplicate 2020 both-sexes area record")
        if not matches:
            targets[area] = [{
                "area": area, "year": int(YEAR), "sex": "Both Sexes",
                "value_persons": None, "missing": True, "value_status": "row_omitted",
                "record_type": None, "reliability": None, "source_year": None,
                "source_footnote_ids": [], "source_footnotes": {},
            }]
    areas = [targets[area][0] for area in ("Urban", "Rural")]
    return {
        "schema": "opencatastrophe.undata_brazil_urban_rural_population.v0",
        "source": {
            "provider": "UNdata / United Nations Statistics Division",
            "datamart": "POP",
            "table_code": TABLE_CODE,
            "table_name": "Population by sex and urban/rural residence",
            "country_filter_code": COUNTRY_FILTER_CODE,
            "country_name": COUNTRY_NAME,
            "export_stamp": SOURCE_EXPORT_STAMP,
            "download_url": SOURCE_URL,
            "table_url": SOURCE_PAGE_URL,
            "zip_sha256": digest,
            "csv_sha256": csv_digest,
            "zip_bytes": len(raw_zip),
            "csv_bytes": len(csv_bytes),
            "terms_url": TERMS_URL,
        },
        "year": int(YEAR),
        "unit": "persons (population count as supplied by UNdata)",
        "country_scope": "Brazil; UNdata filter countryCode=76; no aggregate rows",
        "urban_rural_scope": "Area labels Urban and Rural are retained from the national demographic statistics; they are not a harmonized geospatial built-up classification.",
        "record_scope": "Official UNdata Demographic Statistics Database records. The selected 2020 values are de jure estimates with source year 2024 and the source reliability label preserved; footnotes mark projection/unrevised status.",
        "not_exposure": "Population counts are national context only; they are not buildings, building stock, TIV, insured exposure, hazard, vulnerability or loss.",
        "areas": areas,
        "coverage": {
            "data_rows_in_pinned_country_export": len(data_rows),
            "target_2020_areas": ["Urban", "Rural"],
            "target_rows_present": sum(item["value_status"] != "row_omitted" for item in areas),
            "target_explicit_blank": [item["area"] for item in areas if item["value_status"] == "explicit_blank"],
            "target_rows_omitted": [item["area"] for item in areas if item["value_status"] == "row_omitted"],
            "aggregate_rows": 0,
        },
    }
