# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Reconstruct JMA long-period classes from user-supplied original CSVs.

Source method: https://www.jma.go.jp/jma/press/1306/21a/siryou.pdf
Exact public product explanation: https://www.jma.go.jp/jma/kishou/know/jishin/ltpgm_explain/about_level.html
No source bytes, model admission, or building damage conversion are implied.
"""
from __future__ import annotations

import argparse
import bisect
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path

D = Decimal
PERIODS = frozenset(D("1.6") + D(".2") * i for i in range(32))
THRESHOLDS = (D(5), D(15), D(50), D(100))


def read_exact(path: Path, pin: str) -> str:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("original hash mismatch")
    return raw.decode("cp932")


def reconstruct(text: str) -> tuple[dict[str, str], list[int]]:
    lines = text.splitlines()
    if len(lines) < 6:
        raise ValueError("missing header")
    meta = {}
    for line in lines[:5]:
        key, sep, value = line.partition("=")
        if not sep or key.strip() in meta:
            raise ValueError("invalid metadata")
        meta[key.strip()] = value.strip()
    if meta.get("UNIT") != "cm/s":
        raise ValueError("expected absolute velocity response in cm/s")
    reader = csv.DictReader(lines[5:])
    if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)) or not {"period", "0.050_hz"}.issubset(reader.fieldnames):
        raise ValueError("invalid horizontal 5%-damped spectrum schema")
    values = {}
    for row in reader:
        p, val = D(row["period"]), D(row["0.050_hz"])
        if not p.is_finite() or not val.is_finite() or val < 0 or p in values:
            raise ValueError("invalid or duplicate spectrum period")
        values[p] = val
    if not PERIODS.issubset(values):
        raise ValueError("missing required period")
    bands = [max(bisect.bisect_right(THRESHOLDS, values[p]) for p in PERIODS if int(p)==i) for i in range(1,8)]
    return meta, [max(bands), *bands]


def compare(spectrum: str, level_csv: str, station_id: str) -> dict:
    meta, computed = reconstruct(spectrum)
    rows = [r for r in csv.reader(io.StringIO(level_csv)) if r and r[0]==station_id]
    if len(rows)!=1 or len(rows[0])!=15:
        raise ValueError("ambiguous or missing station")
    row=rows[0]
    if (meta.get("SITE CODE") != row[1] or "".join(meta.get("INITIAL TIME","").split()) != row[3] or
            D(meta["LAT"]) != D(row[13]) or D(meta["LON"]) != D(row[14])):
        raise ValueError("station identity mismatch")
    reported = [int(x) for x in row[5:13]]
    if computed != reported:
        raise ValueError("computed classes differ from provider observations")
    return {"station_id": station_id,"class_comparisons":len(reported),"exact_match":True,"model_admitted":False}


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("spectrum","level"):
        p.add_argument("--"+name,type=Path,required=True)
        p.add_argument("--"+name+"-sha256",required=True)
    p.add_argument("--station-id",required=True)
    a=p.parse_args()
    print(json.dumps(compare(read_exact(a.spectrum,a.spectrum_sha256),read_exact(a.level,a.level_sha256),a.station_id),sort_keys=True))

if __name__=="__main__":
    main()
