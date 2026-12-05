# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of a pinned Geobasis NRW West Rhine CityJSON sample."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from scripts.assess_nrw_lod2_cityjson_sample_v0 import MAX_BYTES, SampleError, assess

BBOX = (6.9590, 50.9360, 6.9610, 50.9380)
SOURCE_URL = (
    "https://ogc-api.nrw.de/3dg/v1/collections/building/items?"
    "f=cityjson&limit=5&bbox=6.9590,50.9360,6.9610,50.9380"
)
SIZE = 11286
SHA256 = "552c625652bacc4a6380d5e609d98af009e99bdb2b25972df0cbd1a7530e8c78"


def replay(raw: bytes) -> dict:
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256:
        raise SampleError("west-Rhine original size or SHA-256 differs")
    result = assess(raw, bbox=BBOX, source_url=SOURCE_URL)
    return {
        **result,
        "profile": "oc-nrw-lod2-west-rhine-original-receipt-v0",
        "spatial_check": "root-associated geometry envelope intersects request bbox",
        "direct_footprint_intersection_verified": False,
        "event_year_exposure_verified": False,
        "live_http_verified": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="exact source CityJSON file kept outside Git")
    path = parser.parse_args(argv).original
    try:
        with path.open("rb") as stream:
            receipt = replay(stream.read(MAX_BYTES + 1))
    except (OSError, SampleError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
