# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline native-coordinate comparison of the two pinned Vienna sheet 103-082 examples."""
import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
import math
from pathlib import Path
import tempfile
import zipfile

GPKG = (198_162, "0d2bf8b810e528dd9d8e152be83fab4ebdb5b5300a6ea001ed769bddd0bb71eb",
        {"103082_bkm_gp.gpkg": 696_320}, "103082_bkm_gp.gpkg")
SHP = (202_119, "16be78a87a892073d906dc055972fb96c4dd87f735126bac53194749cb97855a",
       {"103082_bkm.dbf": 195_294, "103082_bkm.prj": 426, "103082_bkm.shp": 406_904,
        "103082_bkm.shx": 10_092}, "103082_bkm.shp")


def exact_archive(path, pin, target):
    size, h, files, main = pin
    with path.open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != h:
        raise ValueError("unreviewed Vienna sample archive")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if len(members) != len(files) or {i.filename: i.file_size for i in members} != files:
            raise ValueError("unexpected archive entries")
        for entry in members:
            with archive.open(entry) as item:
                payload = item.read(files[entry.filename] + 1)
            if len(payload) != files[entry.filename]:
                raise ValueError("unexpected archive entry length")
            (target / entry.filename).write_bytes(payload)
    return target / main


def geometry_evidence(geom, gdal):
    """Native polygon validity and WKB identity; never emit geometry or IDs."""
    if geom.GetGeometryName() not in ("POLYGON", "MULTIPOLYGON") or (
            geom.GetCoordinateDimension() != 2 or geom.IsMeasured()):
        raise ValueError("reviewed class-11 XY polygon geometry required")
    # GEOS invalidity diagnostics can contain source coordinates.
    gdal.PushErrorHandler("CPLQuietErrorHandler")
    try:
        valid = bool(geom.IsValid())
    finally:
        gdal.PopErrorHandler()
    return valid, hashlib.sha256(bytes(geom.ExportToWkb())).hexdigest()


def profile(path):
    from osgeo import gdal, ogr
    if ogr.GetGEOSVersionMajor() <= 0:
        raise ValueError("GEOS topology validation unavailable")
    ds = ogr.Open(str(path), 0)
    if ds is None or ds.GetLayerCount() != 1:
        raise ValueError("one reviewed vector layer required")
    layer = ds.GetLayer()
    if layer.GetFeatureCount() != 1249:
        raise ValueError("feature count drift")
    srs = layer.GetSpatialRef()
    if srs is None or not srs.IsProjected() or srs.GetLinearUnits() != 1:
        raise ValueError("projected source with metre coordinates required")
    classes = Counter()
    groups = defaultdict(list)
    for feature in layer:
        kind = feature.GetField("KLASSE")
        classes[kind] += 1
        if kind != 11:
            continue
        key = (feature.GetField("FMZK_ID"), feature.GetField("BW_GEB_ID"))
        geom = feature.GetGeometryRef()
        if any(not isinstance(x, int) or x <= 0 for x in key) or geom is None or geom.IsEmpty():
            raise ValueError("unusable composite key or missing geometry in class 11")
        area, bounds = geom.GetArea(), geom.GetEnvelope()
        if area <= 0 or not all(math.isfinite(x) for x in (area, *bounds)):
            raise ValueError("unusable native-area or envelope diagnostic")
        groups[key].append((feature.GetField("KLASSE_SUB"), area, bounds, *geometry_evidence(geom, gdal)))
    return groups, classes, srs.Clone()


def comparison(left, right):
    if left.keys() != right.keys():
        raise ValueError("class-11 composite key sets differ")
    singleton_keys = [key for key, items in left.items() if len(items) == 1 and len(right[key]) == 1]
    if not singleton_keys:
        raise ValueError("no one-to-one matching class-11 keys")
    subclass_mismatches = 0
    area_errors, bounds_errors = [], []
    invalid_pairs = identical_wkb_pairs = different_wkb_pairs = 0
    for key in singleton_keys:
        sub_l, area_l, bounds_l, valid_l, hash_l = left[key][0]
        sub_r, area_r, bounds_r, valid_r, hash_r = right[key][0]
        if not (valid_l and valid_r):
            invalid_pairs += 1
        elif hash_l == hash_r:
            identical_wkb_pairs += 1
        else:
            different_wkb_pairs += 1
        subclass_mismatches += sub_l is None or sub_r is None or sub_l != sub_r
        area_errors.append(abs(area_l - area_r))
        bounds_errors.extend(abs(l-r) for l, r in zip(bounds_l, bounds_r, strict=True))
    return {
        "one_to_one_pairs": len(singleton_keys),
        "excluded_ambiguous_keys": len(left) - len(singleton_keys),
        "invalid_topology_pairs": invalid_pairs,
        "valid_native_wkb_identical_pairs": identical_wkb_pairs,
        "valid_native_wkb_different_pairs": different_wkb_pairs,
        "physical_footprint_equivalence_verified": False,
        "subclass_absent_or_unequal_pairs": subclass_mismatches,
        "max_native_area_difference_square_units": max(area_errors),
        "sum_native_area_difference_square_units": math.fsum(area_errors),
        "max_native_envelope_difference_units": max(bounds_errors),
    }


def run(gpkg_zip, shp_zip):
    with tempfile.TemporaryDirectory(prefix="vienna-companions-") as directory:
        root = Path(directory)
        left, lc, ls = profile(exact_archive(gpkg_zip, GPKG, root))
        right, rc, rs = profile(exact_archive(shp_zip, SHP, root))
    if lc != rc or lc[11] != 957 or ls.GetAuthorityCode(None) != "31256":
        raise ValueError("reviewed class counts or GPKG source CRS drift")
    return {
        **comparison(left, right),
        "class11_parts_per_file": lc[11],
        "gpkg_epsg_authority_code": ls.GetAuthorityCode(None),
        "shp_epsg_authority_code": rs.GetAuthorityCode(None),
        "gdal_crs_equivalent": bool(ls.IsSame(rs)),
        "reprojected": False, "independent_ground_truth": False, "model_input_admitted": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpkg-zip", type=Path, required=True)
    parser.add_argument("--shp-zip", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.gpkg_zip, args.shp_zip), allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
