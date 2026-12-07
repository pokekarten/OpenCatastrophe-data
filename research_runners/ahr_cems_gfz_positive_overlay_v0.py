# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Overlay dated CEMS positive water mapping with pinned GFZ maximum depths.

This is a geometry and scope diagnostic, not validation of event peaks,
observations of dry land, a flood-depth comparison or model admission.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from research_runners import cems_ahr_source6_support_v0 as cems
from research_runners import gfz_ahr_rim2d_depth_pair_v0 as gfz

THRESHOLDS = (0.10, 0.30)


def bounded(path, size):
    with path.open("rb") as stream:
        return stream.read(size + 1)


def box(ogr, xmin, ymin, xmax, ymax):
    return ogr.CreateGeometryFromWkt(
        f"POLYGON (({xmin} {ymin},{xmax} {ymin},{xmax} {ymax},"
        f"{xmin} {ymax},{xmin} {ymin}))"
    )


def area(g):
    if g.GetGeometryName() in ("POLYGON", "MULTIPOLYGON"):
        return g.GetArea()
    if g.GetGeometryName() == "GEOMETRYCOLLECTION":
        return math.fsum(area(child) for child in g)
    return 0.0


def union(ogr, polygons):
    mul = ogr.Geometry(ogr.wkbMultiPolygon)
    for polygon in polygons:
        if polygon.GetGeometryName() == "POLYGON":
            mul.AddGeometry(polygon)
        else:
            for part in polygon:
                mul.AddGeometry(part)
    return mul.UnionCascaded()


def polygons(ogr, osr, target, cems_raw):
    # The existing runner validates the acquisition FK, exact archive/CRS and
    # expected classes before a second projection into the native depth grid.
    meta = cems.replay(cems_raw)
    with TemporaryDirectory() as work:
        root = Path(work)
        for n, data in cems.members(cems_raw).items():
            (root / n).write_bytes(data)

        def read(stem):
            ds = ogr.Open(str(root / cems.name(stem, "shp")), 0)
            layer = ds.GetLayer()
            src = layer.GetSpatialRef().Clone()
            transform = osr.CoordinateTransformation(src, target)
            for record in layer:
                geom = record.GetGeometryRef().Clone()
                if geom.Transform(transform) != 0 or not geom.IsValid():
                    raise ValueError("invalid CEMS transform to grid CRS")
                yield record.items(), geom

        ((_, aoi),) = read(cems.STEMS[0])
        image, exclusion, wet = cems.select_source(
            list(read(cems.STEMS[1])), list(read(cems.STEMS[2])))
        if tuple(map(len, (image, exclusion, wet))) != (1, 117, 23):
            raise ValueError("unexpected acquisition-specific geometry counts")
        support = image[0].Intersection(aoi).Difference(union(ogr, exclusion))
        wet = union(ogr, wet)
    return wet, support, meta


