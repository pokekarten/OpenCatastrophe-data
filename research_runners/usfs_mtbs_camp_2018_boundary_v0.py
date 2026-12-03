# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the pinned MTBS 2018 CAMP mapped-boundary area diagnostics."""
import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

SIZE = 1059250
SHA = "ffb91a38a624c0e7a0ae73c3875832d175ba263c58b1c8de4995385ab636743a"
EVENT = "CA3982012144020181108"
ACRE_M2 = 4046.8564224
CALFIRE_INCIDENT_ACRES = 153336


def one_event(obj):
    if (type(obj) is not dict or set(obj) != {"type", "features"}
            or obj["type"] != "FeatureCollection" or type(obj["features"]) is not list
            or len(obj["features"]) != 1):
        raise ValueError("one non-truncated WGS84 GeoJSON event required")
    f = obj["features"][0]
    if type(f) is not dict or f.get("type") != "Feature" or type(f.get("properties")) is not dict:
        raise ValueError("invalid feature envelope")
    p = f["properties"]
    identity = {"fire_id": EVENT, "fire_name": "CAMP", "year": 2018,
                "startmonth": 11, "startday": 8, "fire_type": "Wildfire",
                "asmnt_type": "Extended", "map_prog": "MTBS"}
    if any(type(p.get(k)) is not type(v) or p[k] != v for k, v in identity.items()):
        raise ValueError("wrong MTBS event or product")
    acres = p.get("acres")
    if type(acres) not in (int, float) or not isfinite(acres) or not 1 <= acres <= 1_000_000:
        raise ValueError("invalid MTBS acreage attribute")
    geo = f.get("geometry")
    if type(geo) is not dict or geo.get("type") != "MultiPolygon":
        raise ValueError("MTBS multipolygon required")
    return acres, geo


def summarize(obj):
    from pyproj import Geod, Transformer
    from shapely.geometry import shape
    from shapely.geometry.polygon import orient
    from shapely.ops import transform

    acres, geometry = one_event(obj)
    multi = shape(geometry)
    if multi.is_empty or not multi.is_valid or multi.has_z:
        raise ValueError("invalid MTBS horizontal boundary")
    west, south, east, north = multi.bounds
    if not (-123 <= west < east <= -120 and 38 <= south < north <= 41):
        raise ValueError("axis order or Camp Fire spatial bounds changed")
    albers = transform(Transformer.from_crs(4326, 3310, always_xy=True).transform, multi)
    geod = Geod(ellps="WGS84")
    areas = [geod.geometry_area_perimeter(orient(p, sign=1))[0] for p in multi.geoms]
    if not isfinite(albers.area) or any(not isfinite(a) or a <= 0 for a in areas):
        raise ValueError("invalid area")
    ellipsoid_area = sum(areas)
    if abs(albers.area - ellipsoid_area) > ellipsoid_area * 1e-5:
        raise ValueError("independent area algorithms disagree")
    return {
        "event": EVENT,
        "parts": len(multi.geoms),
        "holes": sum(len(p.interiors) for p in multi.geoms),
        "mtbs_acres_attribute": acres,
        "calfire_reported_incident_acres": CALFIRE_INCIDENT_ACRES,
        "mapped_geometry_albers_3310_acres": albers.area / ACRE_M2,
        "mapped_geometry_geodesic_acres": ellipsoid_area / ACRE_M2,
        "model_admission": False,
        "meaning": "one_mapped_boundary_not_burn_severity_or_insured_damage",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_geojson", type=Path)
    args = parser.parse_args()
    with args.original_geojson.open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE or sha256(raw).hexdigest() != SHA:
        raise ValueError("MTBS query response is not the pinned original")
    print(json.dumps(summarize(json.loads(raw)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
