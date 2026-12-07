# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay aggregate ordinal ratings from the exact published Ahr v1 ZIP."""
from collections import Counter
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import zipfile

ARCHIVE_SIZE = 1543099
ARCHIVE_SHA256 = "9acd6cebe4ebdab578cbcb8fde08242f490dfd070db6f322e0713814584663ba"
DBF_SHA256 = "12f30ab415622699cd5896640be05c867f2c142a44bb3699ac1bcaff9bd20212"
STEM = "SamprognaMohor_etal_Raters123"
MEMBERS = {f"{STEM}.{ext}" for ext in ("cpg", "dbf", "prj", "sbn", "sbx", "shp", "shp.xml", "shx")}
FIELDS = ("Fachwerk", "DmgGrd_R1", "DmgGrd_R2", "Abgeris_R2", "DmgGrd_R3", "Analysed")
GRADES = frozenset(f"D{i}" for i in range(7))
RATERS = ("DmgGrd_R1", "DmgGrd_R2", "DmgGrd_R3")


R3_NONBUILDING = "D0 (kein GebÃ¤ude)"  # Literal as encoded in the published UTF-8 DBF.


def dbf_rows(raw):
    count, start, width = struct.unpack_from("<IHH", raw, 4)
    if start != 225 or width != 1525 or raw[start - 1] != 13:
        raise ValueError("unexpected Ahr DBF envelope")
    end = start + count * width
    if len(raw) != end + 1 or raw[end:] != b"\x1a":
        raise ValueError("truncated or extended Ahr DBF")
    for j, field in enumerate(FIELDS):
        offset = 32 + j * 32
        if (raw[offset:offset+11].split(b"\0")[0].decode("ascii") != field
                or raw[offset+11] != ord("C") or raw[offset+16:offset+18] != b"\xfe\0"):
            raise ValueError("unexpected Ahr DBF column")
    for pos in range(start, end, width):
        if raw[pos:pos+1] != b" ":
            raise ValueError("deleted or unknown Ahr DBF record marker")
        values = (raw[pos+1+j*254:pos+1+(j+1)*254].decode("utf-8").strip() for j in range(1, 6))
        r1, r2, demolition, r3, analysed = values
        yield r1, r2, r3, demolition, analysed


def summarize(rows):
    categories = [Counter() for _ in RATERS]
    rated_per_building = Counter()
    cohort = 0
    later_demolition_flag = 0
    count = 0
    for r1, r2, r3, demolition, analysed in rows:
        count += 1
        exact = (r1, r2, r3)
        for j, value in enumerate(exact):
            if (value not in GRADES and value != "" and not (j in (1, 2) and value == "D5b")
                    and not (j == 2 and value == R3_NONBUILDING)):
                raise ValueError("unreviewed damage grade")
            categories[j]["not_a_building" if value == R3_NONBUILDING else value or "missing"] += 1
        rated_per_building[sum(value in GRADES for value in exact)] += 1
        if demolition not in ("", "A") or analysed not in ("", "1"):
            raise ValueError("unreviewed damage-analysis flag")
        cohort += analysed == "1"
        later_demolition_flag += demolition == "A"
    return {
        "polygons_in_publisher_roster": count,
        "rater_token_counts": dict(zip(RATERS, map(dict, categories))),
        "buildings_by_number_of_direct_ordinal_ratings": dict(sorted(rated_per_building.items())),
        "analysed_flag_count": cohort,
        "rater_2_later_demolition_flag_count": later_demolition_flag,
        "units": "ordinal structural damage D0-D6; no numeric damage ratio",
        "model_input_approved": False,
    }


def replay(raw):
    if len(raw) != ARCHIVE_SIZE or hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("wrong released Ahr ZIP byte identity")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if (len(z.namelist()) != len(MEMBERS) or set(z.namelist()) != MEMBERS
                or sum(x.file_size for x in z.infolist()) != 35500289 or z.testzip()):
            raise ValueError("unexpected Ahr archive inventory or CRC failure")
        if z.read(f"{STEM}.cpg") != b"UTF-8":
            raise ValueError("unreviewed DBF encoding")
        dbf = z.read(f"{STEM}.dbf")
    if hashlib.sha256(dbf).hexdigest() != DBF_SHA256:
        raise ValueError("wrong original DBF member")
    result = summarize(dbf_rows(dbf))
    if result["polygons_in_publisher_roster"] != 19507:
        raise ValueError("wrong published count")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    args = cli.parse_args()
    with args.archive.open("rb") as f:
        print(json.dumps(replay(f.read(ARCHIVE_SIZE+1)), sort_keys=True))
