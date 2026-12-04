# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline, aggregate-only check of the pinned Vipava observed flood extent."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import stat
import sys
import uuid
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

SIZE = 29547
MD5 = "30747dc256a2395f7a46759ed1b2c6b7"
SHA256 = "0412bc030599049ffe4a04fdb0c2dd959633ebc2ca73da3b67bf206b5ca3e990"
STEM = "Inundation_extent_observed"
MEMBERS = {
    STEM + ".cpg": 5,
    STEM + ".dbf": 2280,
    STEM + ".prj": 397,
    STEM + ".shp": 48488,
    STEM + ".shx": 116,
}
PARAMETERS = {
    "central_meridian": 15,
    "latitude_of_origin": 0,
    "scale_factor": 0.9999,
    "false_easting": 500000,
    "false_northing": -5000000,
}


def verify_pin(raw):
    if (len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256
            or hashlib.md5(raw, usedforsecurity=False).hexdigest() != MD5):
        raise ValueError("archive length or digest differs from the pinned observation")


def verify_archive(raw):
    with ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        if len(infos) != len(MEMBERS) or {i.filename for i in infos} != MEMBERS.keys():
            raise ValueError("unexpected ZIP members")
        for info in infos:
            if (info.file_size != MEMBERS[info.filename] or info.flag_bits & 1
                    or info.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
                    or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError("unsupported ZIP member metadata")
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC mismatch")


def checked_union_area(sum_area, union_area):
    """Reject nonfinite, inconsistent, or overlapping source polygons."""
    if (not math.isfinite(sum_area) or not math.isfinite(union_area)
            or sum_area <= 0 or union_area <= 0
            or abs(sum_area - union_area) > 0.01):
        raise ValueError("polygon union area invalid or polygons overlap")
    return union_area


def inspect(raw):
    verify_pin(raw)
    verify_archive(raw)
    from osgeo import gdal, ogr, osr

    gdal.UseExceptions()
    path = "/vsimem/vipava-observed-" + uuid.uuid4().hex + ".zip"
    gdal.FileFromMemBuffer(path, raw)
    ds = layer = None
    try:
        ds = gdal.OpenEx("/vsizip/" + path + "/" + STEM + ".shp",
                         gdal.OF_VECTOR | gdal.OF_READONLY)
        if ds is None or ds.GetLayerCount() != 1:
            raise ValueError("one vector layer required")
        layer = ds.GetLayer(0)
        ref = layer.GetSpatialRef()
        if (ref is None or not ref.IsProjected() or ref.GetLinearUnits() != 1
                or ref.GetAttrValue("PROJECTION") != "Transverse_Mercator"
                or any(ref.GetProjParm(k) != v for k, v in PARAMETERS.items())):
            raise ValueError("native metre-grid CRS changed")
        epsg = osr.SpatialReference()
        epsg.ImportFromEPSG(3794)
        same = bool(ref.IsSame(epsg))
        schema = layer.GetLayerDefn()
        if schema.GetFieldCount() != 18 or any(
            schema.GetFieldDefn(i).GetType() != ogr.OFTString for i in range(18)
        ):
            raise ValueError("schema differs from pinned archive")
        area = 0.0
        parts = ogr.Geometry(ogr.wkbMultiPolygon)
        for feature in layer:
            geometry = feature.GetGeometryRef()
            if (geometry is None or geometry.GetGeometryName() != "POLYGON"
                    or geometry.IsEmpty() or not geometry.IsValid()
                    or not math.isfinite(geometry.GetArea()) or geometry.GetArea() <= 0):
                raise ValueError("expected valid nonempty polygon")
            parts.AddGeometry(geometry)
            area += geometry.GetArea()
        if parts.GetGeometryCount() != 2:
            raise ValueError("expected two polygons")
        union = parts.UnionCascaded()
        if union is None or union.IsEmpty() or not union.IsValid():
            raise ValueError("polygon union failed")
        union_area = union.GetArea()
        checked_union_area(area, union_area)
        return {
            "evidence_class": "PINNED_ORIGINAL_OBSERVED_EXTENT_SCHEMA_AND_NATIVE_AREA_ONLY",
            "source_record": 22275184,
            "archive_bytes": SIZE,
            "archive_sha256": SHA256,
            "publisher_md5_verified": True,
            "zip_members_crc_verified": len(MEMBERS),
            "geometry_type": "Polygon",
            "valid_polygon_features": parts.GetGeometryCount(),
            "string_fields": 18,
            "native_linear_unit": "metre",
            "native_crs_authority": ref.GetAuthorityCode(None),
            "gdal_matches_epsg_3794": same,
            "native_union_area_m2": round(union_area, 2),
            "native_overlap_area_m2": round(max(0, area - union_area), 2),
            "independent_holdout_of_publisher_model": False,
            "scientific_admitted": False,
            "original_asset_admitted": False,
        }
    finally:
        layer = ds = None
        gdal.Unlink(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Reviewed local original ZIP, or - for stdin; no network")
    args = parser.parse_args()
    if args.archive == "-":
        raw = sys.stdin.buffer.read(SIZE + 1)
    else:
        with Path(args.archive).open("rb") as stream:
            raw = stream.read(SIZE + 1)
    print(json.dumps(inspect(raw), sort_keys=True))


if __name__ == "__main__":
    main()
