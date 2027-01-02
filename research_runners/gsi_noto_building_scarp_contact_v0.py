# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Positive-only Noto building contact with mapped lowland ground-deformation lines.

No survey support, damage causation, replacement cost, loss, or insurance cash
can be inferred. In particular no line contact means unknown, not undamaged.
Pass the two pinned public publisher files; the runner only emits aggregates.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3

try:
    from .gsi_noto_scarp_overlay_v0 import SCARP, verified
except ImportError:
    from gsi_noto_scarp_overlay_v0 import SCARP, verified

BUILDING_BYTES = 47_853_568
BUILDING_MD5 = "280e9c53cb45086786c20ed0b2c21ffb"
BUILDING_COUNT = 140_208
EVENT_ID = "us6000m0xl"


def checked_buildings(path):
    path = Path(path).resolve(strict=True)
    with path.open("rb") as source:
        data = source.read(BUILDING_BYTES + 1)
    if (len(data) != BUILDING_BYTES or
            hashlib.md5(data, usedforsecurity=False).hexdigest() != BUILDING_MD5):
        raise ValueError("building product length or publisher MD5 mismatch")
    return path, hashlib.sha256(data).hexdigest()


def _has_line_length(geometry):
    from osgeo import ogr
    kind = ogr.GT_Flatten(geometry.GetGeometryType())
    if kind in (ogr.wkbLineString, ogr.wkbMultiLineString):
        return geometry.Length() > 0
    if kind == ogr.wkbGeometryCollection:
        return any(_has_line_length(geometry.GetGeometryRef(i))
                   for i in range(geometry.GetGeometryCount()))
    return False


def contact_state(footprint, candidates):
    """Measure linear intersection, never convert a line into an affected area."""
    touching = False
    for line in candidates:
        if not footprint.Intersects(line):
            continue
        piece = footprint.Intersection(line)
        if piece is None:
            raise ValueError("failed footprint / line intersection")
        if _has_line_length(piece):
            return "positive_length_contact"
        touching = True
    return "point_only_contact" if touching else "no_line_contact_unknown"


def layer(path, name, epsg, expected_count):
    from osgeo import ogr
    with sqlite3.connect(f"{path.as_uri()}?immutable=1", uri=True) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("invalid GeoPackage")
        features = db.execute(
            "SELECT table_name FROM gpkg_contents WHERE data_type='features'"
        ).fetchall()
    if len(features) != 1 or (name is not None and features[0][0] != name):
        raise ValueError("unexpected spatial layer inventory")
    dataset = ogr.Open(str(path), 0)
    if dataset is None:
        raise ValueError("unable to read GeoPackage")
    lyr = dataset.GetLayerByName(features[0][0])
    if lyr is None or lyr.GetFeatureCount() != expected_count:
        raise ValueError("unexpected layer name or size")
    srs = lyr.GetSpatialRef()
    if srs is None or srs.GetAuthorityCode(None) != epsg:
        raise ValueError("unverified native CRS")
    return dataset, lyr


def summarize(buildings, lines):
    from osgeo import ogr, osr
    src, dst = buildings.GetSpatialRef().Clone(), lines.GetSpatialRef().Clone()
    for srs in (src, dst):
        srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    transform = osr.CoordinateTransformation(src, dst)
    field = "damage_val"
    if buildings.GetLayerDefn().GetFieldIndex(field) < 0:
        raise ValueError("validated damage field missing")
    counts, seen = Counter(), set()
    for b in buildings:
        ident, damage = b.GetFID(), b[field]
        if ident in seen:
            raise ValueError("duplicate building FID")
        seen.add(ident)
        # Source class 99 denotes a missing/inconsistent footprint. Do not
        # count a possibly superseded footprint as a second physical asset.
        if damage in (None, 99):
            counts["source_unknown_or_inconsistent"] += 1
            continue
        if type(damage) is not int or damage < 0 or damage > 98:
            raise ValueError("unexpected validated damage value")
        geom = b.GetGeometryRef()
        if (geom is None or geom.IsEmpty() or
                ogr.GT_Flatten(geom.GetGeometryType()) not in (ogr.wkbPolygon, ogr.wkbMultiPolygon)
                or not geom.IsValid()):
            raise ValueError("invalid footprint")
        footprint = geom.Clone()
        if footprint.Transform(transform) != 0 or not footprint.IsValid() or footprint.GetArea() <= 0:
            raise ValueError("failed projected footprint")
        lines.SetSpatialFilter(footprint)
        candidates = (f.GetGeometryRef().Clone() for f in lines)
        counts[contact_state(footprint, candidates)] += 1
    lines.SetSpatialFilter(None)
    if len(seen) != sum(counts.values()):
        raise ValueError("building counts do not reconcile")
    return {key: counts[key] for key in (
        "positive_length_contact", "point_only_contact", "no_line_contact_unknown",
        "source_unknown_or_inconsistent")}


def replay(buildings_path, lines_path):
    from osgeo import gdal, ogr
    gdal.UseExceptions()
    ogr.UseExceptions()
    buildings_path, building_sha = checked_buildings(buildings_path)
    lines_path = verified(lines_path, SCARP)
    buildings_ds, buildings = layer(buildings_path, None, "4326", BUILDING_COUNT)
    lines_ds, lines = layer(lines_path, "scarpline", "6675", 1651)
    lines.SetAttributeFilter("code = 3")
    if lines.GetFeatureCount() != 1101:
        raise ValueError("unexpected lowland scarp count")
    counts = summarize(buildings, lines)
    if sum(counts.values()) != BUILDING_COUNT:
        raise ValueError("source building count changed during replay")
    return {
        "event_id": EVENT_ID,
        "building_product": "Vescovo et al. v2.5, Zenodo 15192949",
        "building_publisher_md5": BUILDING_MD5,
        "building_content_sha256": building_sha,
        "scarp_product": "GSI Yoshida 2025 v1.0, DOI 10.57499/RESEARCH_2025_082",
        "scarp_content_sha256": SCARP[1],
        "scope": "positive_only_mapped_line_contact_no_assessment_support",
        "counts": counts,
        "causation_established": False,
        "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buildings", type=Path)
    parser.add_argument("scarps", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.buildings, args.scarps), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
