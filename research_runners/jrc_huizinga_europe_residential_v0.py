# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline evaluator for one pinned JRC 2017 flood-damage reference curve."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

SOURCE_ID = "ec.jrc.huizinga.flood-depth-damage.2017"
XLSX_SIZE = 517_723
XLSX_SHA = "5b944b59167e6cf5215885cccd99fae762c40a2e6c9f8d5b5d2afdad2cf5ddad"
BOOK = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DOC_LIMIT = 64_000
BATCH_BYTE_LIMIT = 1_000_000
BATCH_RECORD_LIMIT = 10_000
BATCH_SCHEMA = "jrc-residential-depth-batch-v1"
DEPTH_REFERENCE = "water_depth_above_local_ground"
REVIEWED_DEPTH_GRID_M = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0)


def load_xml(package, name):
    hits = [entry for entry in package.infolist() if entry.filename == name]
    if len(hits) != 1 or hits[0].file_size > DOC_LIMIT:
        raise ValueError(f"unreviewed OOXML member: {name}")
    with package.open(hits[0]) as stream:
        raw = stream.read(DOC_LIMIT + 1)
    text = raw.decode("utf-8").upper()
    if len(raw) > DOC_LIMIT or "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise ValueError(f"unreviewed XML: {name}")
    return ET.fromstring(raw)


def checked_knots(depth_damage):
    knots = tuple(depth_damage)
    if len(knots) != len(REVIEWED_DEPTH_GRID_M):
        raise ValueError("unexpected reference grid coverage")
    previous_ratio = 0.0
    for (depth, ratio), expected_depth in zip(knots, REVIEWED_DEPTH_GRID_M):
        if type(depth) not in (int, float) or depth != expected_depth:
            raise ValueError("depth knots must match the reviewed metre grid")
        if type(ratio) not in (int, float) or not previous_ratio <= ratio <= 1.0:
            raise ValueError("reference fractions must be numeric and nondecreasing in [0,1]")
        previous_ratio = ratio
    if knots[0][1] != 0.0 or knots[-1][1] != 1.0:
        raise ValueError("unexpected reference fraction endpoint")
    return knots


def parse_curve(package):
    wb = load_xml(package, "xl/workbook.xml")
    rels = load_xml(package, "xl/_rels/workbook.xml.rels")
    matches = [it for it in wb.findall(BOOK + "sheets/" + BOOK + "sheet")
               if it.get("name") == "Damage functions"]
    if len(matches) != 1:
        raise ValueError("expected exactly one Damage functions worksheet")
    ident = matches[0].get(REL + "id")
    target = [item for item in rels.findall(PKG + "Relationship") if item.get("Id") == ident]
    if (len(target) != 1 or target[0].get("Type") != REL[1:-1] + "/worksheet"
            or target[0].get("Target") != "worksheets/sheet3.xml"
            or target[0].get("TargetMode") not in (None, "Internal")):
        raise ValueError("unexpected worksheet relationship")
    shared = load_xml(package, "xl/sharedStrings.xml")
    strings = ["".join(el.text or "" for el in it.iter(BOOK + "t"))
               for it in shared.findall(BOOK + "si")]
    sheet = load_xml(package, "xl/worksheets/sheet3.xml")
    rows = sheet.findall(BOOK + "sheetData/" + BOOK + "row")
    cells = {}
    for row in rows:
        for cell in row.findall(BOOK + "c"):
            coordinate = cell.get("r")
            if not coordinate or coordinate in cells or coordinate.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ") != row.get("r"):
                raise ValueError("duplicate or misaddressed workbook cell")
            cells[coordinate] = cell

    def value(coordinate, wanted):
        cell = cells.get(coordinate)
        if cell is None or cell.get("t", "n") != wanted or cell.find(BOOK + "f") is not None:
            raise ValueError(f"missing reviewed cell or not a literal: {coordinate}")
        nodes = cell.findall(BOOK + "v")
        if len(nodes) != 1 or nodes[0].text is None:
            raise ValueError(f"ambiguous or missing workbook cell value: {coordinate}")
        raw = nodes[0].text
        if wanted == "n":
            return float(raw)
        index = int(raw)
        if not 0 <= index < len(strings):
            raise ValueError("shared string index out of bounds")
        return strings[index]

    headers = {"A2": "Damage\nclass", "B2": "Flood depth,\n[m]", "C2": "Damage function",
               "C3": "EUROPE", "A4": "Residential buildings", "A13": "Commercial buildings"}
    if any(value(cell, "s") != expected for cell, expected in headers.items()):
        raise ValueError("worksheet class, unit or region drift")
    for row in range(5, 13):
        label = cells.get(f"A{row}")
        if label is not None and (list(label) or label.get("t") is not None):
            raise ValueError("unexpected class boundary within the residential block")
    return checked_knots((value(f"B{row}", "n"), value(f"C{row}", "n")) for row in range(4, 13))


def read_original(raw):
    if len(raw) != XLSX_SIZE or hashlib.sha256(raw).hexdigest() != XLSX_SHA:
        raise ValueError("original workbook byte identity does not match the reviewed release")
    with zipfile.ZipFile(io.BytesIO(raw)) as package:
        return parse_curve(package)


def interpolate(knots, depth_m):
    if (type(depth_m) not in (int, float)
            or not knots[0][0] <= depth_m <= knots[-1][0]):
        raise ValueError("explicit metre-valued depth must be within the reviewed curve domain")
    for (low, left), (high, right) in zip(knots, knots[1:]):
        if depth_m == low:
            return left
        if low < depth_m < high:
            return left + (right - left) * ((depth_m - low) / (high - low))
    return knots[-1][1]


