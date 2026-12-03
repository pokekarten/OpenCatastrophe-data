# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay two JMA-operated strong-motion records without sharing source bytes."""

import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

PINS = {
    "42325": (636053, "f72201bbaae50a899e6783dc4fb4d4490af6407759dea3f5fd5cc1359ca3d174",
              "37.3109", "137.1473"),
    "47600": (642454, "7226d8592d0d3ca6536ae92fb10c7761ff126e955313dbaf6641f54cfc9cda33",
              "37.3912", "136.8952"),
}
HEADER = ("SAMPLING RATE= 100Hz", "UNIT  = gal(cm/s/s)",
          "INITIAL TIME = 2024 01 01 16 10 00", "NS,EW,UD")
NUMBER = re.compile(r"-?[0-9]+\.[0-9]{3}")


def analyze(raw, station, samples=30000):
    lines = raw.decode("cp932").splitlines()
    if len(lines) != 7 + samples or station not in PINS:
        raise ValueError("unexpected strong-motion station or sample count")
    _, _, lat, lon = PINS[station]
    if (re.match(rf"SITE CODE= {station}(?![0-9])", lines[0]) is None
            or lines[1].strip() != f"LAT.=   {lat}"
            or lines[2].strip() != f"LON.=  {lon}"
            or tuple(line.strip() for line in lines[3:7]) != HEADER):
        raise ValueError("unexpected station metadata, sampling clock, axes or unit")
    rows = []
    for row in csv.reader(lines[7:], strict=True):
        if len(row) != 3 or any(NUMBER.fullmatch(v) is None for v in row):
            raise ValueError("expected three finite acceleration components")
        rows.append(tuple(Decimal(value) for value in row))
    peak_component = {}
    for component, values in zip(("NS", "EW", "UD"), zip(*rows, strict=True), strict=True):
        i, v = max(enumerate(values), key=lambda k: abs(k[1]))
        peak_component[component] = {"gal": str(abs(v)), "seconds_after_start": str(Decimal(i).scaleb(-2))}
    result = {"station": station, "samples": len(rows), "sampling_hz": 100,
              "last_sample_seconds_after_start": str(Decimal(len(rows)-1).scaleb(-2)),
              "absolute_sample_peak_by_component": peak_component}
    for size, name in ((2, "horizontal_vector"), (3, "three_component_vector")):
        i, squared = max(enumerate(sum(x*x for x in row[:size]) for row in rows), key=lambda p: p[1])
        result[f"{name}_sample_peak"] = {
            "gal": str(squared.sqrt().quantize(Decimal("0.001"))),
            "seconds_after_start": str(Decimal(i).scaleb(-2)),
        }
    return result


def replay(path, station):
    size, digest, *_ = PINS[station]
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("strong-motion source bytes differ from the pin")
    return analyze(raw, station)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ushitsu_42325_csv")
    parser.add_argument("wajima_47600_csv")
    args = parser.parse_args()
    print(json.dumps({
        "recorded_event_label": "JMA 2024-01-01 Noto 16:10",
        "earlier_close_origins_separated": False,
        "independent_model_holdout_established": False,
        "rows": [replay(args.ushitsu_42325_csv, "42325"), replay(args.wajima_47600_csv, "47600")],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
