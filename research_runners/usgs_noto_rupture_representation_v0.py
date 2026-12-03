# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay pinned Noto rupture products; compare model encodings, not ground truth."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

EVENT = "us6000m0xl"
TIME = "2024-01-01T07:10:09"
FSP_SIZE = 32984
FSP_SHA256 = "ec42d6941c8c134b9f1db8171dfc85dd04c835bf0986a0275c27fc33b7ff553d"
RUPTURE_SIZE = 759
RUPTURE_SHA256 = "ae6b67d5e758bfd9fab0642b723949a07e3a0a126429f67744a375d824ee2ebb"
FSP_URL = "https://earthquake.usgs.gov/product/finite-fault/us6000m0xl_1/us/1704922177476/complete_inversion.fsp"
RUPTURE_URL = "https://earthquake.usgs.gov/product/shakemap/us6000m0xl/us/1710009202676/download/rupture.json"


def patches(text):
    if (f"% EventTAG: {TIME}" not in text or "% LAT LON X==EW Y==NS Z SLIP RAKE TRUP RISE SF_MOMENT" not in text
            or not re.search(r"Nx = 35\s+Nz = 9", text)
            or not re.search(r"Nsg = 1\b", text) or not re.search(r"Nsbfs = 315 subfaults", text)):
        raise ValueError("unexpected finite-fault product schema/event")
    body = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("%"):
            continue
        row = tuple(Decimal(s) for s in line.split())
        if len(row) != 10 or any(not v.is_finite() for v in row):
            raise ValueError("invalid subfault row")
        lat, lon, _, _, depth, slip, _, start, rise, moment = row
        if not (0 < lat < 90 and 0 < lon < 180 and min(depth, slip, start, rise, moment) >= 0):
            raise ValueError("invalid Noto subfault coordinates or values")
        body.append(row)
    if len(body) != 315 or len({r[:2] for r in body}) != 315 or len({r[4] for r in body}) != 9:
        raise ValueError("subfault count, positions or depth rows differ")
    return body


def outline(document):
    props = document.get("metadata", {})
    if (document.get("type") != "FeatureCollection" or props.get("id") != EVENT
            or props.get("time") != TIME + ".000000Z" or props.get("mag") != Decimal("7.5")):
        raise ValueError("unexpected ShakeMap event identity")
    (feature,) = document["features"]
    g = feature["geometry"]
    if g.get("type") != "MultiPolygon":
        raise ValueError("unexpected ShakeMap geometry type")
    ((ring,),) = g["coordinates"]
    if (len(ring) != 5 or ring[0] != ring[-1]
            or len({tuple(p[:2]) for p in ring[:-1]}) != 4):
        raise ValueError("nonclosed or degenerate ShakeMap quadrilateral")
    for p in ring:
        if len(p) != 3 or not (0 < p[0] < 180 and 0 < p[1] < 90 and p[2] >= 0):
            raise ValueError("invalid ShakeMap lon, lat or positive-down depth")
    return ring


def ring_contains(lon, lat, ring):
    """Boundary-inclusive lon/lat centre count only, not a rupture distance."""
    inside = False
    for (x1, y1, _), (x2, y2, _) in zip(ring, ring[1:]):
        if ((lon - x1) * (y2 - y1) == (lat - y1) * (x2 - x1)
                and min(x1, x2) <= lon <= max(x1, x2)
                and min(y1, y2) <= lat <= max(y1, y2)):
            return True
        if (y1 > lat) != (y2 > lat) and lon < x1 + (x2 - x1) * (lat - y1) / (y2 - y1):
            inside = not inside
    return inside


def replay(fsp, shake):
    for raw, size, sha in ((fsp, FSP_SIZE, FSP_SHA256), (shake, RUPTURE_SIZE, RUPTURE_SHA256)):
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError("pinned USGS product bytes mismatch")
    rows = patches(fsp.decode("ascii"))
    ring = outline(json.loads(shake, parse_float=Decimal))
    inside = [r for r in rows if ring_contains(r[1], r[0], ring)]
    moment = sum(r[9] for r in rows)
    partial = sum(r[9] for r in inside)
    return {
        "event": EVENT, "fsp_sha256": FSP_SHA256, "shakemap_rupture_sha256": RUPTURE_SHA256,
        "fsp_subfault_centres": len(rows),
        "fsp_depth_range_km": [str(min(r[4] for r in rows)), str(max(r[4] for r in rows))],
        "fsp_max_modeled_slip_m": str(max(r[5] for r in rows)),
        "shakemap_outline_vertex_depths_km": sorted({str(r[2]) for r in ring}, key=Decimal),
        "centres_inside_shakemap_lonlat_outline": len(inside),
        "centres_outside_shakemap_lonlat_outline": len(rows) - len(inside),
        "moment_nm_all_decoded_centres": str(moment),
        "moment_nm_inside_by_centre_only": str(partial),
        "moment_pct_inside_by_centre_only": str(round(100 * partial / moment, 4)),
        "observed_rupture_truth": False, "rupture_distance_calculated": False,
        "representations_interchangeable": False, "model_input_approved": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fsp", type=Path)
    parser.add_argument("rupture", type=Path)
    args = parser.parse_args()
    with args.fsp.open("rb") as f, args.rupture.open("rb") as g:
        print(json.dumps(replay(f.read(FSP_SIZE + 1), g.read(RUPTURE_SIZE + 1)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
