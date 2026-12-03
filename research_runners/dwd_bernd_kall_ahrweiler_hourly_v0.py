# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of two original DWD hourly rain-gauge windows during Bernd."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

PIN = {
    "02497": (552006, "f45454e5c422b7def11ecacb16363aaa4928359334118d62b7806c9f80a04812",
              "produkt_rr_stunde_20040801_20251231_02497.txt", 9560714,
              "4b69f7975b0834e9adf78779995cd45c56028021d9d5fcd34bafff86c3c2f927",
              "ff868b7f85f96deb76ef46e07acdda81076b77e3165bb5a8a2503921d380bb03"),
    "03490": (531136, "631fc7ab49d86908ed445a704ee57ad656ef29d9de22029478612c38a6a19935",
              "produkt_rr_stunde_20040901_20251231_03490.txt", 9181478,
              "06aec757dc0e2a6b82b13369c3d5b75aa7193eeb6b78cd61ee01a34bfb9438ea",
              "a361ce1ce07aa7bf9f7c5765619e720f78e400b6160e32aecff99ba9a41780ff"),
}
HEADERS = ["STATIONS_ID", "MESS_DATUM", "QN_8", "R1", "RS_IND", "WRTR", "eor"]
HOUR = timedelta(hours=1)
DAY = datetime(2021, 7, 14, tzinfo=timezone.utc)
# DWD event report table 2 uses MESZ/UTC+02:00.
REPORT_END = DAY.replace(hour=20)
REPORT_48H_END = DAY.replace(hour=21)
REPORT = {6: Decimal("88.5"), 12: Decimal("111.0"), 24: Decimal("152.4"), 48: Decimal("165.7")}


def check_sha(raw, size, expected):
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("DWD original size/SHA-256 mismatch")


def read_archive(path, station):
    size, digest, member, member_size, member_digest, site_digest = PIN[station]
    with path.open("rb") as stream:
        raw = stream.read(size + 1)
    check_sha(raw, size, digest)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count(member) != 1 or archive.getinfo(member).file_size != member_size:
            raise ValueError("unexpected historical archive member")
        values = archive.read(member)
        check_sha(values, member_size, member_digest)
        site = archive.read(f"Metadaten_Geographie_{station}.txt")
        if hashlib.sha256(site).hexdigest() != site_digest:
            raise ValueError("DWD station history mismatch")
    records = [row for row in csv.reader(io.StringIO(site.decode("latin-1")), delimiter=";")
               if len(row) == 7 and row[0].strip() == str(int(station))
               and row[4] <= "20210714" and (not row[5].strip() or row[5] >= "20210714")]
    if len(records) != 1:
        raise ValueError("station locations overlap or lack event metadata")
    row = records[0]
    return parse(io.StringIO(values.decode("ascii")), station), {
        "latitude_longitude_degrees": [row[2].strip(), row[3].strip()],
        "site_elevation_m": row[1].strip(), "station_name_as_published": row[6],
    }


def parse(lines, station):
    reader = csv.reader(lines, delimiter=";")
    if [v.strip() for v in next(reader, [])] != HEADERS:
        raise ValueError("unexpected DWD hourly headers")
    data = {}
    previous = ""
    for row in reader:
        if len(row) != 7 or row[0].strip() != str(int(station)) or row[-1].strip() != "eor":
            raise ValueError("unexpected DWD station or row format")
        label = row[1].strip()
        if re.fullmatch(r"[0-9]{10}", label) is None or label <= previous:
            raise ValueError("invalid, duplicate or unordered hourly label")
        previous = label
        if label < "2021071200":
            continue
        value = row[3].strip()
        if re.fullmatch(r"(?:[0-9]+(?:\.[0-9]+)?|-999)", value) is None:
            raise ValueError("invalid hourly precipitation")
        amount = Decimal(value)
        t = datetime.strptime(label, "%Y%m%d%H").replace(tzinfo=timezone.utc)
        if row[2].strip() != "3":
            raise ValueError("unexpected event quality level")
        data[t] = None if amount == -999 else amount
        if t > DAY + 2 * timedelta(days=1) and data[t] is not None:
            break
    return data


def window(ledger, end, hours):
    labels = [end - i * HOUR for i in reversed(range(hours))]
    numeric = [ledger[t] for t in labels if ledger.get(t) is not None]
    return {"end_utc_label": end.isoformat(), "hours": hours, "numeric": len(numeric),
            "explicit_missing": sum(t in ledger and ledger[t] is None for t in labels),
            "absent": sum(t not in ledger for t in labels),
            "total_mm": str(sum(numeric)) if len(numeric) == hours else None,
            "observed_subtotal_mm": str(sum(numeric)) if numeric else None}


def summarize(kall, ahrweiler):
    report_windows = []
    for h, reported in REPORT.items():
        end = REPORT_48H_END if h == 48 else REPORT_END
        measured = window(kall, end, h)
        observed = measured["total_mm"]
        report_windows.append({**measured, "dwd_event_report_mm": str(reported),
                               "matches_same_label": observed is not None and Decimal(observed) == reported})
    series = {}
    for station, records in zip(PIN, (kall, ahrweiler), strict=True):
        next_numeric = min((t for t, v in records.items() if t > DAY + 2 * timedelta(days=1)
                            and v is not None), default=None)
        series[station] = {
            "utc_day_windows": [window(records, DAY + timedelta(days=d), 24) for d in (0, 1, 2)],
            "first_next_numeric_after_20210716_00z": next_numeric.isoformat() if next_numeric else None,
            "observations": [{"utc_label": t.isoformat(), "millimeters": str(records[t]) if records.get(t) is not None else None,
                              "status": "numeric" if records.get(t) is not None else "explicit_missing" if t in records else "absent"}
                             for t in (DAY - timedelta(days=2) + i * HOUR
                                       for i in range(97))],
        }
    return {"stations": series, "kall_event_report_comparison": report_windows,
            "kall_48h_one_hour_later_diagnostic": window(kall, REPORT_48H_END + HOUR, 48),
            "substitution_authorized": False, "model_admission": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_kall_zip", type=Path)
    parser.add_argument("original_ahrweiler_zip", type=Path)
    args = parser.parse_args()
    kall, kall_meta = read_archive(args.original_kall_zip, "02497")
    ahrweiler, ahr_meta = read_archive(args.original_ahrweiler_zip, "03490")
    result = summarize(kall, ahrweiler)
    result["station_metadata"] = {"02497": kall_meta, "03490": ahr_meta}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
