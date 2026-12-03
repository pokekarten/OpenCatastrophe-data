# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay gauge stage and NAVD88 water-surface elevation from pinned samples."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

PINS = {
    "00065": (18175, "dc864d1111092ca2881dfe7baa2f2c2e01ebd724ffa0f7d5530569e33a4ba9cb"),
    "63160": (18243, "04079cde16ec2ed5b4b1a60bbbcdce000ee4dae5f0cbda180c03aa7e47dd83ae"),
    "site": (2825, "e2bc186c208e32e4de5fdc5327e872959d54cdb53a452f1ffdc15e393aad5666"),
}
SERIES = {"00065": "ace6cac9d0464163b5acecbda4979855",
          "63160": "c54b39d43d9f465d993aa60ea80f258e"}
LOCATION = "USGS-03451500"
START = datetime(2024, 9, 27, 18, tzinfo=timezone.utc)
REGULAR = {START + timedelta(minutes=15 * i) for i in range(33)}
EXTRA = datetime(2024, 9, 27, 21, 38, tzinfo=timezone.utc)
ZERO_FT = Decimal("1949.93")


def parse(payload, code):
    if (type(payload) is not dict or payload.get("type") != "FeatureCollection"
            or type(payload.get("features")) is not list
            or type(payload.get("numberReturned")) is not int
            or payload["numberReturned"] != len(payload["features"])
            or type(payload.get("links")) is not list
            or any(link.get("rel") == "next" for link in payload["links"])):
        raise ValueError("unexpected or incomplete USGS page")
    points = {}
    expected = {"time_series_id": SERIES[code], "monitoring_location_id": LOCATION,
                "parameter_code": code, "statistic_id": "00011", "unit_of_measure": "ft",
                "approval_status": "Approved", "qualifier": None}
    for feature in payload["features"]:
        if feature.get("type") != "Feature" or type(feature.get("properties")) is not dict:
            raise ValueError("invalid USGS feature")
        fields = feature["properties"]
        if any(key not in fields or fields[key] != value for key, value in expected.items()):
            raise ValueError("inconsistent series/status/unit identity")
        raw, value = fields.get("time"), fields.get("value")
        if (type(raw) is not str or re.fullmatch(r"2024-09-(27|28)T[0-9:]{8}\+00:00", raw) is None
                or type(value) is not str or re.fullmatch(r"[0-9]+\.[0-9]{2}", value) is None):
            raise ValueError("invalid UTC stamp or exact decimal value")
        stamp = datetime.fromisoformat(raw)
        if stamp in points:
            raise ValueError("duplicate observation timestamp")
        points[stamp] = Decimal(value)
    if set(points) != REGULAR | {EXTRA}:
        raise ValueError("unexpected regular or off-grid coverage")
    return points


def site_reference(site):
    if (type(site) is not dict or site.get("type") != "Feature" or site.get("id") != LOCATION
            or type(site.get("geometry")) is not dict or type(site.get("properties")) is not dict):
        raise ValueError("unexpected monitoring location metadata")
    p, g = site["properties"], site["geometry"]
    coords = [Decimal("-82.5780555555556"), Decimal("35.6088888888889")]
    if (p.get("vertical_datum") != "NAVD88" or p.get("altitude") != ZERO_FT
            or p.get("altitude_accuracy") != Decimal(".09") or p.get("altitude_method_code") != "X"
            or p.get("original_horizontal_datum") != "NAD83" or g.get("type") != "Point"
            or g.get("coordinates") != coords):
        raise ValueError("monitoring location datum, survey or position mismatch")
    return {"station": LOCATION, "vertical_datum": "NAVD88", "gage_zero_navd88_ft": str(ZERO_FT),
            "gage_reference_altitude_accuracy_ft": str(p["altitude_accuracy"]),
            "site_lon_lat_epsg4326": list(map(str, coords))}


def compare(stage, elevation, site):
    metadata = site_reference(site)
    height, surface = parse(stage, "00065"), parse(elevation, "63160")
    rows = []
    for stamp, value in sorted(height.items()):
        if surface[stamp] - value != ZERO_FT:
            raise ValueError("water-surface elevation and gauge stage fail the NAVD88 offset check")
        rows.append({"utc": stamp.isoformat(), "gage_height_ft": str(value),
                     "water_surface_navd88_ft": str(surface[stamp]), "on_15_min_grid": stamp in REGULAR})
    peak = max(rows, key=lambda row: Decimal(row["gage_height_ft"]))
    regular_peak = max((row for row in rows if row["on_15_min_grid"]),
                       key=lambda row: Decimal(row["gage_height_ft"]))
    return {**metadata, "pairs": len(rows), "regular_15_min_pairs": len(REGULAR),
            "peak_in_window": peak, "regular_only_peak_in_window": regular_peak,
            "model_admission": False, "observations": rows}


def _original(path, code):
    size, expected = PINS[code]
    with path.open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{code}: original USGS response size/SHA-256 mismatch")
    return json.loads(raw, parse_float=Decimal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_gage_height_json", type=Path)
    parser.add_argument("original_navd88_json", type=Path)
    parser.add_argument("original_site_json", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(_original(args.original_gage_height_json, "00065"),
                             _original(args.original_navd88_json, "63160"),
                             _original(args.original_site_json, "site")), indent=2))


if __name__ == "__main__":
    main()
