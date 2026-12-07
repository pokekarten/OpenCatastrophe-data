# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Aggregate-only Marche 2022 observed component-damage frequency by outside flood depth.

This is a SINGLE-EVENT, NONREPRESENTATIVE, selected-and-affected survey preview.
It is not an insured loss curve, insurer claim probability, money/TIV ratio,
OEP/AEP, independent holdout, causal curve or production vulnerability model.

Inputs: caller-owned exact v1.0.1 ZIPs outside Git. The imported original
source audit pins hashes, verifies dictionary units and counts 247 valid hw
observations. This module never writes or outputs IDs/coordinates/raw rows.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

from research_runners.marche_2022_survey_original_preflight_v0 import (
    MAX_TOTAL_UNCOMPRESSED, PREFIX, SourceStructureError,
    _cell_text, _read_original, _shared_strings, _zip_checked,
)
from research_runners.marche_2022_water_surface_elevation_probe_v0 import audit_original

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
Z = 1.96  # descriptive Wilson binomial interval; not corrected for selection/cluster bias
MIN_BIN_N = 10
MIN_POSITIVE = 3
MIN_NEGATIVE = 3
DEPTH_BINS = ("[0,0.5)", "[0.5,1)", "[1,2)", "[2,inf)")
SOURCE = {
    "industrial": {
        "depth_col": "AY", "outcome_col": "BK",
        "outcome_header": "Building structure and plants",
        "outcome_section": "Observed damage",
        "dictionary_aspect": "Observed damage",
        "dictionary_field": "Building structure and plants",
        "expected": {"parents": 133, "depth_present": 126, "outcome_present": 127, "paired": 121},
        "outcome_label": "reported building structure and plants damage",
    },
    "residential": {
        "depth_col": "AG", "outcome_col": "AX",
        "outcome_header": "Damage",
        "outcome_section": "Damage to external coating/plaster",
        "dictionary_aspect": "Damage to external coating/perimeter",
        "dictionary_field": "Damage",
        "expected": {"parents": 123, "depth_present": 121, "outcome_present": 122, "paired": 120},
        "outcome_label": "reported damage to external coating/plaster",
    },
}


def _depth(text: str) -> Decimal | None:
    value = text.strip()
    if not value or value == "-":
        return None
    # Decimal accepts underscores (e.g. "1_0" as 10), which are not
    # valid publisher worksheet numeric literals; reject them explicitly.
    if "_" in value:
        raise SourceStructureError("Unexpected non-numeric outside-depth code")
    try:
        num = Decimal(value)
    except InvalidOperation as exc:
        raise SourceStructureError("Unexpected non-numeric outside-depth code") from exc
    if not num.is_finite() or num < 0 or num > 10:
        raise SourceStructureError("Invalid outside-depth value in metres")
    return num


def _binary(text: str, sector: str) -> int | None:
    value = text.strip().lower()
    if value in ("", "-"):
        return None
    allowed = {"0": 0, "1": 1} if sector == "industrial" else {"no": 0, "yes": 1}
    if value not in allowed:
        raise SourceStructureError("Unexpected outcome field coding")
    return allowed[value]


def _bin(depth: Decimal) -> str:
    if depth < Decimal("0.5"):
        return DEPTH_BINS[0]
    if depth < Decimal("1"):
        return DEPTH_BINS[1]
    if depth < Decimal("2"):
        return DEPTH_BINS[2]
    return DEPTH_BINS[3]


