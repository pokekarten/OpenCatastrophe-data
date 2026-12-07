# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the source-bound Ahr extent scope check without publishing geometry."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

SIZE = 43721
SHA256 = "e485529ab13de82071a987949cbb7dbceefb681e9bdf958601da2f1d7089c659"
DIR = "Inundation_Area_July2022_RiverAhr"
COMPONENTS = {"cpg": 5, "dbf": 35210, "prj": 145, "shp": 58796, "shx": 1156}
BBOX = [6.7, 50.35, 7.4, 50.60]
RECTANGLE = "BuildMbr(6.7,50.35,7.4,50.60,4326)"


def members(raw):
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("pinned Zenodo ZIP mismatch")
    expected = {f"{DIR}/": 0}
    expected.update({f"{DIR}/geo_flooding.{ext}": n for ext, n in COMPONENTS.items()})
    with ZipFile(io.BytesIO(raw)) as archive:
        files = archive.infolist()
        if len(files) != len(expected) or {i.filename: i.file_size for i in files} != expected:
            raise ValueError("unexpected archive inventory")
        return {
            f"geo_flooding.{ext}": archive.read(f"{DIR}/geo_flooding.{ext}")
            for ext in COMPONENTS
        }


def ogr(file, *args):
    return json.loads(subprocess.run(
        ["ogrinfo", "-ro", "-json", *args, str(file)],
        capture_output=True, check=True, timeout=30
    ).stdout)


def scope(raw):
    data = members(raw)
    with TemporaryDirectory() as work:
        root = Path(work)
        for name, body in data.items():
            (root / name).write_bytes(body)
        shp = root / "geo_flooding.shp"
        meta = ogr(shp, "-so", "-al")
        if len(meta["layers"]) != 1:
            raise ValueError("expected one source layer")
        layer = meta["layers"][0]
        if [(f["name"], f["type"]) for f in layer["fields"]] != [
            ("source", "String"), ("area", "Real")
        ]:
            raise ValueError("unexpected attribute schema")
        geom = layer["geometryFields"]
        if len(geom) != 1 or geom[0]["type"] != "Polygon":
            raise ValueError("unexpected geometry schema")
        cs = geom[0]["coordinateSystem"]
        if cs["projjson"]["id"] != {"authority": "EPSG", "code": 4326} or cs[
            "dataAxisToSRSAxisMapping"
        ] != [2, 1]:
            raise ValueError("unexpected CRS or axis mapping")

        def compare(statement):
            result = ogr(shp, "-features", "-dialect", "SQLite", "-sql", statement)
            return result["layers"][0]["features"][0]["properties"]

        whole = compare(
            "SELECT count(*) AS n, sum(ST_IsValid(geometry)) AS valid_n, "
            "count(DISTINCT hex(ST_AsBinary(geometry))) AS exact_distinct, "
            "sum(ST_Area(ST_Transform(geometry,3035))) AS summed_m2, "
            "ST_Area(ST_Union(ST_Transform(geometry,3035))) AS union_m2 FROM geo_flooding"
        )
        clip = compare(
            "SELECT count(*) AS n, "
            f"ST_Area(ST_Union(ST_Transform(ST_Intersection(geometry,{RECTANGLE}),3035))) AS union_m2 "
            f"FROM geo_flooding WHERE ST_Intersects(geometry,{RECTANGLE})"
        )
    if not layer["featureCount"] == whole["n"] == whole["valid_n"] == whole["exact_distinct"] == 132:
        raise ValueError("unexpected invalid, empty or byte-duplicate geometry")
    sizes = [clip["union_m2"], whole["union_m2"], whole["summed_m2"]]
    if not (0 < clip["n"] < whole["n"] and all(math.isfinite(x) for x in sizes)
            and 0 < sizes[0] < sizes[1] <= sizes[2]):
        raise ValueError("unexpected area/scope relationship")
    return {
        "event_year_from_publication": 2021,
        "source_epsg": 4326, "area_epsg": 3035,
        "input_sha256": SHA256, "source_extent": geom[0]["extent"],
        "whole_file": whole,
        "diagnostic_bbox_lonlat": BBOX, "diagnostic_clip": clip,
        "exact_paper_coverage_mask_verified": False,
        "unobserved_areas_are_dry": False,
        "verified_as_model_holdout": False,
        "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as stream:
        raw = stream.read(SIZE + 1)
    print(json.dumps(scope(raw), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
