# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay matched NOAA CO-OPS observed and predicted water levels at Matagorda."""

import argparse
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote, urlencode

STATION = "8773767"
START = "2024-07-07 18:00"
END = "2024-07-09 00:00"
PINS = {
    "water_level": (22652, "234fa84f1c08989088d7e939065c93a002e8c0d6a35052f0453f6abc90e94b2c"),
    "predictions": (11726, "bda889217e56c7a2fd6ed6c8efd59b4a037d82a4762ccf64a93c99cd95e96b05"),
}


def source_url(product):
    if product not in PINS:
        raise ValueError("fixed CO-OPS product required")
    query = {
        "begin_date": "20240707 18:00", "end_date": "20240709 00:00",
        "station": STATION, "datum": "MHHW", "time_zone": "gmt", "units": "metric",
        "format": "json", "product": product,
    }
    if product == "predictions":
        query["interval"] = "6"
    return "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?" + urlencode(query, quote_via=quote)


def values(rows, *, verified):
    result = {}
    for row in rows:
        t, v = row.get("t"), row.get("v")
        if type(t) is not str or t in result or type(v) is not str or not re.fullmatch(r"-?[0-9]+\.[0-9]{1,3}", v):
            raise ValueError("invalid or duplicate timestamp/value")
        if verified and (row.get("q") != "v" or row.get("f") != "0,0,0,0"):
            raise ValueError("unexpected water-level verification or flags")
        result[t] = Decimal(v)
    return result


def compare(observed, prediction, *, start=START, end=END):
    if set(observed) != {"metadata", "data"} or observed["metadata"].get("id") != STATION:
        raise ValueError("unexpected NOAA station or observation envelope")
    if set(prediction) != {"predictions"}:
        raise ValueError("unexpected NOAA tide prediction envelope")
    obs = values(observed["data"], verified=True)
    pred = values(prediction["predictions"], verified=False)
    first, last = (datetime.strptime(t, "%Y-%m-%d %H:%M") for t in (start, end))
    span = last-first
    step = timedelta(minutes=6)
    if span < timedelta(0) or span % step:
        raise ValueError("invalid expected grid")
    expected = [(first+i*step).strftime("%Y-%m-%d %H:%M") for i in range(span//step+1)]
    if set(expected) != obs.keys() or set(expected) != pred.keys():
        raise ValueError("incomplete or misaligned six-minute support")
    residual = {t: obs[t]-pred[t] for t in expected}
    peak_obs = max(expected, key=obs.get)
    peak_res = max(expected, key=residual.get)

    def at(t):
        return {"utc": t, "observed_m_mhhw": str(obs[t]), "astronomical_prediction_m_mhhw": str(pred[t]),
                "observed_minus_prediction_m": str(residual[t])}

    return {
        "station": STATION, "matched_verified_six_minute_samples": len(expected),
        "peak_water_level": at(peak_obs), "peak_residual": at(peak_res),
        "landfall_bracketing_samples": [at(t) for t in ("2024-07-08 08:36", "2024-07-08 08:42") if t in obs],
        "is_independent_hydrodynamic_model_validation": False,
    }


def pinned_json(path, product):
    size, sha = PINS[product]
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("CO-OPS response differs from the exact pinned original")
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observed_json", nargs="?")
    parser.add_argument("predictions_json", nargs="?")
    parser.add_argument("--url", choices=tuple(PINS))
    args = parser.parse_args()
    if args.url and args.observed_json is None:
        print(source_url(args.url))
        return
    if args.url or not (args.observed_json and args.predictions_json):
        parser.error("provide both local JSON files or --url PRODUCT")
    print(json.dumps(compare(pinned_json(args.observed_json, "water_level"),
                             pinned_json(args.predictions_json, "predictions")),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
