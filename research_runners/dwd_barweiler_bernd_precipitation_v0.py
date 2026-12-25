# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay incomplete DWD station precipitation from two pinned native archives."""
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

STATION = "3660"
START = datetime(2021, 7, 14, tzinfo=timezone.utc)
END = START + timedelta(days=1)
SEARCH_END = START + timedelta(days=7)
MISSING = Decimal("-999")
PIN = {
    10: (925176, "49bcb792bc36768f31add80ec9bcbd402faddac072198b847bef80abe47b8331",
         "produkt_zehn_min_rr_20200101_20251231_03660.txt", 17003690,
         "03b8a716f3eade1ec6c708c1873fb2ec8fe9f1590fbe8befab5ec95c15992594"),
    60: (836942, "da510cf476f5a047a5ff6251448ad59283aa0412a28010924448cdef5a7a0a62",
         "produkt_rr_stunde_19950901_20251231_03660.txt", 13382501,
         "3e1931246d16a8f9e2963a3856727c134df6fd57316a49152c6b1ccd31c36237"),
}
METADATA = "Metadaten_Geraete_Niederschlagshoehe_03660.txt"
META_PIN = (812, "2fcfdb702917d9dd921f43156a4b20e432020a6ac1125075521482d121aee927")
HEADERS = {
    10: ["STATIONS_ID", "MESS_DATUM", "QN", "RWS_DAU_10", "RWS_10", "RWS_IND_10", "eor"],
    60: ["STATIONS_ID", "MESS_DATUM", "QN_8", "R1", "RS_IND", "WRTR", "eor"],
}


def _verify(raw, length, digest):
    if len(raw) != length or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("DWD original size/SHA-256 mismatch")


def read_archive(path, minutes):
    length, digest, member, member_length, member_digest = PIN[minutes]
    with path.open("rb") as stream:
        raw = stream.read(length + 1)
    _verify(raw, length, digest)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count(member) != 1 or archive.getinfo(member).file_size != member_length:
            raise ValueError("unprocessable DWD member")
        data = archive.read(member)
        _verify(data, member_length, member_digest)
        if minutes == 60:
            metadata = archive.read(METADATA)
            _verify(metadata, *META_PIN)
            relevant = [row for row in csv.reader(io.StringIO(metadata.decode("latin-1")), delimiter=";")
                        if len(row) > 10 and row[0] == STATION and row[6] <= "20210714" <= row[7]]
            if len(relevant) != 1 or relevant[0][8] != "rain[e]H3, Wägetechnologie":
                raise ValueError("unexpected historical sensor metadata")
    return parse(data.decode("ascii").splitlines(), minutes)


def parse(lines, minutes):
    reader = csv.reader(lines, delimiter=";")
    header = [v.strip() for v in next(reader, [])]
    if header != HEADERS[minutes]:
        raise ValueError("unexpected DWD headers")
    retained = {}
    cutoff = 12 if minutes == 10 else 10
    for row in reader:
        if len(row) != len(header) or row[0].strip() != STATION or row[-1].strip() != "eor":
            raise ValueError("malformed DWD station row")
        label = row[1].strip()
        if not "2021071400" <= label[:10] <= "2021072100":
            continue
        if re.fullmatch(rf"[0-9]{{{cutoff}}}", label) is None:
            raise ValueError("unexpected DWD timestamp")
        stamp = datetime.strptime(label, "%Y%m%d%H%M" if minutes == 10 else "%Y%m%d%H").replace(tzinfo=timezone.utc)
        amount = Decimal(row[4 if minutes == 10 else 3].strip())
        if (stamp in retained or stamp.minute % minutes or row[2].strip() != "3"
                or not amount.is_finite() or (amount < 0 and amount != MISSING)):
            raise ValueError("duplicate or invalid DWD observation")
        retained[stamp] = None if amount == MISSING else amount
    return retained


def millimeters_to_liters_per_square_meter(amount):
    """Convert precipitation depth to the equivalent water volume per area.

    One millimeter over one square meter is exactly one liter. This conversion
    preserves the source gauge's point support; it does not estimate a basin
    volume or runoff.
    """
    amount = Decimal(amount)
    if not amount.is_finite() or amount < 0:
        raise ValueError("precipitation depth must be a finite nonnegative number")
    return amount


def _window(series, minutes):
    labels = [START + timedelta(minutes=i) for i in range(minutes, 1441, minutes)]
    cells = []
    for t in labels:
        value = series.get(t)
        status = "numeric" if value is not None else "explicit_missing" if t in series else "absent"
        cells.append({"utc_label": t.isoformat(), "status": status,
                      "millimeters": str(value) if value is not None else None,
                      "liters_per_square_meter": (str(millimeters_to_liters_per_square_meter(value))
                                                   if value is not None else None)})
    numeric = [(t, series[t]) for t in labels if series.get(t) is not None]
    if not numeric:
        raise ValueError("empty diagnostic coverage")
    day_peak = max(numeric, key=lambda row: row[1])
    future = sorted(t for t, value in series.items() if END < t < SEARCH_END and value is not None)
    if not future:
        raise ValueError("no subsequent numeric observation in diagnostic horizon")
    equivalent_water = sum(millimeters_to_liters_per_square_meter(v) for _, v in numeric)
    return {"numeric_count": len(numeric), "explicit_missing_count": sum(t in series and series[t] is None for t in labels),
            "absent_count": sum(t not in series for t in labels),
            "partial_observed_sum_mm": str(sum(v for _, v in numeric)),
            "partial_observed_equivalent_liters_per_square_meter": str(equivalent_water),
            "peak_observed_mm": str(day_peak[1]), "peak_utc_label": day_peak[0].isoformat(),
            "first_next_numeric_utc_label": future[0].isoformat(), "complete_day": len(numeric) == len(labels),
            "cells": cells}


def compare(ten, hourly):
    ten_window, hourly_window = _window(ten, 10), _window(hourly, 60)
    comparison = {}
    for shift in (-60, -50):
        offsets = [timedelta(minutes=m) for m in range(shift, shift + 60, 10)]
        pairs = [(value, sum(ten[t + delta] for delta in offsets))
                 for t, value in sorted(hourly.items()) if START < t <= END and value is not None
                 and all(ten.get(t + delta) is not None for delta in offsets)]
        if not pairs:
            raise ValueError("no complete cadence comparisons")
        differences = [abs(h - t) for h, t in pairs]
        comparison[str(shift)] = {"matched_hours": len(pairs),
                                  "hourly_reported_sum_mm": str(sum(h for h, _ in pairs)),
                                  "ten_minute_sum_mm": str(sum(t for _, t in pairs)),
                                  "sum_abs_difference_mm": str(sum(differences)),
                                  "largest_abs_difference_mm": str(max(differences))}
    return {"station": "03660", "hourly_vs_ten_minute_utc_label_comparisons": comparison,
            "reported_10_minute": ten_window, "reported_hourly": hourly_window,
            "temporal_overlap_can_be_used_as_independent_validation": False,
            "complete_event_model_input": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_ten_minute_zip", type=Path)
    parser.add_argument("original_hourly_zip", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(read_archive(args.original_ten_minute_zip, 10),
                             read_archive(args.original_hourly_zip, 60)), indent=2))


if __name__ == "__main__":
    main()