def evaluate_model_depths(knots, records):
    """Research-only residential depth-to-fraction adapter; no loss or admission.

    Callers must establish compatible depth datum and residential applicability.
    The Europe reference is not Germany-specific or a building-only loss ratio.
    """
    knots = checked_knots(knots)
    if not isinstance(records, (list, tuple)) or not records:
        raise ValueError("expected a nonempty batch of explicit depth records")
    output, seen = [], set()
    for record in records:
        if not isinstance(record, dict) or set(record) != {"asset_id", "depth", "unit"}:
            raise ValueError("expected asset_id, depth and explicit unit")
        asset_id, depth = record["asset_id"], record["depth"]
        if (not isinstance(asset_id, str) or not asset_id or asset_id != asset_id.strip()
                or asset_id in seen):
            raise ValueError("missing, whitespace-padded or duplicate asset identity")
        if record["unit"] != "m" or type(depth) not in (int, float):
            raise ValueError("expected a numeric depth in metres; missing is not zero")
        seen.add(asset_id)
        output.append({"asset_id": asset_id, "depth_m": depth,
                       "fraction_of_reference_max_damage": interpolate(knots, depth)})
    return {"asset_class": "residential_buildings", "model_input_admitted": False,
            "maximum_damage_value_loaded": False, "records": output}


def evaluate_json_depth_batch(knots, raw):
    """Boundary for a local, explicitly research-only depth-to-fraction handoff."""
    if len(raw) > BATCH_BYTE_LIMIT:
        raise ValueError("depth batch exceeds the byte limit")

    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate key in depth batch")
            result[key] = value
        return result

    def reject_constant(_):
        raise ValueError("nonfinite JSON token in depth batch")

    try:
        batch = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                           parse_constant=reject_constant)
    except UnicodeDecodeError as exc:
        raise ValueError("depth batch must be UTF-8 JSON") from exc
    except RecursionError as exc:
        raise ValueError("depth batch exceeds JSON nesting limit") from exc
    if not isinstance(batch, dict) or set(batch) != {
            "schema", "asset_class", "depth_reference", "records"}:
        raise ValueError("expected exact depth-batch envelope")
    if batch["schema"] != BATCH_SCHEMA or batch["asset_class"] != "residential_buildings":
        raise ValueError("expected the reviewed schema and residential building class")
    if batch["depth_reference"] != DEPTH_REFERENCE:
        raise ValueError("explicit water depth above local ground required; not water-surface elevation")
    records = batch["records"]
    if not isinstance(records, list) or not 1 <= len(records) <= BATCH_RECORD_LIMIT:
        raise ValueError("depth batch must contain 1 to 10000 records")
    result = evaluate_model_depths(knots, records)
    return dict(result, depth_reference=DEPTH_REFERENCE, research_only=True,
                input_sha256=hashlib.sha256(raw).hexdigest())


def replay_reference_batch(knots):
    """Fixed synthetic asset identities; expected values from the pinned original receipt."""
    records = [
        {"asset_id": "synthetic-dry", "depth": 0.0, "unit": "m"},
        {"asset_id": "synthetic-interior", "depth": 0.75, "unit": "m"},
        {"asset_id": "synthetic-upper", "depth": 6.0, "unit": "m"},
    ]
    result = evaluate_model_depths(knots, records)
    actual = [record["fraction_of_reference_max_damage"] for record in result["records"]]
    expected = (0.0, 0.325, 1.0)
    if len(actual) != len(expected) or not all(
            math.isclose(a, e, rel_tol=0.0, abs_tol=1e-12) for a, e in zip(actual, expected)):
        raise ValueError("batch replay differs from the reviewed original reference values")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workbook", type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--depth-m", type=float, help="optional explicit depth for a research sensitivity test")
    mode.add_argument("--batch-replay", action="store_true",
                      help="evaluate three fixed synthetic asset depths against the pinned reference")
    mode.add_argument("--depth-batch", type=Path,
                      help="evaluate a local research-only residential depth JSON batch")
    args = cli.parse_args()
    try:
        with args.workbook.open("rb") as stream:
            knots = read_original(stream.read(XLSX_SIZE + 1))
        value = None if args.depth_m is None else interpolate(knots, args.depth_m)
        batch = replay_reference_batch(knots) if args.batch_replay else None
        if args.depth_batch is not None:
            with args.depth_batch.open("rb") as stream:
                batch = evaluate_json_depth_batch(knots, stream.read(BATCH_BYTE_LIMIT + 1))
    except (OSError, ValueError, ET.ParseError, zipfile.BadZipFile) as exc:
        cli.error(str(exc))
    result = {
        "source_id": SOURCE_ID, "workbook_sha256": XLSX_SHA, "reference_region": "Europe",
        "asset_class": "residential_buildings", "curve_points": len(knots),
        "domain_m": [knots[0][0], knots[-1][0]], "input_depth_m": args.depth_m,
        "fraction_of_reference_max_damage": value,
        "evaluation": "piecewise_linear_no_extrapolation",
        "maximum_damage_value_loaded": False, "model_input_admitted": False,
    }
    if batch is not None:
        result["batch_replay" if args.batch_replay else "depth_batch"] = batch
    print(json.dumps(result, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
