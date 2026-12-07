# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exact ShakeMap v10 grid vs prior JMA component peers; not a model score."""

import argparse
from bisect import bisect_right
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree

from research_runners.jma_noto_strong_motion_v0 import PINS

NS = "{http://earthquake.usgs.gov/eqcenter/shakemap}"
SIZE = 7559752
SHA = "c93c08868b5e79d6141bef44d141dee6c8930ef40805c24803480d046b072a81"
# Larger of the two absolute NS/EW discrete sample peaks, replayed previously
# from the locally pinned JMA originals, not the simultaneous horizontal norm.
OBSERVED_MAX_HORIZONTAL_GAL = {"42325": "325.933", "47600": "579.289"}


def parse_grid(raw, *, dimensions=(416, 324)):
    root = ElementTree.fromstring(raw)
    if (root.tag != NS + "shakemap_grid" or root.get("event_id") != "us6000m0xl"
            or root.get("shakemap_version") != "10"):
        raise ValueError("unexpected ShakeMap event or vintage")
    spec = root.find(NS + "grid_specification")
    if spec is None or tuple(int(spec.get(k)) for k in ("nlon", "nlat")) != dimensions:
        raise ValueError("unexpected grid dimensions")
    fields = sorted(root.findall(NS + "grid_field"), key=lambda f: int(f.get("index")))
    required = {f.get("name"): (i, f.get("units")) for i, f in enumerate(fields)}
    if (len(required) != len(fields) or [int(f.get("index")) for f in fields] != list(range(1, len(fields)+1))
            or required.get("LON", (None,None))[1] != "dd" or required.get("LAT", (None,None))[1] != "dd"
            or required.get("PGA", (None,None))[1] != "%g"):
        raise ValueError("unexpected ShakeMap axis or PGA units")
    table = root.findtext(NS + "grid_data")
    if not table:
        raise ValueError("missing grid data")
    ix, iy, ip = (required[name][0] for name in ("LON", "LAT", "PGA"))
    values, xs, ys = {}, set(), set()
    for line in table.strip().splitlines():
        fields_in_row = line.split()
        if len(fields_in_row) != len(fields):
            raise ValueError("unexpected grid row width")
        x, y, value = (Decimal(fields_in_row[i]) for i in (ix, iy, ip))
        if (not all(v.is_finite() for v in (x,y,value)) or (x,y) in values
                or not -180 <= x <= 180 or not -90 <= y <= 90 or value < 0):
            raise ValueError("invalid or duplicate grid node")
        values[x,y] = value
        xs.add(x)
        ys.add(y)
    if (len(xs), len(ys)) != dimensions or len(values) != dimensions[0]*dimensions[1]:
        raise ValueError("incomplete rectangular grid")
    return sorted(xs), sorted(ys), values


def bilinear(x, y, xs, ys, values):
    if not xs[0] <= x <= xs[-1] or not ys[0] <= y <= ys[-1]:
        raise ValueError("station outside grid; no extrapolation")
    i = min(len(xs)-1, bisect_right(xs, x))
    j = min(len(ys)-1, bisect_right(ys, y))
    x0, x1 = xs[i-1:i+1]
    y0, y1 = ys[j-1:j+1]
    a, b = (x-x0)/(x1-x0), (y-y0)/(y1-y0)
    return ((1-a)*(1-b)*values[x0,y0] + a*(1-b)*values[x1,y0] +
            (1-a)*b*values[x0,y1] + a*b*values[x1,y1])


def summarize(grid):
    sites = {}
    for station, (_, _, lat, lon) in PINS.items():
        mapped = bilinear(Decimal(lon), Decimal(lat), *grid)
        observed = Decimal(OBSERVED_MAX_HORIZONTAL_GAL[station]) / Decimal("9.80665")
        sites[station] = {
            "modeled_pga_pctg_bilinear": str(mapped.quantize(Decimal("0.001"))),
            "jma_larger_horizontal_component_pctg": str(observed.quantize(Decimal("0.001"))),
            "model_minus_observed_percentage_points_g": str((mapped-observed).quantize(Decimal("0.001"))),
        }
    return {"event": "us6000m0xl", "shakemap_version": 10, "sites": sites,
            "model_validation_established": False, "independent_holdout_established": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grid_xml")
    args = parser.parse_args()
    with Path(args.grid_xml).open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("ShakeMap grid differs from the exact published input")
    print(json.dumps(summarize(parse_grid(raw)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
