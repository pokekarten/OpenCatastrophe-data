# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay three original USDM weekly Kern County area-statistics views."""
import argparse
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

PINS = {
    "cumulative": (1393, "6827e30b742837eb14389bb9e852356b833937151acb3341b204689e0fd69703"),
    "categorical": (1303, "a6b5cbdc65800c47268d7fe39bdec542a144cfedab3634a72015e3548246e1d3"),
    "dsci": (522, "5748d84fc16e5930b29673befaa3ae295eae1b8314e59e57f302952bde86c49a"),
}
CLASSES = ("None", "D0", "D1", "D2", "D3", "D4")
AREA_FIELDS = ("MapDate", "FIPS", "County", "State", *CLASSES,
               "ValidStart", "ValidEnd", "StatisticFormatID")
DSCI_FIELDS = ("State", "County", "FIPS", "MapDate", "DSCI")
WINDOW = date(2022, 7, 1), date(2022, 9, 30)
DATES = {date(2022, 6, 28) + timedelta(weeks=i) for i in range(14)}
CENT = Decimal(".01")


def read_pinned(path, kind):
    size, h = PINS[kind]
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or sha256(raw).hexdigest() != h:
        raise ValueError(f"{kind}: original size or SHA-256 mismatch")
    return raw.decode("ascii")


def parse(text, kind):
    reader = csv.DictReader(StringIO(text), strict=True)
    fields = DSCI_FIELDS if kind == "dsci" else AREA_FIELDS
    if tuple(reader.fieldnames or ()) != fields:
        raise ValueError(f"{kind}: schema mismatch")
    mapped = {}
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError("unbalanced CSV row")
        if (row["FIPS"], row["County"], row["State"]) != ("06029", "Kern County", "CA"):
            raise ValueError("wrong county identity")
        if not re.fullmatch(r"[0-9]{8}", row["MapDate"]):
            raise ValueError("bad map date")
        week = datetime.strptime(row["MapDate"], "%Y%m%d").date()
        if week in mapped:
            raise ValueError("duplicate map week")
        if kind == "dsci":
            token = row["DSCI"]
            if not re.fullmatch(r"(?:0|[1-9][0-9]{0,2})", token) or int(token) > 500:
                raise ValueError("bad DSCI integer")
            mapped[week] = int(token)
            continue
        if (row["ValidStart"] != week.isoformat()
                or row["ValidEnd"] != (week + timedelta(days=6)).isoformat()
                or row["StatisticFormatID"] != {"cumulative": "1", "categorical": "2"}[kind]):
            raise ValueError("wrong validity interval or representation")
        cells = tuple(row[k] for k in CLASSES)
        if any(not re.fullmatch(r"[0-9]{1,3}\.[0-9]{2}", v) for v in cells):
            raise ValueError("expected area percentages to two decimals")
        pct = tuple(Decimal(v) for v in cells)
        if any(v > 100 for v in pct):
            raise ValueError("area percent outside [0,100]")
        mapped[week] = pct
    if set(mapped) != DATES:
        raise ValueError("unexpected weekly publication roster")
    return mapped


def reconcile(c, k, dsci):
    if abs(sum(k) - 100) > 3 * CENT or abs(c[0] + c[1] - 100) > CENT:
        raise ValueError("area partition cannot be explained by rounding")
    if any(left < right for left, right in zip(c[1:], c[2:])):
        raise ValueError("cumulative thresholds must be nested")
    for start in range(6):
        expected = k[0] if start == 0 else sum(k[start:])
        if abs(c[start] - expected) > 3 * CENT:
            raise ValueError("area views disagree beyond two-decimal rounding")
    cumulative = sum(c[1:])
    categorical = sum(i*v for i, v in enumerate(k))
    # Integer index output adds at most 0.5 to the five rounded source terms.
    if abs(Decimal(dsci) - cumulative) > Decimal(".525"):
        raise ValueError("published DSCI does not reconcile to rounded percent areas")
    return cumulative, categorical


def summarize(cumulative, categorical, dsci):
    out = []
    for week in sorted(DATES):
        c, k, d = (values[week] for values in (cumulative, categorical, dsci))
        x, y = reconcile(c, k, d)
        last = week + timedelta(days=6)
        overlap = (min(last, WINDOW[1]) - max(week, WINDOW[0])).days + 1
        out.append({
            "map_date": week.isoformat(), "valid_end_inclusive": last.isoformat(),
            "days_in_requested_window": overlap,
            "d4_area_percent": str(c[-1]), "published_dsci": d,
            "cumulative_dsci_from_rounded_area": str(x),
            "categorical_dsci_from_rounded_area": str(y),
        })
    return {"fips": "06029", "weeks": out,
            "total_valid_days_in_window": sum(row["days_in_requested_window"] for row in out),
            "point_in_time_publication_verified": False, "model_admission": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for kind in PINS:
        parser.add_argument(kind)
    args = parser.parse_args()
    inputs = [parse(read_pinned(getattr(args, kind), kind), kind) for kind in PINS]
    print(json.dumps(summarize(*inputs), indent=2))


if __name__ == "__main__":
    main()
