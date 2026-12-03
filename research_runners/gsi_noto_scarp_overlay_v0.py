# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline positive-only overlay: GSI mapped Noto scarps vs USGS model raster."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sqlite3

SCARP = (872448, "69e3f45b43f1e4b8105da92b04babdf3795b07b25bbef60a1bd7f30adc1d04a9")
GRID = (179229, "0da2a92b36c209a1225c7f0ef815a24ffecfc3f6dc78bd4bb8646082335c1f4d")


def verified(path, spec):
    path = Path(path).resolve(strict=True)
    size, sha = spec
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"{path.name}: original length or SHA-256 mismatch")
    return path


def cell_value(values, col, row):
    """Continuous pixel coordinates; negative fractions are outside."""
    if not (math.isfinite(col) and math.isfinite(row)):
        raise ValueError("nonfinite projected pixel")
    h, w = values.shape
    x, y = math.floor(col), math.floor(row)
    if not (0 <= x < w and 0 <= y < h):
        return "outside", None
    v = float(values[y, x])
    if math.isnan(v):
        return "model_nodata", (y, x)
    if not 0 <= v <= 1:
        raise ValueError("model affected-area proportion outside [0,1]")
    return ("model_zero" if v == 0 else "model_positive"), (y, x)


def replay(scarp, grid):
    scarp, grid = verified(scarp, SCARP), verified(grid, GRID)
    from osgeo import gdal, ogr, osr
    gdal.UseExceptions()
    ogr.UseExceptions()
    with sqlite3.connect(f"{scarp.as_uri()}?immutable=1", uri=True) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("invalid GeoPackage SQLite structure")
    vectors = ogr.Open(str(scarp), 0)
    raster = gdal.Open(str(grid), gdal.GA_ReadOnly)
    layer = vectors.GetLayerByName("scarpline")
    src, dest = layer.GetSpatialRef().Clone(), raster.GetSpatialRef().Clone()
    if (src.GetAuthorityCode(None), dest.GetAuthorityCode(None)) != ("6675", "4326"):
        raise ValueError("unexpected CRS")
    for srs in (src, dest):
        srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    transform = osr.CoordinateTransformation(src, dest)
    inverse = gdal.InvGeoTransform(raster.GetGeoTransform())
    values = raster.ReadAsArray()
    if values.shape != (1293, 1662):
        raise ValueError("unexpected grid shape")
    hits, codes = Counter(), Counter()
    seen, visited, finite, shapes = set(), set(), set(), set()
    length = []
    for feature in layer:
        fid, code = feature.GetFID(), feature["code"]
        geom = feature.GetGeometryRef()
        if (fid in seen or code not in (1, 2, 3) or geom is None
                or geom.IsEmpty() or not geom.IsValid() or geom.Length() <= 0):
            raise ValueError("invalid or duplicate scarp feature")
        seen.add(fid)
        codes[code] += 1
        if code != 3:
            continue
        shape = bytes(geom.ExportToWkb())
        if shape in shapes:
            raise ValueError("duplicate code-3 geometry")
        shapes.add(shape)
        length.append(geom.Length())
        part = max((geom.GetGeometryRef(i) for i in range(geom.GetGeometryCount())),
                   key=lambda segment: segment.Length())
        point = part.Value(part.Length() / 2)
        lon, lat, _ = transform.TransformPoint(point.GetX(), point.GetY())
        hit, cell = cell_value(values, *gdal.ApplyGeoTransform(inverse, lon, lat))
        hits[hit] += 1
        if cell is not None:
            visited.add(cell)
            if hit != "model_nodata":
                finite.add(cell)
    if codes != {1: 402, 2: 148, 3: 1101} or sum(hits.values()) != codes[3]:
        raise ValueError("geometry classifications did not reconcile with pinned product")
    return {
        "scope": "positive_mapped_lines_only_no_coverage_mask",
        "model_quantity": "modelled_proportion_of_cell_area_affected",
        "code_counts": dict(sorted(codes.items())),
        "code3_undissolved_length_m": math.fsum(length),
        "code3_midpoint_placement": {k: hits[k] for k in (
            "model_positive", "model_zero", "model_nodata", "outside")},
        "distinct_raster_cells": len(visited),
        "distinct_finite_raster_cells": len(finite),
        "model_admission": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scarp_gpkg", type=Path)
    parser.add_argument("model_tiff", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.scarp_gpkg, args.model_tiff), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
