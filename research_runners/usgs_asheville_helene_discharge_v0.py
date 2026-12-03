# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline, single-gauge reference for the reviewed USGS Helene discharge window."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

SITE = "USGS-03451500"
CONTINUOUS_SERIES = "0391631f76db445d95ea1e148f085ee2"
ANNUAL_PEAK_SERIES = "5c6c08def408492090435e92448ece7f"
START = datetime(2024, 9, 27, 18, tzinfo=timezone.utc)
GRID = tuple(START + timedelta(minutes=15 * i) for i in range(33))
PEAK_TIME = datetime(2024, 9, 27, 21, 38, tzinfo=timezone.utc)
PEAK_CFS = 113_000
FT3_TO_M3 = Decimal("0.028316846592")
CONTINUOUS_CAP, PEAK_CAP = 32_768, 8_192
DATA_SHA = "454a0ce97c6aaefee604d1a910d7f5862f3abfcf01bcd4612024c8859dad2889"


def object_without_duplicate_keys(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key {key}")
        out[key] = value
    return out


def features(raw, count, byte_cap):
    if len(raw) > byte_cap:
        raise ValueError("unreviewed response size")
    d = json.loads(raw, object_pairs_hook=object_without_duplicate_keys)
    if (not isinstance(d, dict) or d.get("type") != "FeatureCollection"
            or type(d.get("numberReturned")) is not int or d["numberReturned"] != count
            or not isinstance(d.get("features"), list) or len(d["features"]) != count
            or ("numberMatched" in d and (type(d["numberMatched"]) is not int
                                            or d["numberMatched"] != count))
            or not isinstance(d.get("links"), list)
            or any(not isinstance(link, dict) or link.get("rel") == "next" for link in d["links"])):
        raise ValueError("incomplete or unexpected USGS collection")
    for f in d["features"]:
        if not isinstance(f, dict) or f.get("type") != "Feature" or not isinstance(f.get("properties"), dict):
            raise ValueError("unexpected USGS feature")
        p = f["properties"]
        if (p.get("monitoring_location_id"), p.get("parameter_code"), p.get("unit_of_measure")) != (
                SITE, "00060", "ft^3/s"):
            raise ValueError("USGS site, parameter or units mismatch")
        if not isinstance(p.get("value"), str) or not re.fullmatch(r"[0-9]{1,6}", p["value"]):
            raise ValueError("expected literal nonnegative integer ft³/s in this sample")
        yield p


def parse(continuous, annual):
    records = {}
    for p in features(continuous, 34, CONTINUOUS_CAP):
        if (p.get("time_series_id"), p.get("statistic_id"), p.get("approval_status")) != (
                CONTINUOUS_SERIES, "00011", "Approved") or "qualifier" not in p or p["qualifier"] is not None:
            raise ValueError("reviewed unqualified approved USGS instantaneous series required")
        if not isinstance(p.get("time"), str) or not p["time"].endswith(("+00:00", "Z")):
            raise ValueError("missing explicit UTC observation time")
        t = datetime.fromisoformat(p["time"])
        if t.utcoffset() != timedelta(0) or t not in (*GRID, PEAK_TIME) or t in records:
            raise ValueError("UTC timestamps must match the exact unique expected times")
        records[t] = int(p["value"])
    if set(records) != set(GRID) | {PEAK_TIME}:
        raise ValueError("missing expected grid or event peak")
    p, = features(annual, 1, PEAK_CAP)
    if (p.get("time_series_id"), p.get("water_year"), p.get("time"), p.get("time_of_day"),
            p.get("qualifier"), int(p["value"])) != (
            ANNUAL_PEAK_SERIES, 2024, "2024-09-27", "21:38:00+00:00", ["EVENT"], PEAK_CFS):
        raise ValueError("annual peak identity or time/value mismatch")
    if records[PEAK_TIME] != PEAK_CFS or max(records[t] for t in GRID) >= PEAK_CFS:
        raise ValueError("regular and separate peak series disagree")
    return records


def canonical_digest(records):
    tuples = [(t.isoformat(), records[t]) for t in sorted(records)]
    return hashlib.sha256(json.dumps(tuples, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def m3_s(value):
    return float(value * FT3_TO_M3)


def benchmark(continuous, annual, include_series=False):
    records = parse(continuous, annual)
    digest = canonical_digest(records)
    if digest != DATA_SHA:
        raise ValueError("reviewed observation revision drift; confirm the new source snapshot separately")
    grid_max = max(records[t] for t in GRID)
    result = {
        "provider": "U.S. Geological Survey",
        "monitoring_location_id": SITE,
        "parameter_code": "00060",
        "approval_status": "Approved",
        "unit": "m3/s",
        "regular_samples": len(GRID),
        "regular_step_minutes": 15,
        "grid_start": GRID[0].isoformat(),
        "grid_end": GRID[-1].isoformat(),
        "regular_grid_max_m3_s": m3_s(grid_max),
        "off_grid_annual_peak": {"time": PEAK_TIME.isoformat(), "discharge_m3_s": m3_s(PEAK_CFS)},
        "canonical_values_sha256": digest,
        "original_response_sha256": [hashlib.sha256(raw).hexdigest() for raw in (continuous, annual)],
        "point_discharge_observation_only": True,
        "model_comparison_executed": False,
        "model_admission": False,
    }
    if include_series:
        result["regular_series"] = [[t.isoformat(), m3_s(records[t])] for t in GRID]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--continuous", required=True, type=Path)
    parser.add_argument("--annual-peak", required=True, type=Path)
    parser.add_argument("--include-regular-series", action="store_true")
    args = parser.parse_args()
    try:
        with args.continuous.open("rb") as values, args.annual_peak.open("rb") as peak:
            result = benchmark(values.read(CONTINUOUS_CAP + 1), peak.read(PEAK_CAP + 1),
                               args.include_regular_series)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
