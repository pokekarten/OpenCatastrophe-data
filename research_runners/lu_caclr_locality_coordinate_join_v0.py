# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded exact-ID link between ACT locality labels and a later CACLR register."""
from __future__ import annotations
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
from zipfile import ZipFile
try:
    from . import lu_caclr_locality_join_v0 as caclr
except ImportError:
    import lu_caclr_locality_join_v0 as caclr

SOURCE_URL = "https://download.data.public.lu/resources/liste-des-localites-avec-coordonnees/20260420-145919/localites-et-lieux-avec-coordonnees-v2026-1.xlsx"
SOURCE_SHA256 = "789949e537fb8c3a33be5df0739ac17d9f23091bdfb39153b8d996680cd5413b"
SOURCE_BYTES = 97867
HEADER = ("NOM_COMMUNE_ADMINISTRATIVE", "NOM_COMMUNE_CADASTRALE", "NUMERO_OFFICIEL_LOCALITE (ID_CACLR)", "NOM_OFFICIEL_LOCALITE", "LOCALITE_OFFICIELLE", "NOM_LUXEMBOURGEOIS (svt. CPLL)", "Y_EAST", "X_NORTH", "LON_LL84", "LAT_LL84")

def aggregate(coordinates, localities):
    ids = {}
    counter = Counter()
    for row in coordinates:
        if len(row) != 10:
            raise ValueError("coordinate row width")
        if not any(x is not None for x in row):
            continue
        ident, official = row[2], row[4]
        if official not in ("OUI", "NON"):
            raise ValueError("unknown official label")
        if not all(type(x) in (int, float) and math.isfinite(x) for x in row[6:10]):
            raise ValueError("missing or nonfinite coordinates")
        if not (-180 <= row[8] <= 180 and -90 <= row[9] <= 90):
            raise ValueError("invalid geographic coordinates")
        counter["coordinate_rows"] += 1
        if official == "OUI":
            if not isinstance(ident,str) or len(ident)!=5 or not ident.isascii() or not ident.isdigit() or ident in ids:
                raise ValueError("invalid or duplicate explicit locality ID")
            ids[ident] = True
        elif ident is not None:
            raise ValueError("nonofficial label with register ID")
        else:
            counter["nonofficial_without_id"] += 1
    reg = {}
    for row in localities:
        if len(row)!=115:
            raise ValueError("register width")
        key = row[:5].decode("ascii")
        if not key.isdigit() or key in reg:
            raise ValueError("invalid or duplicate register ID")
        reg[key] = bool(row[88:98].strip())
    matched = ids.keys() & reg.keys()
    return dict(coordinate_rows=counter["coordinate_rows"], nonofficial_without_id=counter["nonofficial_without_id"],
                unique_explicit_coordinate_ids=len(ids), register_ids=len(reg),
                exact_id_matches=len(matched), coordinate_ids_absent_in_register=len(ids.keys()-reg.keys()),
                register_ids_absent_in_coordinate_file=len(reg.keys()-ids.keys()),
                matched_register_blank_end=sum(not reg[k] for k in matched),
                matched_register_present_end=sum(reg[k] for k in matched),
                unmatched_register_blank_end=sum(not reg[k] for k in reg.keys()-ids.keys()),
                unmatched_register_present_end=sum(reg[k] for k in reg.keys()-ids.keys()))

def inspect(coordinate_original, register_original):
    import openpyxl
    raw=Path(coordinate_original).read_bytes()
    if len(raw)!=SOURCE_BYTES or sha256(raw).hexdigest()!=SOURCE_SHA256:
        raise ValueError("exact coordinate original pin")
    caclr.inspect(register_original)
    with ZipFile(register_original) as z:
        register=caclr.rows(z,"LOCALITE",115)
    workbook=openpyxl.load_workbook(coordinate_original, read_only=True, data_only=True)
    try:
        if workbook.sheetnames != ["Sheet1"]:
            raise ValueError("unexpected workbook sheets")
        rows=workbook["Sheet1"].iter_rows(min_col=1,max_col=10,values_only=True)
        if next(rows)!=HEADER:
            raise ValueError("unexpected worksheet schema")
        counts=aggregate(rows,register)
    finally:
        workbook.close()
    return dict(schema="lu_caclr_locality_coordinate_join_v0",coordinate_source_url=SOURCE_URL,
                coordinate_source_sha256=SOURCE_SHA256,coordinate_version="2026-1/20260420-145919",
                register_source_url=caclr.SOURCE_URL,register_source_sha256=caclr.SOURCE_SHA256,
                register_version=caclr.SOURCE_VERSION,counts=counts,
                model_input_admitted=False,source_rows_emitted=False,
                scope="Exact locality ID between April coordinate-label edition and December register, not address/building geolocation or evidence of event exposure; blank end date is literal, not reconstructed legal validity.")

if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("coordinate_original",type=Path);p.add_argument("register_original",type=Path)
    a=p.parse_args()
    print(json.dumps(inspect(a.coordinate_original,a.register_original),sort_keys=True,separators=(",",":")))
