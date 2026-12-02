# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the bounded Strunde ZIP sample against the pinned Cologne boundary."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import uuid
import xml.etree.ElementTree as ET

from research_runners.nrw_hqhaeufig_zip_sample_v0 import inspect, STRUNDE, SUFFIX_SIZE

WFS = "{http://www.opengis.net/wfs/2.0}"
GML = "{http://www.opengis.net/gml/3.2}"
DVG = "{http://www.geobasis.nrw.de}"
ATTRS = {"GN": "Köln", "KN": "05315000", "ART": "G", "STAND": "20251112"}
CRS = "urn:ogc:def:crs:EPSG::25832"
CITY_WKB_SHA = "0d7a79531d6e01d302f2a305f9c32dd04af6f1347fc5e114aa78f2c0724fd5e6"
XML_LIMIT = 1_000_000
PIXEL_LIMIT = 36_000_000


def boundary(raw):
    if len(raw) > XML_LIMIT:
        raise ValueError("boundary XML exceeds the byte limit")
    doc = raw.decode("utf-8")
    if "<!DOCTYPE" in doc.upper() or "<!ENTITY" in doc.upper():
        raise ValueError("unexpected boundary XML declarations")
    root = ET.fromstring(doc)
    if (root.tag != WFS + "FeatureCollection"
            or root.get("numberReturned") != "1" or root.get("numberMatched") != "1"):
        raise ValueError("exactly one Cologne result required")
    features = root.findall(WFS + "member")
    if len(features) != 1 or len(features[0]) != 1 or features[0][0].tag != DVG + "nw_dvg1_gem":
        raise ValueError("unexpected boundary feature type")
    f = features[0][0]
    for k, wanted in ATTRS.items():
        fields = f.findall(DVG + k)
        if len(fields) != 1 or fields[0].text != wanted:
            raise ValueError("boundary identity or release date drift")
    geometries = f.findall(DVG + "msGeometry/" + GML + "Polygon")
    if len(geometries) != 1 or geometries[0].get("srsName") != CRS:
        raise ValueError("Cologne boundary polygon and native CRS required")
    from osgeo import ogr
    geom = ogr.CreateGeometryFromGML(ET.tostring(geometries[0], encoding="unicode"))
    if geom is None or geom.IsEmpty() or not geom.IsValid() or geom.GetArea() <= 0:
        raise ValueError("invalid Cologne geometry")
    if hashlib.sha256(geom.ExportToWkb(ogr.wkbNDR)).hexdigest() != CITY_WKB_SHA:
        raise ValueError("Cologne geometry does not match pin")
    return geom


def summarize(dataset, city):
    import numpy as np
    from osgeo import gdal, ogr, osr
    width, height = dataset.RasterXSize, dataset.RasterYSize
    transform = dataset.GetGeoTransform()
    ref = dataset.GetSpatialRef()
    exact = osr.SpatialReference()
    exact.ImportFromEPSG(25832)
    if (dataset.RasterCount != 1 or not 0 < width * height <= PIXEL_LIMIT
            or ref is None or not ref.IsSame(exact)
            or not all(math.isfinite(x) for x in transform)
            or (transform[1], transform[2], transform[4], transform[5]) != (1, 0, 0, -1)):
        raise ValueError("unsupported raster CRS, grid or bounds")
    data = dataset.GetRasterBand(1)
    if data.DataType != gdal.GDT_Float32 or data.GetNoDataValue() != 0:
        raise ValueError("expected Float32 and NoData 0")
    if data.GetScale() not in (None, 1) or data.GetOffset() not in (None, 0):
        raise ValueError("unreviewed raster scale or offset")
    mem = ogr.GetDriverByName("Memory").CreateDataSource("")
    layer = mem.CreateLayer("city", srs=ref, geom_type=ogr.wkbPolygon)
    f = ogr.Feature(layer.GetLayerDefn())
    f.SetGeometry(city)
    if layer.CreateFeature(f) != 0:
        raise ValueError("could not load boundary geometry")
    mask = gdal.GetDriverByName("MEM").Create("", width, height, 1, gdal.GDT_Byte)
    mask.SetGeoTransform(transform)
    mask.SetProjection(ref.ExportToWkt())
    inside = mask.GetRasterBand(1)
    inside.Fill(0)
    # GDAL's default polygon rasterization uses cell centres, not all touched.
    if gdal.RasterizeLayer(mask, [1], layer, burn_values=[1]) != 0:
        raise ValueError("could not rasterize Cologne boundary")
    total = nodata = nonfinite = negative = positives = outside = 0
    lowest, highest = float("inf"), float("-inf")
    for start in range(0, height, 256):
        count = min(256, height - start)
        window = data.ReadAsArray(0, start, width, count)
        selected = inside.ReadAsArray(0, start, width, count)
        if window is None or selected is None:
            raise ValueError("raster window read failed")
        values = window[selected == 1]
        finite = np.isfinite(values)
        positive = values[finite & (values > 0)]
        outside += int(np.count_nonzero((selected == 0) & np.isfinite(window) & (window > 0)))
        total += values.size
        nodata += int(np.count_nonzero(values == 0))
        nonfinite += int(np.count_nonzero(~finite))
        negative += int(np.count_nonzero(finite & (values < 0)))
        positives += positive.size
        if positive.size:
            lowest = min(lowest, float(positive.min()))
            highest = max(highest, float(positive.max()))
    if total != nodata + nonfinite + negative + positives:
        raise ValueError("pixel accounting mismatch")
    return {
        "city_raster_cell_centres": total,
        "city_positive_finite_not_nodata": positives,
        "outside_city_positive_finite_not_nodata": outside,
        "city_nodata_zero": nodata,
        "city_nonfinite": nonfinite,
        "city_negative_finite": negative,
        "positive_raw_min": lowest if positives else None,
        "positive_raw_max": highest if positives else None,
        "depth_unit": data.GetUnitType() or None,
        "zero_or_nodata_establishes_dry": False,
        "model_admitted": False,
    }


def run(suffix, window, xml):
    from osgeo import gdal
    _, tiff = inspect(suffix, window, STRUNDE)
    city = boundary(xml)
    name = "/vsimem/strunde-" + uuid.uuid4().hex + ".tif"
    gdal.UseExceptions()
    gdal.FileFromMemBuffer(name, tiff)
    raster = None
    try:
        raster = gdal.OpenEx(name, gdal.OF_RASTER | gdal.OF_READONLY, allowed_drivers=["GTiff"])
        if raster is None or (raster.RasterXSize, raster.RasterYSize) != STRUNDE.size:
            raise ValueError("unexpected pinned TIFF dimensions")
        return {
            **summarize(raster, city),
            "strunde_tiff_sha256": STRUNDE.tile_sha,
            "cologne_wkb_sha256": CITY_WKB_SHA,
            "cologne_attrs": ATTRS,
        }
    finally:
        raster = None
        gdal.Unlink(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suffix", required=True, type=Path)
    parser.add_argument("--tile-window", required=True, type=Path)
    parser.add_argument("--boundary", required=True, type=Path)
    args = parser.parse_args()
    with args.suffix.open("rb") as suffix, args.tile_window.open("rb") as window, args.boundary.open("rb") as xml:
        result = run(suffix.read(SUFFIX_SIZE + 1), window.read(STRUNDE.window_size + 1), xml.read(XML_LIMIT + 1))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
