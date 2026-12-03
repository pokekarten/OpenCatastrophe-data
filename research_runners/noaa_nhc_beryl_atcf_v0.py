# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay NHC Beryl best-track positions and reported quadrant radii."""

import argparse
from collections import Counter
import csv
from datetime import datetime
import gzip
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re

SIZE = 2252
SHA = "04a31372b01b3284311d5b48d52c2d759c60018d6294e6c8a0b8edf808de6d56"
TEXT_SIZE = 27468
TEXT_SHA = "1a91d2c11ab92448caf50b3c91fdc7b85ea615d71937ca0d416911bf5dae7462"
LF = "2024-07-08T08:40:00Z"


def uint(token, limit):
    if re.fullmatch(r"[0-9]+", token) is None or int(token) > limit:
        raise ValueError("unexpected ATCF numeric value")
    return int(token)


def position(token, limit, axes):
    if token[-1:] not in axes:
        raise ValueError("unexpected ATCF coordinate sign")
    value = uint(token[:-1], limit)
    return value * (-1 if token[-1] in "SW" else 1)


def parse(text):
    points = {}
    counts = Counter()
    for raw in csv.reader(StringIO(text), strict=True):
        row = tuple(s.strip() for s in raw)
        if len(row) < 17 or row[:2] != ("AL", "02") or row[4:6] != ("BEST", "0"):
            raise ValueError("not Beryl AL022024 BEST tau zero")
        hour, minute = row[2:4]
        if re.fullmatch(r"2024[0-9]{6}", hour) is None or re.fullmatch(r"[0-9]{2}", minute or "00") is None:
            raise ValueError("unexpected ATCF UTC hour/minute")
        timestamp = datetime.strptime(hour + (minute or "00"), "%Y%m%d%H%M").isoformat() + "Z"
        center = (position(row[6], 900, "NS"), position(row[7], 1800, "EW"),
                  uint(row[8], 300), uint(row[9], 1100), row[10])
        rad = uint(row[11], 64)
        radii = tuple(uint(x, 1200) for x in row[13:17])
        if rad == 0:
            if row[12] or any(radii):
                raise ValueError("RAD 0 placeholder cannot carry quadrants")
            curve = None
        elif rad in (34, 50, 64) and row[12] == "NEQ":
            curve = radii
        else:
            raise ValueError("unexpected ATCF wind radius code")
        if timestamp not in points:
            points[timestamp] = (center, {})
        c, entries = points[timestamp]
        if c != center or rad in entries:
            raise ValueError("conflicting fix or duplicate threshold")
        entries[rad] = curve
        counts[rad] += 1
    for _, curves in points.values():
        if 0 in curves and len(curves) != 1:
            raise ValueError("placeholder mixed with reported radii")
        for low, high in ((34,50),(34,64),(50,64)):
            if low in curves and high in curves and any(
                a < b for a,b in zip(curves[low], curves[high], strict=True)
            ):
                raise ValueError("non-nested thresholds in Beryl original")
    return points, counts


def summarize(text):
    points, counts = parse(text)
    if LF not in points:
        raise ValueError("missing minute-resolved Texas landfall fix")
    center, radii = points[LF]
    return {
        "event": "AL022024", "best_track_fixes": len(points), "rows": sum(counts.values()),
        "first_utc": min(points), "last_utc": max(points),
        "rows_by_wind_threshold_kt_including_0_placeholder": dict(counts),
        "texas_landfall_utc": LF, "texas_landfall_center_lat_lon_degrees": [center[0]/10, center[1]/10],
        "texas_landfall_vmax_kt": center[2], "texas_landfall_pressure_mb": center[3],
        "texas_landfall_quadrant_radii_nm": {str(k): v for k,v in sorted(radii.items())},
        "quadrant_order": ["NE", "SE", "SW", "NW"],
        "track_is_reanalysis_not_forecast": True, "wind_footprint_validated": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_gz")
    args = parser.parse_args()
    with Path(args.original_gz).open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("ATCF archive does not match the pinned original")
    with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
        data = stream.read(TEXT_SIZE + 1)
    if len(data) != TEXT_SIZE or hashlib.sha256(data).hexdigest() != TEXT_SHA:
        raise ValueError("ATCF decompressed bytes do not match the pin")
    print(json.dumps(summarize(data.decode("ascii")), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
