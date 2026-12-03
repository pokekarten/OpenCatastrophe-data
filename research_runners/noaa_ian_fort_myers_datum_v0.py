# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of two complete UTC days at NOAA CO-OPS Fort Myers."""

import argparse
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlencode

STATION = {"id": "8725520", "name": "Fort Myers", "lat": "26.6478", "lon": "-81.8711"}
DAYS = ("20220928", "20220929")
ROLES = ("MHHW", "NAVD", "pred")
API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
ORIGINALS = {
    ("20220928", "MHHW"): (18226, "1de16df0e13e83b7517d0ebd0bfbf8e185d829dc5fefccc0805591211773bb99"),
    ("20220928", "NAVD"): (18208, "571add308a28c1cee1fa03fae7848b18bbbbb5e1d9e8d1db95e3d20a2ff212ca"),
    ("20220928", "pred"): (9294, "a47f324006adf9630440535338d4511bbc42019781f24326a8c6115e9f44dae5"),
    ("20220929", "MHHW"): (18047, "dbfb1eb33569671d60936a9972de538db225eaa3308250716ef2aac6ccea0e95"),
    ("20220929", "NAVD"): (18044, "3aefacd560c9ec5f812d79ea1194cfbc22731ec05b890b9c9dc31ebc3c7adf34"),
    ("20220929", "pred"): (9311, "7a81602fc01bbeb7d50c21239452d72aa4c5eb37ff8cc087beebcc9fb6d64cb5"),
}


def original_url(day, role):
    if (day, role) not in ORIGINALS:
        raise ValueError("outside fixed replay scope")
    query = dict(begin_date=day, end_date=day, station=STATION["id"])
    query["product"] = "predictions" if role == "pred" else "water_level"
    if role == "pred":
        query["interval"] = "6"
    query.update(datum="MHHW" if role == "pred" else role, time_zone="gmt",
                 units="english", format="json", application="OpenCatastrophe")
    return API + "?" + urlencode(query)


def decimal_ft(value):
    if not isinstance(value, str) or re.fullmatch(r"-?\d+\.\d{1,3}", value, re.ASCII) is None:
        raise ValueError("expected finite NOAA feet with up to three decimals")
    return Decimal(value)


def parse_day(payload, day, role):
    if (day, role) not in ORIGINALS:
        raise ValueError("outside fixed replay scope")
    observed = role != "pred"
    top = {"metadata", "data"} if observed else {"predictions"}
    if not isinstance(payload, dict) or set(payload) != top:
        raise ValueError("unexpected NOAA response envelope")
    if observed and payload["metadata"] != STATION:
        raise ValueError("station identity or coordinates changed")
    rows = payload["data" if observed else "predictions"]
    if not isinstance(rows, list) or len(rows) != 240:
        raise ValueError("one UTC day must have 240 positions")
    start = datetime.strptime(day, "%Y%m%d")
    expected = {"t", "v", "s", "f", "q"} if observed else {"t", "v"}
    values = {}
    for i, record in enumerate(rows):
        stamp = (start + timedelta(minutes=6*i)).strftime("%Y-%m-%d %H:%M")
        if not isinstance(record, dict) or set(record) != expected or record["t"] != stamp:
            raise ValueError("incomplete or misaligned 6-minute UTC grid")
        if observed and (record["q"] != "v" or record["f"] != "0,0,0,0"):
            raise ValueError("non-verified or flagged water-level observation")
        if observed and decimal_ft(record["s"]) < 0:
            raise ValueError("negative provider standard deviation")
        values[stamp] = decimal_ft(record["v"])
    return values


def compare(mhhw, navd, predictions):
    if not mhhw or mhhw.keys() != navd.keys() or mhhw.keys() != predictions.keys():
        raise ValueError("both datums and predictions must share each observation timestamp")
    offsets = {navd[t] - value for t, value in mhhw.items()}
    if not offsets <= {Decimal("0.272"), Decimal("0.273")}:
        raise ValueError("offset does not match the two accepted original rounding values")
    residual = {t: v - predictions[t] for t, v in mhhw.items()}
    def peak(values):
        t = min(values, key=lambda stamp: (-values[stamp], stamp))
        return {"utc": t + "Z", "ft": format(values[t], ".3f"),
                "m": str(values[t] * Decimal("0.3048"))}
    return {
        "station": STATION,
        "matched_rows": len(mhhw),
        "observed_mhhw_max": peak(mhhw),
        "observed_navd88_max": peak(navd),
        "observed_minus_mhhw_tide_max": peak(residual),
        "navd88_minus_mhhw_ft_counts": {
            str(offset): sum(navd[t] - mhhw[t] == offset for t in mhhw)
            for offset in sorted(offsets)
        },
        "model_input_approved": False,
    }


def replay(directory):
    series = {role: {} for role in ROLES}
    for (day, role), (size, digest) in ORIGINALS.items():
        path = directory / f"{day}-{role}.json"
        with path.open("rb") as stream:
            raw = stream.read(size + 1)
        if len(raw) != size or sha256(raw).hexdigest() != digest:
            raise ValueError(f"{day} {role}: frozen public NOAA response identity changed")
        series[role].update(parse_day(json.loads(raw), day, role))
    return compare(*(series[role] for role in ROLES))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path)
    parser.add_argument("--urls", action="store_true", help="print exact URLs but do not fetch")
    args = parser.parse_args()
    if args.urls and args.directory is None:
        result = {f"{day}-{role}.json": original_url(day, role) for day, role in ORIGINALS}
    elif args.directory is not None and not args.urls:
        result = replay(args.directory)
    else:
        parser.error("provide either a local original directory or --urls")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
