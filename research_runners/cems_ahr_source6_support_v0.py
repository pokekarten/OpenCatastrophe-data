# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay one CEMS observation-support diagnostic; no dry-truth/model score."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

SIZE = 5785961
SHA256 = "dc65d1861a850c4bc6fb2985759d45c1f08cb45c8345cbe027eef160de216808"
STEMS = ("areaOfInterestA", "imageFootprintA", "observedEventA")
PREFIX = "EMSR517_AOI15_GRA_MONIT01_"
SOURCE = 6


def name(stem, ext):
    return f"{PREFIX}{stem}_r1_v3.{ext}"


def members(raw):
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("pinned CEMS vector ZIP mismatch")
    expected = [name(stem, ext) for stem in STEMS for ext in ("dbf", "prj", "shp", "shx")]
    expected.append(name("source", "dbf"))
    with ZipFile(io.BytesIO(raw)) as archive:
        listed = archive.namelist()
        if len(listed) != 76 or any(listed.count(n) != 1 for n in expected):
            raise ValueError("unexpected archive inventory")
        return {n: archive.read(n) for n in expected}


def select_source(footprints, events):
    """Keep the one acquisition's masks and separate water from traces."""
    images = [g for d, g in footprints if d["or_src_id"] == SOURCE and d["obj_type"] == "Image Footprint"]
    exclusions = [g for d, g in footprints if d["or_src_id"] == SOURCE and d["obj_type"] == "Not Analysed"]
    wet = [g for d, g in events if d["dmg_src_id"] == SOURCE and d["notation"] == "Flooded area"]
    return images, exclusions, wet


def replay(raw):
    selected = members(raw)
    from osgeo import ogr, osr  # Optional system GDAL Python bindings for original geometry

    ogr.UseExceptions()
    equal_area = osr.SpatialReference()
    equal_area.ImportFromEPSG(3035)
    equal_area.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

    def rows(path, fields, geometry=True):
        ds = ogr.Open(str(path), 0)
        layer = ds.GetLayer()
        if {f.GetName() for f in layer.schema} != set(fields):
            raise ValueError("unexpected CEMS field schema")
        if geometry:
            src = layer.GetSpatialRef().Clone()
            if src.GetAuthorityCode(None) != "4326" or src.GetDataAxisToSRSAxisMapping() != [2, 1]:
                raise ValueError("unexpected WGS84 geometry axis order")
            trans = osr.CoordinateTransformation(src, equal_area)
        for f in layer:
            if not geometry:
                yield f.items(), None
                continue
            g = f.GetGeometryRef().Clone()
            if (g.GetGeometryName() not in ("POLYGON", "MULTIPOLYGON") or g.IsEmpty()
                    or not g.IsValid() or g.Transform(trans) != 0 or not g.IsValid()):
                raise ValueError("unexpected polygon or reprojection")
            yield f.items(), g

    def union(polygons):
        multi = ogr.Geometry(ogr.wkbMultiPolygon)
        for g in polygons:
            if g.GetGeometryName() == "POLYGON":
                multi.AddGeometry(g)
            else:
                for p in g:
                    multi.AddGeometry(p)
        return multi.UnionCascaded()

    with TemporaryDirectory() as work:
        root = Path(work)
        for n, data in selected.items():
            (root / n).write_bytes(data)
        source_rows = list(rows(root / name("source", "dbf"), (
            "source_nam", "src_date", "source_tm", "sensor_gsd", "eventphase", "src_id"), False))
        by_id = {d["src_id"]: d for d, _ in source_rows}
        if len(by_id) != len(source_rows):
            raise ValueError("duplicate source ID")
        source = by_id[SOURCE]
        if (source["source_nam"], source["src_date"], source["source_tm"],
                source["sensor_gsd"], source["eventphase"]) != (
                    "Pleiades-1A-1B", "20/07/2021", "T10:35:35Z", "0.5 m", "Post-event"):
            raise ValueError("source 6 acquisition identity changed")
        ((identity, aoi),) = rows(root / name(STEMS[0], "shp"),
                                 ("emsr_id", "glide_no", "area_id", "locality", "map_type"))
        if (identity["emsr_id"], identity["area_id"], identity["map_type"]) != ("EMSR517", "15", "Grading-Monit01"):
            raise ValueError("unexpected activation, AOI or product")
        footprints = list(rows(root / name(STEMS[1], "shp"), ("obj_type", "or_src_id")))
        events = list(rows(root / name(STEMS[2], "shp"),
                           ("event_type", "obj_desc", "det_method", "notation", "dmg_src_id", "area")))
    if any(d["or_src_id"] not in by_id for d, _ in footprints) or any(
            d["dmg_src_id"] not in by_id for d, _ in events):
        raise ValueError("missing CEMS source attribution")
    counts = Counter((d["dmg_src_id"], d["notation"]) for d, _ in events)
    if counts != {(6, "Flooded area"): 23, (6, "Flood trace"): 43,
                  (7, "Flooded area"): 59, (7, "Flood trace"): 48}:
        raise ValueError("unexpected mapped observation classes or attribution")
    images, exclusions, wet = select_source(footprints, events)
    if (len(footprints), len(images), len(exclusions), len(wet)) != (124, 1, 117, 23):
        raise ValueError("unexpected source 6 mask/observation counts")
    coverage = images[0].Intersection(aoi)
    if not all(g.Intersects(coverage) for g in exclusions):
        raise ValueError("not all source 6 exclusions meet its AOI footprint")
    excluded = coverage.Intersection(union(exclusions))
    support = coverage.Difference(excluded)
    positive = union(wet)
    areas = {k: g.GetArea() / 1e6 for k, g in {
        "aoi": aoi, "aoi_inside_source_6_footprint": coverage, "excluded": excluded,
        "provisional_support": support, "mapped_flooded_area": positive,
        "mapped_flooded_area_inside_support": positive.Intersection(support),
        "mapped_flooded_area_outside_support": positive.Difference(support),
    }.items()}
    if not (0 < areas["excluded"] < areas["aoi_inside_source_6_footprint"] <= areas["aoi"]
            and abs(areas["excluded"] + areas["provisional_support"]
                    - areas["aoi_inside_source_6_footprint"]) < 1e-6
            and 0 < areas["mapped_flooded_area_outside_support"] < areas["mapped_flooded_area"]):
        raise ValueError("unexpected support geometry relationships")
    return {
        "product": "EMSR517 AOI15 Grading Monitoring 01 r1 RTP01 v3",
        "input_sha256": SHA256, "source_epsg": 4326, "area_epsg": 3035,
        "post_event_source_id": SOURCE, "post_event_acquisition_utc": "2021-07-20T10:35:35Z",
        "exclusion_count": len(exclusions),
        "mapped_rows_by_source_and_class": {f"{i}:{c}": n for (i, c), n in sorted(counts.items())},
        "area_km2": {k: round(v, 8) for k, v in areas.items()},
        "support_scope": "CEMS source 6 only: AOI intersect footprint minus its own not-analysed polygons",
        "supports_negative_or_dry_labels": False, "applies_to_kit_mosaic": False,
        "peak_or_independent_model_score_supported": False, "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    with parser.parse_args().archive.open("rb") as stream:
        raw = stream.read(SIZE + 1)
    print(json.dumps(replay(raw), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
