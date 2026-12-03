# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay two pinned PFDS products as a point rainfall-frequency reference."""
import argparse
import ast
import csv
import hashlib
import json
import re
from itertools import pairwise
from pathlib import Path

CSV_PIN = (1286, "bb4ec8c1ae100e34bfcbd2611eaee6fec39b49d4b4f21ec23dc9964481ff7190")
TABLE_PIN = (3879, "d9546cc0231ec6cf448cf3ad8658883c69ce659af3afcb421de246b9deda95d7")
LAT_LON = ("35.4317", "-82.5378")
AEP_DENOMINATORS = (2, 5, 10, 25, 50, 100, 200, 500, 1000)
DURATIONS = (
    ("5-min", 5), ("10-min", 10), ("15-min", 15), ("30-min", 30), ("60-min", 60),
    ("2-hr", 120), ("3-hr", 180), ("6-hr", 360), ("12-hr", 720), ("24-hr", 1440),
    ("2-day", 2880), ("3-day", 4320), ("4-day", 5760), ("7-day", 10080),
    ("10-day", 14400), ("20-day", 28800), ("30-day", 43200), ("45-day", 64800),
    ("60-day", 86400),
)


def _read_pinned(path, pin):
    size, sha = pin
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"source size/SHA-256 mismatch: {path.name}")
    return data.decode("ascii")


def _matrix(rows):
    if (type(rows) is not list or len(rows) != len(DURATIONS)
            or any(type(row) is not list or len(row) != len(AEP_DENOMINATORS) for row in rows)):
        raise ValueError("unexpected frequency grid shape")
    result = []
    for row in rows:
        if any(type(s) is not str or re.fullmatch(r"[1-9][0-9]{0,3}", s) is None for s in row):
            raise ValueError("nonpositive or invalid rainfall depth")
        result.append(tuple(map(int, row)))
    if any(b < a for row in result for a, b in pairwise(row)):
        raise ValueError("depth decreases toward rarer AEPs")
    if any(b < a for column in zip(*result, strict=True) for a, b in pairwise(column)):
        raise ValueError("depth decreases with duration")
    return tuple(result)


def _csv_quantiles(text):
    lines = text.splitlines()
    if (lines[:5] != ["Point precipitation frequency estimates (millimeters)",
                      "NOAA Atlas 14 Volume 2 Version 3", "Data type: Precipitation depth",
                      "Time series type: Annual maximum", "Project area: Ohio River Basin"]
            or lines[7:9] != [f"Latitude: {LAT_LON[0]} Degree", f"Longitude: {LAT_LON[1]} Degree"]):
        raise ValueError("CSV product or point differs")
    markers = [i for i, line in enumerate(lines) if line == "PRECIPITATION FREQUENCY ESTIMATES"]
    if len(markers) != 1:
        raise ValueError("expected one PF table")
    start = markers[0] + 1
    grid = [[field.strip() for field in row] for row in csv.reader(lines[start:start + 20])]
    if not grid or grid[0] != ["by duration for AEP:", *(f"'1/{n}" for n in AEP_DENOMINATORS)]:
        raise ValueError("unexpected AEP header")
    if [row[0].removesuffix(":") for row in grid[1:] if row] != [d for d, _ in DURATIONS]:
        raise ValueError("unexpected durations")
    return _matrix([row[1:] for row in grid[1:]])


def _provider_tables(text):
    ident = {"result": "values", "lat": LAT_LON[0], "lon": LAT_LON[1],
             "type": "pf", "ser": "ams", "datatype": "depth", "unit": "metric",
             "volume": "2", "version": "3", "file": "orb_ams.h5"}
    for key, value in ident.items():
        labels = re.findall(rf"^{key} = '([^'\n]*)';$", text, re.M)
        if labels != [value]:
            raise ValueError(f"frequency response identity differs: {key}")
    matrices = []
    for key in ("quantiles", "lower", "upper"):
        fields = re.findall(rf"^{key} = (\[[\[\]0-9', ]+\]);$", text, re.M)
        if len(fields) != 1:
            raise ValueError(f"missing or malformed literal table: {key}")
        matrices.append(_matrix(ast.literal_eval(fields[0])))
    return matrices


def build_reference(csv_text, table_text):
    """Make checked discrete duration/AEP keys; never interpolate or extrapolate."""
    csv_values = _csv_quantiles(csv_text)
    quantiles, low, high = _provider_tables(table_text)
    if csv_values != quantiles:
        raise ValueError("CSV and tabular quantiles disagree")
    reference = {}
    for i, (_, minutes) in enumerate(DURATIONS):
        for j, denom in enumerate(AEP_DENOMINATORS):
            ci = (low[i][j], quantiles[i][j], high[i][j])
            if not ci[0] <= ci[1] <= ci[2]:
                raise ValueError("90% confidence bounds do not contain estimate")
            reference[(minutes, denom)] = ci
    return reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_csv", type=Path)
    parser.add_argument("original_table", type=Path)
    args = parser.parse_args()
    reference = build_reference(_read_pinned(args.original_csv, CSV_PIN),
                                _read_pinned(args.original_table, TABLE_PIN))
    print(json.dumps({"product": "NOAA Atlas 14 Volume 2 Version 3 AMS point precipitation depth",
                      "latitude_longitude_degrees": LAT_LON, "depth_unit": "mm",
                      "confidence_interval_level": "90%", "model_admission": False,
                      "reference": [
                          {"duration_minutes": m, "annual_exceedance_probability": f"1/{d}",
                           "estimate_mm": q, "lower_mm": lo, "upper_mm": hi}
                          for (m, d), (lo, q, hi) in reference.items()
                      ]}, indent=2))


if __name__ == "__main__":
    main()
