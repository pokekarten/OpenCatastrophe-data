#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Aggregate-only preflight of the pinned City of Vienna LOD1.4 example GeoPackage."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import sqlite3
import struct
import zipfile

SOURCE = "https://www.wien.gv.at/downloads/ma41/bkm-gp.zip"
ZIP_SIZE = 198162
ZIP_SHA256 = "0d2bf8b810e528dd9d8e152be83fab4ebdb5b5300a6ea001ed769bddd0bb71eb"
GPKG_SIZE = 696320
GPKG_SHA256 = "41118d9ec9be080360d46379d7dd3ce8177d869ad08faab036d3cd448a84a551"
MEMBER = "103082_bkm_gp.gpkg"
TABLE = "103082_bkm_20241210"
EPSG = 31256


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def inspect_polygon(blob: bytes) -> float:
    """Check the observed GeoPackage XY-envelope, little-endian 2D Polygon profile."""
    if type(blob) is not bytes or not 49 <= len(blob) <= 4096:
        raise ValueError("unsupported geometry size")
    # GP magic, version 0, LE+XY envelope, no empty/extended flags.
    if blob[:4] != b"GP\x00\x03" or struct.unpack_from("<i", blob, 4)[0] != EPSG:
        raise ValueError("unsupported GeoPackage geometry header")
    if blob[40:45] != b"\x01\x03\x00\x00\x00":
        raise ValueError("expected little-endian WKB Polygon")
    rings = struct.unpack_from("<I", blob, 45)[0]
    if not 1 <= rings <= 24:
        raise ValueError("invalid ring count")
    result = 0.0
    pos = 49
    for ring in range(rings):
        if pos + 4 > len(blob):
            raise ValueError("truncated geometry")
        n = struct.unpack_from("<I", blob, pos)[0]
        pos += 4
        if n < 4 or pos + n * 16 > len(blob):
            raise ValueError("invalid vertex count")
        points = list(struct.iter_unpack("<dd", blob[pos:pos+n*16]))
        pos += n * 16
        if points[0] != points[-1] or any(not math.isfinite(v) for p in points for v in p):
            raise ValueError("ring is not finite and closed")
        origin_x, origin_y = points[0]
        area = abs(math.fsum(
            (x - origin_x) * (ny - origin_y) - (nx - origin_x) * (y - origin_y)
            for (x, y), (nx, ny) in zip(points, points[1:])
        )) / 2
        if not math.isfinite(area) or area <= 0:
            raise ValueError("degenerate ring area")
        result += area if ring == 0 else -area
    if pos != len(blob) or result <= 0:
        raise ValueError("invalid polygon length or net area")
    return result


def inspect(raw: bytes) -> dict:
    if len(raw) != ZIP_SIZE or digest(raw) != ZIP_SHA256:
        raise ValueError("provider sample bytes do not match pin")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if len(members) != 1 or members[0].filename != MEMBER or members[0].file_size != GPKG_SIZE:
            raise ValueError("unexpected archive inventory")
        gpkg = archive.read(members[0])
    if len(gpkg) != GPKG_SIZE or digest(gpkg) != GPKG_SHA256:
        raise ValueError("GeoPackage bytes do not match pin")
    with sqlite3.connect(":memory:") as con:
        con.deserialize(gpkg)
        con.execute("PRAGMA trusted_schema=OFF")
        con.execute("PRAGMA query_only=ON")
        if con.execute("SELECT table_name,data_type,srs_id FROM gpkg_contents").fetchall() != [
            (TABLE, "features", EPSG)
        ] or con.execute("SELECT table_name,column_name,geometry_type_name,srs_id,z,m "
                         "FROM gpkg_geometry_columns").fetchall() != [(TABLE, "geom", "GEOMETRY", EPSG, 2, 2)]:
            raise ValueError("GeoPackage layer or CRS drift")
        details = con.execute(
            f'SELECT KLASSE,LAYER,geom,BW_GEB_ID,FMZK_ID,O_KOTE,U_KOTE FROM "{TABLE}" LIMIT 1250'
        ).fetchall()
    if len(details) != 1249:
        raise ValueError("provider sample feature count drift")
    count = Counter()
    building_keys = set()
    strict_building_keys = set()
    surface_keys = set()
    upper, lower = 0, 0
    total_area = []
    for cls, layer, geom, building_key, surface_key, top, base in details:
        count[str(cls)] += 1
        if building_key is not None:
            building_keys.add(building_key)
            if (cls, layer) == (11, "Gebäude"):
                strict_building_keys.add(building_key)
        if surface_key is not None:
            surface_keys.add(surface_key)
        upper += top is not None
        lower += base is not None
        total_area.append(inspect_polygon(geom))
    return {
        "evidence_class": "PINNED_OFFICIAL_EXAMPLE_GEOPACKAGE",
        "source": SOURCE, "zip_bytes": len(raw), "zip_sha256": ZIP_SHA256,
        "gpkg_sha256": GPKG_SHA256, "epsg": EPSG, "feature_parts": len(details),
        "positive_closed_xy_polygons": len(total_area), "part_counts_by_source_class": dict(count),
        "distinct_non_null_building_keys": len(building_keys),
        "strict_building_class_parts": count["11"],
        "strict_building_class_distinct_keys": len(strict_building_keys),
        "distinct_non_null_surface_keys": len(surface_keys),
        "upper_elevation_present": upper, "lower_elevation_present": lower,
        "topology_verified": False, "citywide_coverage_verified": False,
        "model_input_admitted": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local copy of pinned official ZIP; no network access")
    args = parser.parse_args()
    with args.archive.open("rb") as stream:
        raw = stream.read(ZIP_SIZE + 1)
    print(json.dumps(inspect(raw), sort_keys=True))


if __name__ == "__main__":
    main()
