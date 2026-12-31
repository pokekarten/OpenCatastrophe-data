# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline 2025/2026 TIGER boundary-vintage QC, synthetic rounded points only."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess

PINS = {
    2025: "9c6e9d9076abce2670d1de255de3710c35ecca00a7005d88e012dec52d95f763",
    2026: "b527c9ba7aeb8f17ef118f026eae5e5a938aa1d00b873bc32342d0dce59321c0",
}
STATES = {"09": 9, "34": 21, "36": 62}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def match_rounded_point(longitude, latitude, shapes):
    """Pure conditional nearest-0.01 degree envelope, cannot authenticate point origin."""
    from shapely.geometry import box

    require(isinstance(longitude, Decimal) and isinstance(latitude, Decimal),
            "explicit decimal coordinates required")
    require(longitude.is_finite() and latitude.is_finite()
            and longitude.as_tuple().exponent == latitude.as_tuple().exponent == -2,
            "exact 0.01 degree precision required")
    require(-180 < longitude < 180 and -90 < latitude < 90, "coordinate range")
    d = Decimal("0.0051")
    require(-180 <= longitude-d and longitude+d <= 180 and
            -90 <= latitude-d and latitude+d <= 90, "uncertainty envelope range")
    envelope = box(float(longitude-d), float(latitude-d),
                   float(longitude+d), float(latitude+d))
    hits = sorted(code for code, poly in shapes.items() if poly.intersects(envelope))
    stable = hits[0] if len(hits) == 1 and shapes[hits[0]].covers(envelope) else None
    return {"candidates": hits, "conditional_county": stable}


def load_original(path, year):
    from shapely.geometry import shape

    path = Path(path)
    require(not path.is_symlink() and path.is_file() and path.stat().st_size < 125_000_000,
            "bounded local original ZIP")
    require(sha256(path.read_bytes()).hexdigest() == PINS[year], "exact original pin")
    # Use an explicit fixed, read-only local path and state filter. No shell.
    proc = subprocess.run(
        ["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", f"/vsizip/{path.resolve()}",
         f"tl_{year}_us_county", "-where", "STATEFP IN ('09','34','36')",
         "-t_srs", "EPSG:4326"], capture_output=True, check=True, timeout=120)
    d = json.loads(proc.stdout)
    shapes = {}
    identifiers = {}
    for f in d["features"]:
        p = f["properties"]
        geoid, ansi = p["GEOID"], p["COUNTYNS"]
        poly = shape(f["geometry"])
        require(geoid not in shapes and geoid[:2] == p["STATEFP"]
                and p["GEOIDFQ"] == "0500000US"+geoid
                and poly.is_valid and not poly.is_empty, "county identity/topology")
        shapes[geoid] = poly
        identifiers[geoid] = (ansi, p["NAMELSAD"])
    require(Counter(g[:2] for g in shapes) == STATES, "complete selected county roster")
    return shapes, identifiers


def audit(path2025, path2026):
    shapes, ids = {}, {}
    for year, path in ((2025, path2025), (2026, path2026)):
        shapes[year], ids[year] = load_original(path, year)
    require(ids[2025] == ids[2026], "geographic identifier change requires review")
    outcome = Counter()
    for code, poly in sorted(shapes[2025].items()):
        # Geometry-derived representative points are not measured asset locations.
        p = poly.representative_point()
        lon, lat = (Decimal(str(v)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
                    for v in (p.x, p.y))
        m = {year: match_rounded_point(lon, lat, regions)
             for year, regions in shapes.items()}
        a, b = m[2025]["conditional_county"], m[2026]["conditional_county"]
        if a == b == code:
            outcome["both_vintages_expected_county"] += 1
        elif a == b is None:
            outcome["both_vintages_held"] += 1
        else:
            outcome["vintage_or_identity_uncertainty"] += 1
    return {"profile": "OC_US_COUNTY_ROUNDED_POINT_VINTAGE_V0",
            "original_sha256": PINS, "selected_county_count": len(ids[2025]),
            "synthetic_point_outcomes": dict(outcome),
            "original_source_geometry_persisted": False,
            "synthetic_input_only": True,
            "actual_asset_geolocation_demonstrated": False,
            "actual_loss_calculated": False,
            "rights_and_scientific_admission_granted": False,
            "scope": "Conditional rounded geometry-derived synthetic points only; not insured assets. Legal county waters are not land/building proofs; no nearest assignment or loss."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_2025", type=Path)
    parser.add_argument("source_2026", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.source_2025, args.source_2026), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
