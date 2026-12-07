# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the NOAA LCDv2 report-hour coverage, not a complete hourly rain tape."""

import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
from urllib.parse import urlencode

STATION = "USW00003812"
DAYS = ("2024-09-25", "2024-09-26", "2024-09-27")
FIELDS = ["STATION", "DATE", "REPORT_TYPE", "SOURCE", "HourlyPrecipitation"]
SIZE = 11902
SHA256 = "e3ab71eb87d0e1879e9dcedc40006574761ea5f929ab9d5f9dcf623164e6c296"


def source_url():
    return "https://www.ncei.noaa.gov/access/services/data/v1?" + urlencode({
        "dataset": "local-climatological-data-v2", "stations": STATION,
        "startDate": DAYS[0], "endDate": DAYS[-1], "format": "csv",
        "units": "metric", "dataTypes": "HourlyPrecipitation",
    })


def diagnose(raw):
    records = csv.DictReader(StringIO(raw.decode("ascii")), strict=True)
    if records.fieldnames != FIELDS:
        raise ValueError("unexpected LCDv2 column roster")
    by_day = {d: {} for d in DAYS}
    reports = Counter()
    for row in records:
        label = row["DATE"]
        kind = row["REPORT_TYPE"]
        if (None in row or row["STATION"] != STATION or label is None
                or label[:10] not in by_day or kind not in {"FM-12", "FM-15", "FM-16", "SOD"}):
            raise ValueError("unexpected LCDv2 record identity")
        when = datetime.strptime(label, "%Y-%m-%dT%H:%M:%S")
        if when.isoformat() != label:
            raise ValueError("unexpected LCDv2 clock label")
        reports[kind] += 1
        if kind != "FM-15":
            continue
        if when.hour in by_day[label[:10]]:
            raise ValueError("duplicate FM-15 report-hour")
        if row["SOURCE"] not in {"223", "343"}:
            raise ValueError("unexpected FM-15 source")
        value = row["HourlyPrecipitation"]
        if value is None or (value not in ("", "T") and not re.fullmatch(r"[0-9]+\.[0-9]", value)):
            raise ValueError("unexpected hourly precipitation token")
        by_day[label[:10]][when.hour] = value
    if not reports["FM-15"]:
        raise ValueError("no FM-15 records to qualify")
    coverage = {}
    for d, routine in by_day.items():
        numeric = [Decimal(x) for x in routine.values() if x not in ("", "T")]
        coverage[d] = {
            "reported_hour_slots": len(routine),
            "numeric_slots": len(numeric),
            "explicit_zero_slots": sum(x == 0 for x in numeric),
            "blank_slots": sum(v == "" for v in routine.values()),
            "trace_slots": sum(v == "T" for v in routine.values()),
            "unreported_hour_labels": sorted(set(range(24)) - set(routine)),
            "numeric_subtotal_mm_not_daily_reconstruction": str(sum(numeric)) if numeric else None,
        }
    return {
        "station": STATION, "report_counts": dict(sorted(reports.items())),
        "fm15_by_published_date": coverage, "converted_to_utc": False,
        "event_total_reconstructed": False, "special_reports_summed": False,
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
        raise ValueError("LCDv2 response does not match the pinned original")
    print(json.dumps(diagnose(raw), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
