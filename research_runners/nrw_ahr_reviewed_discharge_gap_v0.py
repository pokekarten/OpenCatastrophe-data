# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of one pinned LANUK Ahr discharge archive; no gap filling."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

ARCHIVE_SIZE = 582302
ARCHIVE_SHA256 = "019059d6be7cda032bc313fc181b80786b5e65d6e102b1f664c55a3ae0ef4bb9"
MEMBER = "2718193000100_Ahrhuette-Neuhof_2020-2025_Abfluss_m3s.csv"
MEMBER_SIZE = 8317720
MEMBER_SHA256 = "108210906492526f75eafb614ff8d722f6f28c69532f1beb0fd8a6e6619b5397"
HEADER = ["station_name", "station_no", "dateTime", "value[m³/s]"]
STATION = ["Ahrhütte-Neuhof", "2718193000100"]
START = datetime(2021, 7, 14, tzinfo=timezone.utc)
END = datetime(2021, 7, 17, tzinfo=timezone.utc)


def timestamp(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+01:00", value):
        raise ValueError("unexpected source timestamp format or explicit offset")
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() != timedelta(hours=1):
        raise ValueError("unexpected source offset")
    return parsed.astimezone(timezone.utc)


def inspect_csv(body):
    reader = csv.reader(io.StringIO(body.decode("utf-8"), newline=""), delimiter=";", strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("unexpected discharge header")
    previous = None
    nearest_before = nearest_after = None
    last_finite_before = first_finite_after = None
    total = missing = event_rows = event_finite = 0
    for row in reader:
        if len(row) != 4 or row[:2] != STATION:
            raise ValueError("unexpected row schema or station")
        at = timestamp(row[2])
        if previous is not None and at <= previous:
            raise ValueError("timestamps must strictly increase")
        previous = at
        value = row[3]
        available = value != "NA"
        if available and (
            not re.fullmatch(r"\d+(?:\.\d+)?", value) or not Decimal(value).is_finite()
        ):
            raise ValueError("invalid discharge")
        total += 1
        missing += not available
        observed = {"at_utc": at.isoformat(), "value_m3_s": value if available else None}
        if at < START:
            nearest_before = observed
            if available:
                last_finite_before = observed
        elif at >= END:
            if nearest_after is None:
                nearest_after = observed
            if available and first_finite_after is None:
                first_finite_after = observed
        else:
            event_rows += 1
            event_finite += available
    if not last_finite_before or not first_finite_after:
        raise ValueError("event requires finite controls before and after the window")
    return {
        "station_id": STATION[1],
        "total_rows": total,
        "explicit_na_rows": missing,
        "event_window_utc": [START.isoformat(), END.isoformat()],
        "event_window_end_exclusive": True,
        "event_rows": event_rows,
        "event_finite_rows": event_finite,
        "nearest_row_before": nearest_before,
        "nearest_row_after": nearest_after,
        "last_finite_before": last_finite_before,
        "first_finite_after": first_finite_after,
        "eligible_as_july_2021_event_holdout": False,
        "interpolation_performed": False,
        "model_input_approved": False,
    }


def inspect_archive(path):
    with path.open("rb") as stream:
        raw = stream.read(ARCHIVE_SIZE + 1)
    if len(raw) != ARCHIVE_SIZE or hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("original archive identity mismatch")
    with ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if len(members) != 1 or members[0].filename != MEMBER or members[0].file_size != MEMBER_SIZE:
            raise ValueError("unexpected archive member or size")
        with archive.open(members[0]) as stream:
            body = stream.read(MEMBER_SIZE + 1)
    if len(body) != MEMBER_SIZE or hashlib.sha256(body).hexdigest() != MEMBER_SHA256:
        raise ValueError("original discharge CSV identity mismatch")
    summary = inspect_csv(body)
    if summary["total_rows"] != 132275 or summary["explicit_na_rows"] != 34 or summary["event_rows"]:
        raise ValueError("pinned event evidence no longer matches")
    return {**summary, "archive_sha256": ARCHIVE_SHA256, "member_sha256": MEMBER_SHA256}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="exact LANUK ZIP downloaded outside Git")
    args = parser.parse_args()
    print(json.dumps(inspect_archive(args.archive), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
