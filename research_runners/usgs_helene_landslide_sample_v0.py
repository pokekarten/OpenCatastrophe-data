# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay pinned, bounded USGS Helene landslide occurrence metadata; no absence or damage."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode

LAYER = ("https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/"
         "USGS_Hurricane_Helene_Landslide_Inventory/FeatureServer/0")
BBOX = (-82.44, 35.58, -82.34, 35.64)
LIMIT = 200
SIZE = 6682
SHA256 = "6361887780a404b0b288f6ecc99cdcc1689cf7b079c0dbdc200bf50151c4000f"
COUNT_SHA256 = "4bb1c5565a7c3b37ff5b2fe88ab755ec966e906ebfb1983b2a9f2ac5836ca4f2"
FIELDS = {"FID": "esriFieldTypeOID", "Source": "esriFieldTypeString",
          "Impact": "esriFieldTypeString"}


def query_urls():
    params = {"where": "1=1", "geometry": ",".join(map(str, BBOX)),
              "geometryType": "esriGeometryEnvelope", "inSR": "4326",
              "spatialRel": "esriSpatialRelIntersects"}
    count = dict(params, returnCountOnly="true", f="json")
    data = dict(params, outFields="FID,Source,Impact", outSR="4326",
                returnGeometry="true", orderByFields="FID ASC",
                resultRecordCount=str(LIMIT), f="json")
    return {k: f"{LAYER}/query?{urlencode(v)}" for k, v in (("count", count), ("data", data))}


def summarize(data, count):
    if (type(count) is not dict or set(count) != {"count"}
            or type(count["count"]) is not int or not 0 < count["count"] < LIMIT):
        raise ValueError("invalid or unbounded independent count response")
    if (type(data) is not dict or "error" in data
            or data.get("geometryType") != "esriGeometryPoint"
            or data.get("objectIdFieldName") != "FID"
            or data.get("spatialReference") != {"wkid": 4326, "latestWkid": 4326}
            or data.get("exceededTransferLimit", False) is not False):
        raise ValueError("non-point, truncated or wrong-CRS response")
    fields = data.get("fields")
    if (type(fields) is not list or len(fields) != len(FIELDS)
            or any(type(f) is not dict for f in fields)
            or {f.get("name"): f.get("type") for f in fields} != FIELDS):
        raise ValueError("unexpected impact/source fields")
    rows = data.get("features")
    if type(rows) is not list or len(rows) != count["count"]:
        raise ValueError("feature and independent count mismatch")
    w, s, e, n = BBOX
    ids, points, impacts, sources = [], set(), Counter(), Counter()
    for row in rows:
        a, geometry = row["attributes"], row["geometry"]
        oid = a.get("FID")
        if type(oid) is not int or oid < 0 or (ids and oid <= ids[-1]):
            raise ValueError("non-integer, repeated or unsorted FID")
        if set(geometry) != {"x", "y"}:
            raise ValueError("non-2D point")
        x, y = geometry["x"], geometry["y"]
        if (type(x) not in (int, float) or type(y) not in (int, float)
                or not math.isfinite(x) or not math.isfinite(y) or not (w <= x <= e and s <= y <= n)):
            raise ValueError("invalid or out-of-scope point")
        source, impact = a.get("Source"), a.get("Impact")
        if (type(source) is not str or not source or type(impact) is not str or not impact
                or any(not part or part != part.strip() for part in source.split(","))):
            raise ValueError("missing or malformed evidence label")
        if (x, y) in points:
            raise ValueError("repeated point position")
        ids.append(oid)
        points.add((x, y))
        impacts[impact] += 1
        sources.update(set(source.split(",")))
    return {
        "bbox_lonlat": list(BBOX), "source_epsg": 4326,
        "rows_matched_to_count": len(ids), "unique_positions": len(points),
        "impact_labels_as_published": dict(impacts),
        "source_tokens_as_published_nonexclusive": dict(sources),
        "unmapped_is_non_occurrence": False, "economic_damage_measured": False,
        "independent_holdout_verified": False, "model_input_approved": False,
    }


def replay(raw, count):
    if (len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256 or len(count) != 12
            or hashlib.sha256(count).hexdigest() != COUNT_SHA256):
        raise ValueError("pinned USGS query responses mismatch")
    return dict(summarize(json.loads(raw), json.loads(count)),
                feature_body_sha256=SHA256, count_body_sha256=COUNT_SHA256)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("features", type=Path, nargs="?")
    parser.add_argument("count", type=Path, nargs="?")
    parser.add_argument("--urls", action="store_true")
    args = parser.parse_args()
    if args.urls and args.features is None and args.count is None:
        print(json.dumps(query_urls(), indent=2))
    elif not args.urls and args.features is not None and args.count is not None:
        with args.features.open("rb") as f, args.count.open("rb") as c:
            print(json.dumps(replay(f.read(SIZE + 1), c.read(13)), indent=2, sort_keys=True))
    else:
        parser.error("provide both response paths, or --urls alone")


if __name__ == "__main__":
    main()
