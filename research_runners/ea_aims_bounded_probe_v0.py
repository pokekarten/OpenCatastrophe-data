# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded OGC Features original-data probe; never grants model admission."""
import argparse
import hashlib
import json
from urllib.parse import urlparse
import re
from urllib.request import Request, build_opener, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    """Never follow provider redirects to an unreviewed host or path."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("HTTP redirect requires independent URL review")

HOST = "environment.data.gov.uk"
PREFIX = "/spatialdata/spatial-flood-defences-including-standardised-attributes/ogc/features/v1/collections/"
PROVIDER_PREFIX = "/geoservices/datasets/8e5be50f-d465-11e4-ba9a-f0def148f590/ogc/features/v1/collections/"
MAX_BYTES = 2_000_000
# Explicit research-probe complexity limits, not provider dataset limits.
MAX_RING_VERTICES = 1024
MAX_RESPONSE_EDGE_PAIRS = 1_000_000
MAX_COORDINATE_MAGNITUDE = 10**12

def valid_coordinates(value):
    """Require nested finite numeric coordinate pairs, not just nonempty lists."""
    import math
    if not isinstance(value, list) or not value:
        return False
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value):
        return 2 <= len(value) <= 3 and all(abs(v) <= MAX_COORDINATE_MAGNITUDE and math.isfinite(v) for v in value)
    return all(valid_coordinates(v) for v in value)

def valid_polygon_ring(ring, pair_budget=None):
    """Reject degenerate and self-crossing planar rings; no CRS/admission claim."""
    if not isinstance(ring, list) or not 4 <= len(ring) <= MAX_RING_VERTICES + 1:
        return False
    if pair_budget is None:
        pair_budget = [MAX_RESPONSE_EDGE_PAIRS]
    n = len(ring) - 1
    pairs = n * (n - 1) // 2
    if pairs > pair_budget[0]:
        return False
    pair_budget[0] -= pairs
    if not all(valid_geometry_coordinates("Point", p) for p in ring):
        return False
    if (ring[0] != ring[-1] or len({len(p) for p in ring}) != 1
            or len({tuple(p[:2]) for p in ring[:-1]}) != n):
        return False
    # Subtract the origin to avoid catastrophic cancellation at large offsets.
    x0, y0 = ring[0][:2]
    xy = [(p[0] - x0, p[1] - y0) for p in ring]
    if sum(xy[i][0] * xy[i + 1][1] - xy[i + 1][0] * xy[i][1]
           for i in range(len(xy) - 1)) == 0:
        return False

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def on_segment(a, b, p):
        return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

    def intersects(a, b, c, d):
        o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
        if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)):
            return True
        return ((o1 == 0 and on_segment(a, b, c)) or
                (o2 == 0 and on_segment(a, b, d)) or
                (o3 == 0 and on_segment(c, d, a)) or
                (o4 == 0 and on_segment(c, d, b)))

    n = len(xy) - 1
    for i in range(n):
        if xy[i] == xy[i + 1]:
            return False
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue  # Adjacent edges share an intentional endpoint.
            if intersects(xy[i], xy[i + 1], xy[j], xy[j + 1]):
                return False
    return True

def valid_geometry_coordinates(kind, coords, pair_budget=None):
    """Check coordinate nesting and minimal vertex counts per GeoJSON geometry."""
    if pair_budget is None:
        pair_budget = [MAX_RESPONSE_EDGE_PAIRS]
    if kind == "Point":
        return (isinstance(coords, list) and 2 <= len(coords) <= 3 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in coords) and valid_coordinates(coords))
    if kind == "MultiPoint":
        return isinstance(coords, list) and len(coords) >= 1 and all(valid_geometry_coordinates("Point", p) for p in coords)
    if kind == "LineString":
        return isinstance(coords, list) and len(coords) >= 2 and all(valid_geometry_coordinates("Point", p) for p in coords)
    if kind == "MultiLineString":
        return isinstance(coords, list) and len(coords) >= 1 and all(valid_geometry_coordinates("LineString", line) for line in coords)
    if kind == "Polygon":
        return isinstance(coords, list) and len(coords) >= 1 and all(valid_polygon_ring(ring, pair_budget) for ring in coords)
    if kind == "MultiPolygon":
        return isinstance(coords, list) and len(coords) >= 1 and all(valid_geometry_coordinates("Polygon", p, pair_budget) for p in coords)
    return False

def inspect_response(raw, content_type):
    if len(raw) > MAX_BYTES:
        raise ValueError("byte cap exceeded")
    if "json" not in content_type.lower():
        raise ValueError("unexpected content type")
    def reject_constant(value):
        raise ValueError("non-finite JSON constant: " + value)

    def unique_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate JSON key: " + key)
            obj[key] = value
        return obj

    data = json.loads(raw, parse_constant=reject_constant, object_pairs_hook=unique_keys)
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError("not a FeatureCollection")
    features = data.get("features")
    if not isinstance(features, list) or len(features) > 10:
        raise ValueError("invalid feature count")
    pair_budget = [MAX_RESPONSE_EDGE_PAIRS]
    for feature in features:
        if not isinstance(feature, dict) or feature.get("type") != "Feature" or not isinstance(feature.get("properties"), dict):
            raise ValueError("invalid feature")
        geometry = feature.get("geometry")
        if geometry is not None and (not isinstance(geometry, dict) or geometry.get("type") not in {"Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon"} or not isinstance(geometry.get("coordinates"), list) or not valid_geometry_coordinates(geometry["type"], geometry["coordinates"], pair_budget)):
            raise ValueError("invalid geometry")
    non_null_geometry_count = sum(f.get("geometry") is not None for f in features)
    # A successful HTTP/JSON parse is not proof of an original geometry sample.
    # Fail closed for empty or null-only responses; do not claim a verified CRS.
    if not features or non_null_geometry_count == 0:
        raise ValueError("no nonempty original geometry sample")
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
            "feature_count": len(features),
            "nonempty_original_features": True,
            "non_null_geometry_count": non_null_geometry_count,
            "geometry_qc_pass": True,
            "full_polygon_topology_verified": False,
            "polygon_ring_pair_budget_used": MAX_RESPONSE_EDGE_PAIRS - pair_budget[0],
            "response_crs": data.get("crs"),
            "crs_verified": False,
            "geometry_types": sorted({f["geometry"]["type"] for f in features if f.get("geometry")}),
            "property_keys": sorted({k for f in features for k in f["properties"]}),
            "crs": "unverified; inspect provider metadata and coordinate reference",
            "status": "research-only; rights and model gates unverified"}

def validate_target(url, collection_id):
    """Bind the requested collection to a separately verified provider ID."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", collection_id):
        raise ValueError("invalid collection ID")
    p = urlparse(url)
    allowed_paths = {prefix + collection_id + "/items" for prefix in (PREFIX, PROVIDER_PREFIX)}
    if (p.scheme != "https" or p.netloc != HOST or p.fragment
            or p.username is not None or p.password is not None
            or p.path not in allowed_paths or p.query != "limit=10"):
        raise ValueError("URL or collection ID not allowlisted")
    return collection_id


def fetch(url, collection_id):
    validate_target(url, collection_id)
    with build_opener(NoRedirect).open(Request(url, headers={"Accept": "application/geo+json", "User-Agent": "OpenCatastrophe-data research probe"}), timeout=15) as response:
        if response.status != 200:
            raise ValueError("unexpected HTTP status")
        receipt = inspect_response(response.read(MAX_BYTES + 1), response.headers.get("Content-Type", ""))
        receipt["collection_id"] = collection_id
        receipt["collection_id_verified"] = False  # Independent provider metadata review required
        return receipt

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--collection-id", required=True,
                        help="Exact ID separately checked against official /collections metadata")
    args = parser.parse_args()
    print(json.dumps({"url": args.url, **fetch(args.url, args.collection_id)}, indent=2, sort_keys=True))
