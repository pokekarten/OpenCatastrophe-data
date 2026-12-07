# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded GFM STAC collection preflight: collection metadata is not model admission."""
import argparse
import hashlib
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlparse

URL = "https://stac.eodc.eu/api/v1/collections/GFM"
LAYERS = {"ensemble_flood_extent", "exclusion_mask", "reference_water_mask", "advisory_flags"}
MAX_BYTES = 262144

def valid_items_link(href):
    """Reject non-string links, credentials, ports and noncanonical routes."""
    if not isinstance(href, str):
        return False
    try:
        u = urlparse(href)
        return (u.scheme == "https" and u.hostname == "stac.eodc.eu"
                and u.port in (None, 443) and u.username is None and u.password is None
                and u.path == "/api/v1/collections/GFM/items"
                and not u.params and not u.query and not u.fragment)
    except (ValueError, TypeError):
        return False

def valid_license_link(href):
    """Pin official GFM product terms URL; link identity is not rights clearance."""
    if not isinstance(href, str):
        return False
    try:
        u = urlparse(href)
        return (u.scheme == "https" and u.hostname == "global-flood.emergency.copernicus.eu"
                and u.username is None and u.password is None and u.port in (None, 443)
                and u.path == "/terms-of-service/" and not u.params
                and not u.query and not u.fragment)
    except (ValueError, TypeError):
        return False

def valid_geotiff_media(value):
    """Check media type and exact application parameter, not substring matches."""
    if not isinstance(value, str):
        return False
    parts = [part.strip().lower() for part in value.split(";")]
    return (parts[0] == "image/tiff" and
            sum(p.startswith("application=") for p in parts[1:]) == 1 and
            "application=geotiff" in parts[1:])

def inspect(body):
    obj = json.loads(body)
    if not isinstance(obj, dict):
        raise ValueError("GFM STAC collection must be an object")
    if obj.get("type") != "Collection" or obj.get("id") != "GFM" or obj.get("stac_version") != "1.0.0":
        raise ValueError("GFM STAC collection identity/version mismatch")
    if not isinstance(obj.get("license"), str) or not obj["license"].strip():
        raise ValueError("Missing collection license declaration")
    assets = obj.get("item_assets", {})
    if not isinstance(assets, dict) or not LAYERS <= assets.keys():
        raise ValueError("Required science layers absent")
    if any(not isinstance(assets[k], dict) or not valid_geotiff_media(assets[k].get("type", "")) for k in LAYERS):
        raise ValueError("Required layers not GeoTIFF")
    links = obj.get("links")
    if not isinstance(links, list) or any(not isinstance(x, dict) for x in links):
        raise ValueError("GFM STAC links must be a list of objects")
    if not any(x.get("rel") == "license" and valid_license_link(x.get("href", "")) for x in links):
        raise ValueError("No HTTPS license link")
    if not any(x.get("rel") == "items" and valid_items_link(x.get("href", ""))
               for x in links):
        raise ValueError("No HTTPS items link")
    return {"source_id": "copernicus.cems.gfm.v4.1.1", "collection": "GFM",
            "stac_version": obj["stac_version"], "collection_license": obj.get("license"),
            "layers": sorted(LAYERS), "body_bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "product_version_verified": False, "original_scene_verified": False,
            "commercial_use_cleared": False, "redistribution_cleared": False,
            "asset_rights_cleared": False,
            "model_input_approved": False}

def valid_collection_url(href):
    """Prevent redirected metadata reads from changing provider identity."""
    try:
        u = urlparse(href)
        return (u.scheme == "https" and u.hostname == "stac.eodc.eu"
                and u.port in (None, 443) and u.username is None and u.password is None
                and u.path == "/api/v1/collections/GFM"
                and not u.params and not u.query and not u.fragment)
    except (ValueError, TypeError):
        return False

class NoRedirect(HTTPRedirectHandler):
    """Reject redirects before following any untrusted Location header."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("GFM collection redirects are not allowed")

def fetch():
    req = Request(URL, headers={"Accept": "application/json",
                               "User-Agent": "OpenCatastrophe-data-GFM-metadata-preflight/1.0"})
    with build_opener(NoRedirect()).open(req, timeout=15) as response:
        if not valid_collection_url(response.geturl()):
            raise ValueError("Unexpected redirected collection URL")
        if response.status != 200 or "json" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("Unexpected HTTP status or content type")
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Collection response exceeds byte limit")
    return body

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Offline original collection JSON path; otherwise bounded official GET")
    args = parser.parse_args()
    body = open(args.input, "rb").read(MAX_BYTES + 1) if args.input else fetch()
    if len(body) > MAX_BYTES:
        raise ValueError("Input exceeds byte limit")
    print(json.dumps(inspect(body), sort_keys=True))