def rasters(raw, np):
    if len(raw) != gfz.SIZE or hashlib.sha256(raw).hexdigest() != gfz.ARCHIVE_SHA256:
        raise ValueError("pinned GFZ archive mismatch")
    with ZipFile(io.BytesIO(raw)) as archive:
        if len(archive.namelist()) != 15 or len(set(archive.namelist())) != 15:
            raise ValueError("unexpected GFZ archive inventory")
        for label, digest in gfz.SAMPLES.items():
            name = gfz.PREFIX + label + "_water_depth_max.asc"
            if archive.getinfo(name).file_size != gfz.MEMBER_SIZE:
                raise ValueError("unexpected GFZ member size")
            data = archive.read(name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("pinned GFZ raster hash mismatch")
            stream = io.BytesIO(data)
            if gfz.header(stream) != gfz.GRID:
                raise ValueError("native grid differs from declared GFZ grid")
            cols, rows, *_ = gfz.GRID
            grid = np.loadtxt(stream, dtype=np.float64)
            if (grid.shape != (rows, cols) or not np.isfinite(grid).all()
                    or np.any((grid != gfz.GRID[-1]) & (grid < 0))):
                raise ValueError("invalid GFZ depth data")
            yield grid


def mask(ogr, gdal, target, geom, x, top, cell, cols, rows, *, all_touched):
    raster = gdal.GetDriverByName("MEM").Create("", cols, rows, 1, gdal.GDT_Byte)
    raster.SetGeoTransform((x, cell, 0, top, 0, -cell))
    raster.SetProjection(target.ExportToWkt())
    vector = ogr.GetDriverByName("Memory").CreateDataSource("")
    layer = vector.CreateLayer("obs", target)
    feature = ogr.Feature(layer.GetLayerDefn())
    feature.SetGeometry(geom)
    if layer.CreateFeature(feature) != 0:
        raise ValueError("cannot add rasterization geometry")
    options = ["ALL_TOUCHED=TRUE"] if all_touched else []
    if gdal.RasterizeLayer(raster, [1], layer, burn_values=[1], options=options) != 0:
        raise ValueError("mask rasterization failed")
    return raster.GetRasterBand(1).ReadAsArray()


def measure(ogr, gdal, np, target, wet, support, grid, forecast, corrected, *,
            crosscheck=False):
    cols, rows, x, y, cell, nodata = grid
    if forecast.shape != (rows, cols) or corrected.shape != forecast.shape:
        raise ValueError("depth array dimensions disagree with grid")
    top = y + rows * cell
    within_support = wet.Intersection(support)
    clipped = within_support.Intersection(box(ogr, x, y, x + cols * cell, top))
    if area(clipped) <= 0:
        raise ValueError("no positive-area overlap between wet mapping, support and model")
    candidates = mask(ogr, gdal, target, clipped, x, top, cell, cols, rows,
                      all_touched=True)
    by_area = np.zeros((rows, cols), dtype=np.float64)
    for row, col in zip(*np.nonzero(candidates)):
        left, upper = x + int(col) * cell, top - int(row) * cell
        by_area[row, col] = area(
            clipped.Intersection(box(ogr, left, upper-cell, left+cell, upper))
        )
    clipped_area = area(clipped)
    if not math.isclose(float(by_area.sum()), clipped_area, rel_tol=1e-8, abs_tol=1e-5):
        raise ValueError("exact area closure failed at the native cell boundaries")
    compared = (by_area > 0) & (forecast != nodata) & (corrected != nodata)
    denominator = float(by_area[compared].sum())
    if denominator <= 0:
        raise ValueError("no wet area with valid depth in both model scenarios")

    def thresholds(weights):
        total = float(weights[compared].sum())
        if total <= 0:
            raise ValueError("area approximation found no common coverage")
        return {
            f"{d:.2f}": {
                "forecast": float(weights[compared & (forecast >= d)].sum()) / total,
                "corrected_forecast": float(weights[compared & (corrected >= d)].sum()) / total,
            }
            for d in THRESHOLDS
        }

    exact = thresholds(by_area)
    result = {
        "native_projected_wet_area_m2": area(wet),
        "inside_own_provisional_support_m2": area(within_support),
        "inside_native_model_rectangle_m2": clipped_area,
        "both_model_depths_numeric_m2": denominator,
        "wet_positive_cells_with_both_depths": int(compared.sum()),
        "area_share_at_or_above_model_depth_m": exact,
    }
    if crosscheck:
        # Separate cell-centre quadrature at 2 m: use the same observation
        # geometry, not a purported independent measurement of the flood.
        factor = 5
        centres = mask(ogr, gdal, target, clipped, x, top, cell / factor,
                       cols * factor, rows * factor, all_touched=False)
        approximate = centres.reshape(rows, factor, cols, factor).sum(axis=(1, 3))
        approximate = approximate * (cell / factor) ** 2
        approx = thresholds(approximate)
        max_difference = max(
            abs(exact[d][s] - approx[d][s]) for d in exact for s in exact[d]
        )
        if max_difference > 0.01:
            raise ValueError("independent 2 m quadrature disagrees by >1 point")
        result["quadrature_max_abs_share_difference"] = max_difference
    return result


def run(cems_path, gfz_path):
    import numpy as np
    from osgeo import gdal, ogr, osr

    gdal.UseExceptions()
    ogr.UseExceptions()
    target = osr.SpatialReference()
    if target.ImportFromEPSG(4647) != 0:
        raise ValueError("native GFZ-declared grid CRS unavailable")
    target.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    wet, support, meta = polygons(ogr, osr, target, bounded(cems_path, cems.SIZE))
    forecast, corrected = rasters(bounded(gfz_path, gfz.SIZE), np)
    return {
        **measure(ogr, gdal, np, target, wet, support, gfz.GRID, forecast, corrected,
                  crosscheck=True),
        "cems_archive_sha256": cems.SHA256,
        "cems_acquisition_utc": meta["post_event_acquisition_utc"],
        "gfz_archive_sha256": gfz.ARCHIVE_SHA256,
        "native_projected_epsg": 4647,
        "dry_negative_evidence": False,
        "simultaneous_depth_observation": False,
        "independent_validation_claimed": False,
        "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cems_archive", type=Path)
    parser.add_argument("gfz_archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.cems_archive, args.gfz_archive), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