def _wilson(pos: int, n: int) -> tuple[float, float]:
    phat = pos / n
    z2 = Z * Z
    center = (phat + z2 / (2 * n)) / (1 + z2 / n)
    half = Z * math.sqrt(phat * (1 - phat) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    # Avoid float round-off yielding a tiny negative lower bound at p=0.
    return max(0.0, center - half), min(1.0, center + half)


def _dictionary_outcome_contract(book: bytes, sector: str) -> None:
    cfg = SOURCE[sector]
    with _zip_checked(book, max_entries=100, max_total=MAX_TOTAL_UNCOMPRESSED) as z:
        try:
            root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
            strings = _shared_strings(z)
        except (ET.ParseError, KeyError) as exc:
            raise SourceStructureError("Original outcome dictionary missing") from exc
    matches = 0
    for row in root.iter(NS + "row"):
        fields: dict[str, str] = {}
        for cell in row.findall(NS + "c"):
            match = re.fullmatch(r"([A-Z]+)(\d+)", cell.get("r", ""))
            if match and match.group(1) in ("B", "C", "D", "E"):
                fields[match.group(1)] = _cell_text(cell, strings).strip()
        if (fields.get("B") == cfg["dictionary_aspect"]
            and fields.get("C") == cfg["dictionary_field"]):
            if fields.get("D") != "boolean" or not all(
                q in fields.get("E", "").lower()
                for q in (("0", "1") if sector == "industrial" else ("yes", "no"))
            ):
                raise SourceStructureError("Publisher outcome coding/dictionary changed")
            matches += 1
    if matches != 1:
        raise SourceStructureError("Publisher outcome identity could not be established")


def _summarize(pairs: list[tuple[Decimal, int]], *, sector: str) -> dict:
    # This helper can also be called directly by research consumers; never
    # permit malformed inputs to produce apparently valid damage frequencies.
    if sector not in SOURCE:
        raise SourceStructureError("Unknown source sector for component damage")
    bins: dict[str, Counter[str]] = {name: Counter() for name in DEPTH_BINS}
    for item in pairs:
        if not isinstance(item, tuple) or len(item) != 2:
            raise SourceStructureError("Invalid paired observation structure")
        depth, damage = item
        if (type(depth) is not Decimal or not depth.is_finite()
                or depth < 0 or depth > 10):
            raise SourceStructureError("Invalid outside-depth observation in metres")
        if type(damage) is not int or damage not in (0, 1):
            raise SourceStructureError("Invalid binary component-damage observation")
        bin_count = bins[_bin(depth)]
        bin_count["n"] += 1
        bin_count["yes"] += damage
    published = []
    for name in DEPTH_BINS:
        n, yes = bins[name]["n"], bins[name]["yes"]
        no = n - yes
        # Suppress small slices AND sparse positive/negative cells. Never emit
        # individual rows or the suppressed positive counts through totals.
        if n < MIN_BIN_N or yes < MIN_POSITIVE or no < MIN_NEGATIVE:
            published.append({"outside_depth_m": name, "suppressed": True})
            continue
        low, high = _wilson(yes, n)
        published.append({
            "outside_depth_m": name, "suppressed": False,
            "surveyed_properties_with_both_values": n,
            "reported_damage_yes": yes,
            "observed_sample_fraction": round(yes / n, 4),
            "descriptive_wilson95_lower": round(low, 4),
            "descriptive_wilson95_upper": round(high, 4),
        })
    # A known sector-wide total makes a single hidden bin reconstructable.
    # Withhold the last otherwise-disclosable bin as a complementary cell;
    # do not expose which withheld cell was primary or its counts.
    if sum(item["suppressed"] for item in published) == 1:
        index = max(i for i, item in enumerate(published) if not item["suppressed"])
        published[index] = {"outside_depth_m": DEPTH_BINS[index], "suppressed": True}
    return {
        "sector": sector,
        "outcome_label": SOURCE[sector]["outcome_label"],
        "series_label": "within-survey conditional observed component frequency",
        "published_depth_bins": published,
        "suppression_min_bin_n": MIN_BIN_N,
        "suppression_min_each_binary_class": MIN_POSITIVE,
        "wilson95_adjusted_for_survey_selection_or_spatial_clusters": False,
        "single_event_2022_09_15": True,
        "not_insured_loss_probability": True,
        "not_monetary_damage_ratio": True,
        "model_admitted": False,
        "raw_rows_or_coordinates_exported": False,
    }


def audit_sector(data: bytes, sector: str) -> dict:
    if sector not in SOURCE:
        raise SourceStructureError("Unexpected source sector")
    cfg = SOURCE[sector]
    # Fixed original ZIP SHA-256/MD5, form structure, parent counts,
    # actual hw-unit/derived-datum definitions and storage count checks.
    prior = audit_original(data, sector)
    with _zip_checked(data, max_entries=30, max_total=MAX_TOTAL_UNCOMPRESSED) as z:
        f = z.read(PREFIX[sector] + "Form_A.xlsx")
        dic = z.read(PREFIX[sector] + (
            "Data_dictionary.xlsx" if sector == "industrial" else "Data dictionary.xlsx"
        ))
    _dictionary_outcome_contract(dic, sector)
    with _zip_checked(f, max_entries=100, max_total=MAX_TOTAL_UNCOMPRESSED) as w:
        try:
            root = ET.fromstring(w.read("xl/worksheets/sheet1.xml"))
            strings = _shared_strings(w)
        except (ET.ParseError, KeyError) as exc:
            raise SourceStructureError("Original Form A worksheet missing") from exc
    ids: set[str] = set()
    counts: Counter[str] = Counter()
    pairs: list[tuple[Decimal, int]] = []
    for row in root.iter(NS + "row"):
        index = int(row.get("r", "0"))
        if index < 2:
            continue
        columns: dict[str, str] = {}
        for cell in row.findall(NS + "c"):
            match = re.fullmatch(r"([A-Z]+)(\d+)", cell.get("r", ""))
            if not match or int(match.group(2)) != index:
                raise SourceStructureError("Unexpected original workbook coordinate")
            col = match.group(1)
            if col in ("A", cfg["depth_col"], cfg["outcome_col"]):
                if col in columns:
                    raise SourceStructureError("Duplicate Form A relevant cell")
                columns[col] = _cell_text(cell, strings)
        if index == 2:
            if columns.get(cfg["outcome_col"], "").strip() != cfg["outcome_section"]:
                raise SourceStructureError("Expected source outcome section has changed")
        if index == 3:
            if columns.get(cfg["depth_col"], "").strip() != "hw" or \
               columns.get(cfg["outcome_col"], "").strip() != cfg["outcome_header"]:
                raise SourceStructureError("Original outcome/water-depth column labels mismatch")
            continue
        if index < 4 or not columns.get("A", "").strip():
            continue
        key = columns["A"].strip()
        if key in ids:
            raise SourceStructureError("Duplicate Form A parent")
        ids.add(key)
        depth = _depth(columns.get(cfg["depth_col"], ""))
        outcome = _binary(columns.get(cfg["outcome_col"], ""), sector)
        counts["parents"] += 1
        if depth is not None:
            counts["depth_present"] += 1
        if outcome is not None:
            counts["outcome_present"] += 1
        if depth is not None and outcome is not None:
            counts["paired"] += 1
            pairs.append((depth, outcome))
    if {k: counts[k] for k in cfg["expected"]} != cfg["expected"]:
        raise SourceStructureError("Published Form A join coverage has changed")
    if len(ids) != prior["parent_count"]:
        raise SourceStructureError("Parent counts disagree with frozen source audit")
    return _summarize(pairs, sector=sector)


def _aggregate_report(industrial: dict, residential: dict) -> dict:
    return {
        "source_release": "10.5281/zenodo.17457884",
        "aggregation_only": True,
        "not_admitted": True,
        "independent_event_holdout": False,
        "selection_bias_adjusted": False,
        "industrial": industrial,
        "residential": residential,
    }


def _canonical_json(value: object) -> str:
    # Typed JSON equality distinguishes false/0 and true/1.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def validate_aggregate_report(report: object) -> None:
    """Check a public receipt's disclosure shape and arithmetic, not its origin."""
    if type(report) is not dict:
        raise SourceStructureError("Invalid public aggregate report")
    summaries = {}
    for sector, config in SOURCE.items():
        summary = report.get(sector)
        bins = summary.get("published_depth_bins") if type(summary) is dict else None
        if type(bins) is not list or len(bins) != len(DEPTH_BINS):
            raise SourceStructureError("Invalid public aggregate bins")
        expected = _summarize([], sector=sector)
        depth_bins = expected["published_depth_bins"]
        disclosed = 0
        for index, item in enumerate(bins):
            if type(item) is not dict:
                raise SourceStructureError("Invalid public aggregate cell")
            if item.get("suppressed") is False:
                n = item.get("surveyed_properties_with_both_values")
                yes = item.get("reported_damage_yes")
                if (type(n) is not int or type(yes) is not int
                        or not MIN_BIN_N <= n <= config["expected"]["paired"]
                        or yes < MIN_POSITIVE or n - yes < MIN_NEGATIVE):
                    raise SourceStructureError("Invalid disclosed support or class counts")
                disclosed += n
                low, high = _wilson(yes, n)
                depth_bins[index] = {
                    "outside_depth_m": DEPTH_BINS[index], "suppressed": False,
                    "surveyed_properties_with_both_values": n,
                    "reported_damage_yes": yes,
                    "observed_sample_fraction": round(yes / n, 4),
                    "descriptive_wilson95_lower": round(low, 4),
                    "descriptive_wilson95_upper": round(high, 4),
                }
        if sum(item.get("suppressed") is True for item in bins) == 1:
            raise SourceStructureError("Single withheld bin permits complementary disclosure")
        if disclosed > config["expected"]["paired"]:
            raise SourceStructureError("Disclosed support exceeds source bounds")
        summaries[sector] = expected
    expected = _aggregate_report(summaries["industrial"], summaries["residential"])
    if _canonical_json(report) != _canonical_json(expected):
        raise SourceStructureError("Public aggregate shape, flags, or arithmetic disagree")


def _unique_json_fields(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise SourceStructureError("Duplicate public aggregate field")
        result[key] = value
    return result


def _check_public_file(path: Path) -> None:
    if not path.is_file():
        raise SourceStructureError("Public aggregate must be a regular file")
    limit = 64 * 1024
    with path.open("rb") as source:
        raw = source.read(limit + 1)
    if len(raw) > limit:
        raise SourceStructureError("Public aggregate exceeds byte limit")
    report = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_json_fields)
    validate_aggregate_report(report)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--industrial-zip", type=Path)
    parser.add_argument("--residential-zip", type=Path)
    parser.add_argument("--verify-aggregate-json", type=Path,
                        help="Check aggregate schema/arithmetic without reading original ZIPs")
    args = parser.parse_args()
    if args.verify_aggregate_json is not None:
        if args.industrial_zip is not None or args.residential_zip is not None:
            parser.error("Choose either aggregate verification or both original ZIPs")
        try:
            _check_public_file(args.verify_aggregate_json)
        except (OSError, ValueError, SourceStructureError, RecursionError):
            parser.error("Public aggregate JSON failed safe validation")
        print('{"public_aggregate_consistent": true, "origin_attested": false, "model_admitted": false}')
        return 0
    if args.industrial_zip is None or args.residential_zip is None:
        parser.error("Both original ZIPs are required for an original audit")
    try:
        industrial = audit_sector(_read_original(args.industrial_zip, "industrial"), "industrial")
        residential = audit_sector(_read_original(args.residential_zip, "residential"), "residential")
        report = _aggregate_report(industrial, residential)
        validate_aggregate_report(report)
    except (OSError, ValueError, SourceStructureError, ET.ParseError) as exc:
        parser.error(str(exc))
    print(_canonical_json(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
