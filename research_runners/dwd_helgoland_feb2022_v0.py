# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the source-bound DWD Helgoland 18–19 February 2022 gust window."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

SIZE = 2292161
SHA256 = "2719354d80c24f4a2517dd1c79e16e4e7c473e206f09e37151acf33b9a09d66f"
META_SIZE = 10015
META_SHA256 = "430d622dedbdac33b573031936aa336feea85a6173db98011b9885445a8b5e49"
PRODUCT = "produkt_zehn_min_fx_20200101_20251231_02115.txt"
INSTRUMENT = "Metadaten_Geraete_Windgeschwindigkeit_Maxwind_02115.txt"
HEADER = ["STATIONS_ID", "MESS_DATUM", "QN", "FX_10", "FNX_10", "FMX_10", "DX_10", "eor"]
START, END = "202202180000", "202202200000"


def window(rows):
    expected = [(datetime(2022, 2, 18) + timedelta(minutes=10 * i)).strftime("%Y%m%d%H%M")
                for i in range(1, 289)]
    seen, valid, quality = [], [], Counter()
    missing = 0
    for raw in rows:
        row = [v.strip() for v in raw]
        if len(row) != 8:
            raise ValueError("unexpected DWD product field count")
        station, stamp, qn, gust, _, _, heading, marker = row
        if not START < stamp <= END:
            continue
        if station != "2115" or marker != "eor" or not qn.isascii() or not qn.isdecimal():
            raise ValueError("unexpected station or quality-code schema")
        seen.append(stamp)
        quality[qn] += 1
        g = Decimal(gust)
        if g == -999:
            missing += 1
            continue
        d = Decimal(heading)
        if not g.is_finite() or not 0 <= g <= 150 or not d.is_finite() or not (d == -999 or 0 <= d <= 360):
            raise ValueError("invalid maximum wind speed/direction")
        valid.append((stamp, g, None if d == -999 else str(d)))
    if seen != expected:
        raise ValueError("event window has missing, duplicated or unordered intervals")
    if not valid:
        raise ValueError("no valid FX_10 values in the requested window")
    peak = max(g for _, g, _ in valid)
    return {
        "start_exclusive_end_inclusive_utc_labels": [START, END],
        "intervals": len(seen), "observed_fx_10": len(valid), "missing_fx_10": missing,
        "qn_as_published": dict(quality), "peak_fx_10_m_s": str(peak),
        "peak_interval_ends_utc_and_direction": [{"stamp_utc": ts, "direction_deg": direction}
                                                 for ts, val, direction in valid if val == peak],
        "counts_at_or_above_m_s": {str(limit): sum(g >= limit for _, g, _ in valid)
                                  for limit in (Decimal(25), Decimal(30), Decimal("32.7"))},
    }


def instrument(text):
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))[1:]
    valid = [r for r in rows if len(r) == 12 and r[-2:] == ["eor", ""] and r[0] == "2115"
             and r[6] <= "20220218" and r[7] >= "20220219"]
    if len(valid) != 1 or valid[0][1] != "Helgoland" or valid[0][5] != "10":
        raise ValueError("10 m instrument metadata not verified for both event days")
    r = valid[0]
    return {"name": r[1], "above_ground_m": r[5], "valid_from_through": r[6:8], "instrument": r[8]}


def replay(raw, metadata):
    for data, n, sha in ((raw, SIZE, SHA256), (metadata, META_SIZE, META_SHA256)):
        if len(data) != n or hashlib.sha256(data).hexdigest() != sha:
            raise ValueError("pinned DWD original ZIP mismatch")
    with ZipFile(io.BytesIO(raw)) as z:
        if z.namelist() != [PRODUCT] or z.getinfo(PRODUCT).file_size != 19379461:
            raise ValueError("unexpected DWD product archive")
        with z.open(PRODUCT) as f, io.TextIOWrapper(f, encoding="utf-8-sig", newline="") as lines:
            rows = csv.reader(lines, delimiter=";")
            if [x.strip() for x in next(rows)] != HEADER:
                raise ValueError("unexpected DWD product header")
            result = window(rows)
    with ZipFile(io.BytesIO(metadata)) as z:
        if z.namelist().count(INSTRUMENT) != 1 or z.getinfo(INSTRUMENT).file_size > 20000:
            raise ValueError("unexpected DWD instrument archive")
        result["event_instrument"] = instrument(z.read(INSTRUMENT).decode("latin-1"))
    return dict(result, station_id="02115", sample_sha256=SHA256, metadata_sha256=META_SHA256,
                number_of_storms_inferred=False, regional_peak_claimed=False, model_input_approved=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("station_zip", type=Path)
    parser.add_argument("metadata_zip", type=Path)
    a = parser.parse_args()
    with a.station_zip.open("rb") as r, a.metadata_zip.open("rb") as m:
        print(json.dumps(replay(r.read(SIZE + 1), m.read(META_SIZE + 1)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
