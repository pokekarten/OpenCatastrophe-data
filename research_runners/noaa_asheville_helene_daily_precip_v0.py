# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay six NCEI station-days; a daily report is not subdaily coverage."""

import argparse
import csv
from decimal import Decimal
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
from urllib.parse import urlencode

STATION = "USW00003812"
DAYS = tuple(f"2024-09-{i:02}" for i in range(24, 30))
WINDOW = DAYS[1:4]
FIELDS = ["STATION", "DATE", "PRCP", "PRCP_ATTRIBUTES"]
SIZE = 312
SHA256 = "bf071efca0d5d4bcc4d99cf8968fac02f50bcd44d0cf9eda16161fb5d7a3a898"


def source_url():
    return "https://www.ncei.noaa.gov/access/services/data/v1?" + urlencode({
        "dataset": "daily-summaries", "stations": STATION, "startDate": DAYS[0],
        "endDate": DAYS[-1], "format": "csv", "units": "metric", "dataTypes": "PRCP",
        "includeAttributes": "true",
    })


def diagnose(raw):
    rows = csv.DictReader(StringIO(raw.decode("ascii")), strict=True)
    if rows.fieldnames != FIELDS:
        raise ValueError("unexpected daily summaries schema")
    day_values = {}
    for row in rows:
        day = row["DATE"]
        if None in row or row["STATION"] != STATION or day not in DAYS or day in day_values:
            raise ValueError("unexpected station/day key or duplicate")
        value = row["PRCP"]
        if not value or not re.fullmatch(r"[0-9]+\.[0-9]", value):
            raise ValueError("expected nonnegative precipitation in tenths of mm")
        if row["PRCP_ATTRIBUTES"] != ",,W,2400":
            raise ValueError("unexpected measurement, quality, provenance or clock tag")
        day_values[day] = Decimal(value)
    if set(day_values) != set(DAYS):
        raise ValueError("incomplete set of reported dates")
    return {
        "station": STATION,
        "prcp_mm_by_reported_date": {day: str(day_values[day]) for day in DAYS},
        "event_window_reported_date_sum_mm": str(sum(day_values[d] for d in WINDOW)),
        "event_window_reported_dates": list(WINDOW),
        "source_flag": "W",
        "local_time_of_observation_as_reported": "2400",
        "subdaily_coverage_proven": False,
        "helene_only_attribution_proven": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_csv", nargs="?")
    parser.add_argument("--url", action="store_true")
    args = parser.parse_args()
    if args.url and args.original_csv is None:
        print(source_url())
        return
    if args.url or not args.original_csv:
        parser.error("provide a local CSV or --url")
    with Path(args.original_csv).open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("daily summaries response does not match the pinned original")
    print(json.dumps(diagnose(raw), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
