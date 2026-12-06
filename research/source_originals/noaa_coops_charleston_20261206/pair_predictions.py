#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Pin and pair NOAA CO-OPS Charleston historic water level and tide predictions."""
import argparse
import datetime as dt
import hashlib
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

OBS_SHA = "a8fa45bc4417feb222355506ba87d856b30989643b495354fe1eaf79cc6209b6"
PRED_SHA = "528f3ff6da19595a3c3b23ec46612d82f922f2727bb324644669bf4dda67a38e"
OBS_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240927&end_date=20240927&station=8665530&product=water_level&datum=MLLW&time_zone=gmt&units=metric&format=json"
PRED_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240927&end_date=20240927&station=8665530&product=predictions&datum=MLLW&time_zone=gmt&units=metric&interval=6&format=json"

def _reject_duplicate_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result

def pair(obs, pred, obs_sha=OBS_SHA, pred_sha=PRED_SHA):
    for raw, expected in ((obs, obs_sha), (pred, pred_sha)):
        if len(raw) > 32768 or hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("unexpected source byte identity")
    o, p = (json.loads(raw, object_pairs_hook=_reject_duplicate_keys) for raw in (obs, pred))
    if o["metadata"]["id"] != "8665530":
        raise ValueError("wrong station")
    if len(o["data"]) != 240 or len(p["predictions"]) != 240:
        raise ValueError("incomplete daily grid")
    rows = []
    for i, (a, b) in enumerate(zip(o["data"], p["predictions"])):
        t = (dt.datetime(2024, 9, 27) + dt.timedelta(minutes=6*i)).strftime("%Y-%m-%d %H:%M")
        if a["t"] != t or b["t"] != t:
            raise ValueError("timestamp mismatch or duplicate")
        if a["q"] != "v" or a["f"] != "0,0,0,0":
            raise ValueError("unverified observation")
        try:
            x, y = Decimal(a["v"]), Decimal(b["v"])
            sigma = Decimal(a["s"])
        except (InvalidOperation, KeyError, TypeError, ValueError) as exc:
            raise ValueError("invalid numeric source field") from exc
        if not all(v.is_finite() and -20 < v < 30 for v in (x, y)) or not sigma.is_finite() or sigma < 0:
            raise ValueError("invalid level")
        rows.append((t, x, y, x-y))
    peak = max(rows, key=lambda x: x[3])
    return {"source_id": "noaa.coops.water-levels", "station": "8665530", "date": "2024-09-27",
            "datum": "MLLW", "unit": "m", "timezone": "GMT", "rows": len(rows),
            "observation_sha256": obs_sha, "prediction_sha256": pred_sha,
            "minimum_residual_m": str(min(x[3] for x in rows)),
            "peak_residual": dict(zip(("t","observed_m","predicted_m","residual_m"), map(str, peak))),
            "model_input_approved": False,
            "warning": "Observed minus astronomical tide; not a direct measurement of surge, flood depth, or independent model validation."}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("observations", type=Path)
    p.add_argument("predictions", type=Path)
    a = p.parse_args()
    print(json.dumps(pair(a.observations.read_bytes(), a.predictions.read_bytes()), indent=2))
