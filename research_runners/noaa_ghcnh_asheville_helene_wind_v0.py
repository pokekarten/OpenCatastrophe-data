# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay observed wind reports for a single airport and UTC day, offline."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

SIZE = 13_806_102
SHA256 = "91be68e08da9329a02bdf348d7464a34bc6fb86ec07e0e9bbe30da6a5d1e9b78"
STATION = "USW00003812"
DAY = "2024-09-27"
SITE = ("35.4317", "-82.5378", "645.6")
SUFFIXES = ("", "_Measurement_Code", "_Quality_Code", "_Report_Type",
            "_Source_Code", "_Source_Station_ID")
FIELDS = ("wind_speed", "wind_gust")
GOOD = {"223": ("1", "ICAO-KAVL", ("FM12",)),
        "343": ("5", "723150-03812", ("FM15", "FM16"))}


def summarize(lines):
    reader = csv.DictReader(lines, delimiter="|")
    header = reader.fieldnames or []
    required = {"STATION", "DATE", "Year", "Month", "Day", "Hour", "Minute",
                "LATITUDE", "LONGITUDE", "ELEVATION"}
    required.update(field + suffix for field in FIELDS for suffix in SUFFIXES)
    if len(set(header)) != len(header) or not required.issubset(header):
        raise ValueError("unexpected GHCNh header")
    counts = {field: Counter() for field in FIELDS}
    peaks = {}
    seen = set()
    for row in reader:
        if None in row or None in row.values() or row["STATION"] != STATION:
            raise ValueError("unexpected row or station")
        stamp = row["DATE"]
        if not stamp.startswith(DAY):
            continue
        parsed = datetime.fromisoformat(stamp)
        time_parts = tuple(int(row[key]) for key in ("Year", "Month", "Day", "Hour", "Minute"))
        if (stamp != parsed.isoformat() or parsed.tzinfo is not None or parsed.second
                or time_parts != (parsed.year, parsed.month, parsed.day, parsed.hour, parsed.minute)
                or stamp in seen
                or tuple(row[k] for k in ("LATITUDE", "LONGITUDE", "ELEVATION")) != SITE):
            raise ValueError("inconsistent time, duplicate report, or station location")
        seen.add(stamp)
        for field in FIELDS:
            value, measurement, quality, report, source, source_station = (
                row[field + suffix] for suffix in SUFFIXES
            )
            if not value:
                counts[field]["blank"] += 1
                continue
            number = Decimal(value)
            if (not number.is_finite() or number < 0 or source not in GOOD
                    or (quality, source_station) != GOOD[source][:2] or report not in GOOD[source][2]):
                raise ValueError(f"unqualified {field} at {stamp}")
            if field == "wind_gust" and (source != "343" or measurement):
                raise ValueError("unexpected gust lineage or measurement code")
            counts[field][f"{source}/{quality}/{report}"] += 1
            if (field not in peaks or number > Decimal(peaks[field]["m_s"])
                    or (number == Decimal(peaks[field]["m_s"]) and stamp + "Z" < peaks[field]["utc"])):
                peaks[field] = {"m_s": value, "utc": stamp + "Z", "report_type": report,
                                "measurement_code": measurement or None, "legacy_quality": quality,
                                "source_code": source, "source_station": source_station}
    if not seen or set(peaks) != set(FIELDS):
        raise ValueError("missing target-day reports")
    hours = {s[11:13] for s in seen}
    return {"station": STATION, "day_utc": DAY, "report_count": len(seen),
            "report_hours_utc": len(hours), "first_report_utc": min(seen) + "Z",
            "last_report_utc": max(seen) + "Z", "counts": counts, "peaks": peaks}


def replay(path):
    with path.open("rb") as source:
        original = source.read(SIZE + 1)
    if len(original) != SIZE or hashlib.sha256(original).hexdigest() != SHA256:
        raise ValueError("original PSV size/SHA-256 mismatch")
    return summarize(original.decode("utf-8").splitlines())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_psv", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.original_psv), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
