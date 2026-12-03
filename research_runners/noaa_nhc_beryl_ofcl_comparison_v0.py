# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Paired Beryl NHC OFCL forecast cycles vs exact post-season synoptic fixes."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import gzip
from hashlib import sha256
from io import BytesIO, StringIO
import json
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import re

ADECK = (3196388, "3d3f2bd01eaadda68813903063887c35438be43ddef5cad5a75fd2f508721abb", 27639874)
BDECK = (2252, "04a31372b01b3284311d5b48d52c2d759c60018d6294e6c8a0b8edf808de6d56", 27468)
LEADS = {"2024070700": (24, 36), "2024070712": (12, 24)}
TARGETS = {"2024070800", "2024070812"}


def original(path, spec):
    size, digest, text_size = spec
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError(f"{path}: wrong pinned compressed original")
    with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
        data = stream.read(text_size + 1)
    if len(data) != text_size:
        raise ValueError("unexpected decompressed size")
    return StringIO(data.decode("ascii"))


def position(token, axes, limit):
    if not re.fullmatch(rf"[0-9]{{1,4}}[{axes}]", token):
        raise ValueError("invalid ATCF tenths-degree coordinate")
    value = int(token[:-1])
    if value > limit:
        raise ValueError("ATCF coordinate out of range")
    return value * (-1 if token[-1] in "SW" else 1)


def collect(stream, forecast):
    fixes = {}
    seen = set()
    for raw in csv.reader(stream, strict=True):
        row = tuple(s.strip() for s in raw)
        if len(row) < 6:
            raise ValueError("short ATCF row")
        if row[:2] != ("AL", "02"):
            raise ValueError("not Beryl AL022024")
        cycle, marker, tech, tau = row[2:6]
        if forecast:
            if tech != "OFCL" or cycle not in LEADS or tau not in map(str, LEADS[cycle]):
                continue
            if marker != "03":
                raise ValueError("unexpected OFCL metadata in pinned cycle")
        elif tech != "BEST" or cycle not in TARGETS or tau != "0" or marker not in ("", "00"):
            continue
        if len(row) < 13 or row[11] not in ("34", "50", "64") or row[12] != "NEQ":
            raise ValueError("unexpected selected ATCF row")
        key = (cycle, int(tau))
        rad_key = (*key, row[11])
        if rad_key in seen:
            raise ValueError("duplicate ATCF threshold row")
        seen.add(rad_key)
        lat, lon = position(row[6], "NS", 900), position(row[7], "EW", 1800)
        if not re.fullmatch(r"[0-9]{1,3}", row[8]) or not 1 <= int(row[8]) <= 300:
            raise ValueError("invalid max sustained wind")
        fix = (lat, lon, int(row[8]))
        if key in fixes and fixes[key] != fix:
            raise ValueError("inconsistent ATCF fix among thresholds")
        fixes[key] = fix
    return fixes


def distance_km(a, b):
    lat1, lon1, lat2, lon2 = (radians(v / 10) for v in (*a[:2], *b[:2]))
    v = sin((lat1 - lat2)/2)**2 + cos(lat1)*cos(lat2)*sin((lon1 - lon2)/2)**2
    return 6371.0088 * 2 * asin(sqrt(min(1, v)))


def valid_time(cycle, tau):
    dt = datetime.strptime(cycle, "%Y%m%d%H").replace(tzinfo=timezone.utc)
    return (dt + timedelta(hours=tau)).strftime("%Y%m%d%H")


def compare(forecasts, best):
    if set(forecasts) != {(c, t) for c, leads in LEADS.items() for t in leads}:
        raise ValueError("missing exact OFCL forecast cycle/lead")
    if set(best) != {(target, 0) for target in TARGETS}:
        raise ValueError("missing exact synoptic BEST fix; interpolation forbidden")
    result = []
    for (cycle, tau), f in sorted(forecasts.items()):
        valid = valid_time(cycle, tau)
        b = best[(valid, 0)]
        result.append({
            "cycle_utc": cycle, "tau_from_synoptic_cycle_h": tau, "valid_utc": valid,
            "forecast_lat_lon_tenths": list(f[:2]), "best_lat_lon_tenths": list(b[:2]),
            "forecast_vmax_kt": f[2], "best_vmax_kt": b[2],
            "signed_vmax_difference_kt": f[2] - b[2],
            "spherical_center_distance_km": round(distance_km(f,b), 3),
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adeck")
    parser.add_argument("bdeck")
    args = parser.parse_args()
    pairs = compare(collect(original(args.adeck, ADECK), True),
                    collect(original(args.bdeck, BDECK), False))
    print(json.dumps({"storm": "AL022024", "pairs": pairs, "model_admission": False,
                      "benchmark": "same_provider_post_season_not_independent"}, indent=2))


if __name__ == "__main__":
    main()
