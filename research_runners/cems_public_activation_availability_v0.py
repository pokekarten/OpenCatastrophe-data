#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline validation of supplied CEMS Rapid Mapping metadata; no acquisition permission.

This checks provider-reported availability, not asset contents or hazard/damage truth.
No URLs, geometries, imagery or statistics values are emitted.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import re
from urllib.parse import urlsplit

MAX_BYTES = 5 * 1024 * 1024
HOST = "rapidmapping.emergency.copernicus.eu"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pairs(entries):
    out = {}
    for k, v in entries:
        require(k not in out, "duplicate JSON key")
        out[k] = v
    return out


def nonfinite(value):
    raise ValueError("nonfinite JSON")


def review(path: Path, activation: str, expected_sha256: str):
    require(re.fullmatch(r"EMSR[0-9]{3,6}", activation) is not None, "activation code")
    require(re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is not None, "expected SHA256")
    require(path.is_file() and path.stat().st_size <= MAX_BYTES, "bounded local metadata")
    raw = path.read_bytes()
    require(len(raw) <= MAX_BYTES and hashlib.sha256(raw).hexdigest() == expected_sha256, "exact bytes")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=nonfinite)
    require(type(doc) is dict, "JSON root object")
    res = doc.get("results")
    require(type(res) is list and len(res) == 1, "one activation")
    a = res[0]
    require(type(a) is dict and a.get("code") == activation and a.get("sensitive") is False, "public exact activation")
    aois = a.get("aois")
    require(type(aois) is list and len(aois) <= 1000, "bounded AOIs")
    ids = set()
    aoi_ids = set()
    status = Counter()
    classifications = Counter()
    for aoi in aois:
        require(type(aoi) is dict and aoi.get("activationCode") == activation, "AOI owner")
        number = aoi.get("number")
        require(type(number) is int and number >= 0 and number not in aoi_ids, "unique AOI number")
        aoi_ids.add(number)
        products = aoi.get("products")
        require(type(products) is list and len(products) <= 1000, "bounded products")
        for p in products:
            require(type(p) is dict and p.get("activationCode") == activation and type(p.get("aoiNumber")) is int and p.get("aoiNumber") == number, "product owner")
            pid = p.get("id")
            require(type(pid) is int and pid > 0 and pid not in ids, "unique product ID")
            ids.add(pid)
            v = p.get("version")
            require(type(v) is dict and type(v.get("number")) is int and v["number"] > 0, "product version")
            code = v.get("statusCode")
            require(type(code) is str and re.fullmatch(r"[A-Z]", code), "source status")
            status[code] += 1
            url = p.get("downloadPath")
            stats = p.get("stats")
            require(type(url) is str and (stats is None or type(stats) is dict), "metadata shape")
            require(number != 0 or (code != "F" and not url), "AOI zero is held only")
            if url:
                u = urlsplit(url)
                # Validate a public locator but do not return it or fetch it.
                pattern = rf"/backend/{activation}/AOI{number:02d}/[A-Z0-9_]+/{activation}_AOI{number:02d}_[A-Z0-9_]+_v{v['number']}\.zip"
                require(u.scheme == "https" and u.netloc == HOST and not u.query and not u.fragment and re.fullmatch(pattern, u.path), "unexpected product locator")
            if code == "F" and url and stats:
                classifications["reported_final_zip_and_stats"] += 1
            elif code == "F":
                classifications["final_but_incomplete_metadata"] += 1
            else:
                classifications["not_final_held_metadata"] += 1
    return {
        "schema": "CEMS_PUBLIC_ACTIVATION_AVAILABILITY_V0",
        "activation": activation, "response_sha256": expected_sha256,
        "response_bytes": len(raw), "aoi_count": len(aoi_ids), "product_roles": len(ids),
        "provider_status_counts": dict(sorted(status.items())),
        "availability_counts": dict(sorted(classifications.items())),
        "original_asset_verified": False, "acquisition_authorized": False,
        "scientific_model_admission": False, "actual_loss": None,
        "scope": "Offline supplied metadata only; a final link is not verified asset bytes. Held/absent products do not mean zero damage.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("activation")
    parser.add_argument("sha256")
    args = parser.parse_args()
    print(json.dumps(review(args.metadata, args.activation, args.sha256), sort_keys=True, indent=2))
