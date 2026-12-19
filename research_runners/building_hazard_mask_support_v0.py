# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Research-only screen for building footprints on a partially mapped hazard.

Input is local JSON, not RFC 7946 GeoJSON: coordinates must already share the
declared projected metre CRS. A surveyed support mask is mandatory. An empty
positive mask denotes no *mapped* positive area in that support, not no hazard.
This screen does not determine damage, causation, vulnerability or insurance.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from pyproj import CRS
from pyproj.exceptions import CRSError
from shapely.errors import GEOSException
from shapely.geometry import shape

STATUS = ("MAPPED_POSITIVE", "COVERED_NO_MAPPED_POSITIVE", "UNKNOWN_SUPPORT")


def _polygon(value, label):
    if not isinstance(value, dict) or value.get("type") not in {"Polygon", "MultiPolygon"}:
        raise ValueError(f"{label}: Polygon or MultiPolygon required")
    try:
        geom = shape(value)
    except (TypeError, ValueError, KeyError, IndexError, GEOSException) as error:
        raise ValueError(f"{label}: invalid coordinates") from error
    if (geom.is_empty or geom.has_z or getattr(geom, "has_m", False)
            or not all(math.isfinite(v) for v in geom.bounds)
            or not geom.is_valid or not math.isfinite(geom.area) or geom.area <= 0):
        raise ValueError(f"{label}: valid nonempty 2-D polygon required")
    return geom


def classify(packet):
    """Return aggregate counts, never coordinates or a damage classification."""
    if not isinstance(packet, dict) or set(packet) != {
        "event_id", "crs", "support", "positive", "buildings"
    }:
        raise ValueError("expected event_id, crs, support, positive, buildings")
    event = packet["event_id"]
    if not isinstance(event, str) or not event or event != event.strip() or len(event) > 120:
        raise ValueError("explicit event identity required")
    crs_name = packet["crs"]
    if not isinstance(crs_name, str) or not crs_name.startswith("EPSG:") or not crs_name[5:].isascii() or not crs_name[5:].isdigit():
        raise ValueError("explicit projected EPSG CRS required")
    try:
        crs = CRS.from_user_input(crs_name)
    except CRSError as error:
        raise ValueError("invalid EPSG CRS") from error
    if (not crs.is_projected or len(crs.axis_info) != 2
            or any(axis.unit_conversion_factor != 1 for axis in crs.axis_info)):
        raise ValueError("projected metre CRS required")
    support = _polygon(packet["support"], "support")
    # An explicit empty list means there are no mapped positive polygons.
    raw_positive = packet["positive"]
    positive = None if raw_positive == [] else _polygon(raw_positive, "positive")
    if positive is not None and not support.covers(positive):
        raise ValueError("positive mask extends outside its surveyed support")
    raw = packet["buildings"]
    if not isinstance(raw, list) or not raw or len(raw) > 20_000:
        raise ValueError("expected 1–20000 building footprints")
    counts = Counter(dict.fromkeys(STATUS, 0))
    edge_count = 0
    incomplete_positive_count = 0
    for geom in raw:
        building = _polygon(geom, "building")
        covered = support.covers(building)
        overlap = positive is not None and positive.intersection(building).area > 0
        edge_count += bool(positive is not None and not overlap and positive.intersects(building))
        if overlap:
            result = "MAPPED_POSITIVE"
            incomplete_positive_count += not covered
        elif covered:
            result = "COVERED_NO_MAPPED_POSITIVE"
        else:
            result = "UNKNOWN_SUPPORT"
        counts[result] += 1
    return {
        "event_id": event,
        "counts": dict(counts),
        "positive_boundary_contacts_without_area": edge_count,
        "mapped_positive_with_partial_support": incomplete_positive_count,
        "research_only": True,
        "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aligned_input", type=Path)
    args = parser.parse_args()
    with args.aligned_input.open("rb") as stream:
        payload = stream.read(16_000_001)
    if len(payload) > 16_000_000:
        raise ValueError("input exceeds 16 MB")
    print(json.dumps(classify(json.loads(payload)), sort_keys=True))


if __name__ == "__main__":
    main()
