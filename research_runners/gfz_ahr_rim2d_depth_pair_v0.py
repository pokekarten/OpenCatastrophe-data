# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline comparison of two exact GFZ simulated July 2021 maximum-depth rasters."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

SIZE = 6324743
ARCHIVE_SHA256 = "b4c59ee84446ac71b68d96c29e6c87670b783fbb45ccdd29a112a47757dc689b"
PREFIX = "results/Altenahr-Sinzig_fluvial_flood2021_"
SAMPLES = {
    "forecast": "5fccd8085204044cd7a68d33881aba9158dc203d8698fdd2ae62c82d3030b3cd",
    "corrected_forecast": "a7c565c9b365d7645858481460b32d4a24a4f1eb771b5a8153ab05410825561f",
}
MEMBER_SIZE = 14121831
GRID = (2092, 675, 32357390.0, 5596180.0, 10.0, -9999.0)
KEYS = (b"ncols", b"nrows", b"xllcorner", b"yllcorner", b"cellsize", b"nodata_value")


def header(stream):
    values = []
    for key in KEYS:
        fields = stream.readline(256).split()
        if len(fields) != 2 or fields[0].lower() != key:
            raise ValueError("unexpected ASCII raster header")
        values.append(float(fields[1]))
    cols, rows, x, y, cell, nodata = values
    if not (all(math.isfinite(v) for v in values)
            and cols.is_integer() and rows.is_integer()
            and 0 < cols * rows <= 2_000_000 and 0 < cols <= 4096 and 0 < rows <= 4096
            and cell > 0 and nodata < 0):
        raise ValueError("invalid or unbounded raster grid")
    return int(cols), int(rows), x, y, cell, nodata


def compare(forecast, corrected, expected_grid=GRID):
    streams = io.BytesIO(forecast), io.BytesIO(corrected)
    left, right = (header(s) for s in streams)
    if left != right or left != expected_grid:
        raise ValueError("scenario grids are not the same declared grid")
    cols, rows, _, _, cell, nodata = left
    footprint = {name: {s: 0 for s in ("forecast", "corrected_forecast", "both")}
                 for name in (">0", ">=0.10", ">=0.30")}
    nodata_count = [0, 0]
    maxima = [0.0, 0.0]
    common = 0
    for _ in range(rows):
        pair = [s.readline(128 * cols + 1).split() for s in streams]
        if any(len(line) != cols for line in pair):
            raise ValueError("wrong number of raster cells")
        for a, b in zip(*pair):
            x, y = float(a), float(b)
            for i, v in enumerate((x, y)):
                if not math.isfinite(v) or (v != nodata and v < 0):
                    raise ValueError("invalid depth cell")
                if v == nodata:
                    nodata_count[i] += 1
                else:
                    maxima[i] = max(maxima[i], v)
            if x == nodata or y == nodata:
                continue
            common += 1
            for key, px, py in ((">0", x > 0, y > 0),
                                (">=0.10", x >= .10, y >= .10),
                                (">=0.30", x >= .30, y >= .30)):
                footprint[key]["forecast"] += px
                footprint[key]["corrected_forecast"] += py
                footprint[key]["both"] += px and py
    if any(s.read(1) for s in streams):
        raise ValueError("trailing raster content")
    return {
        "grid_xy_cell_count": [cols, rows],
        "cell_area_m2": cell * cell,
        "valid_in_both_grid_cells": common,
        "nodata_cells_by_scenario": dict(zip(SAMPLES, nodata_count)),
        "global_maximum_model_depth_m_by_scenario": dict(zip(SAMPLES, maxima)),
        "wet_cells_by_threshold_m_on_common_raster_support": footprint,
        "observed_coverage_mask_supplied": False,
        "observed_accuracy_scored": False,
        "independent_validation_claimed": False,
        "model_input_approved": False,
    }


def audit(raw):
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("pinned GFZ archive mismatch")
    with ZipFile(io.BytesIO(raw)) as zf:
        if len(zf.infolist()) != 15 or len(set(zf.namelist())) != 15:
            raise ValueError("unexpected archive directory")
        rasters = []
        for source, digest in SAMPLES.items():
            name = PREFIX + source + "_water_depth_max.asc"
            if zf.getinfo(name).file_size != MEMBER_SIZE:
                raise ValueError("unexpected selected raster size")
            data = zf.read(name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("pinned selected raster mismatch")
            rasters.append(data)
    return {
        **compare(*rasters),
        "data_doi": "10.5880/GFZ.4.4.2021.005",
        "event_year": 2021,
        "epsg_as_declared_in_provider_documentation": 4647,
        "output_grid_has_crs_sidecar": False,
        "archive_sha256": ARCHIVE_SHA256,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as f:
        print(json.dumps(audit(f.read(SIZE + 1)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
