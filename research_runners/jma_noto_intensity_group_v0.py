# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of JMA's combined Noto intensities, not a mainshock holdout."""

import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

PRODUCTS = (
    (2085102, "16b2a04accabdc87dc03c042ffa2fd80ccefd63ad319f64ef7d1c33672b89fd5",
     "i2024.dat", 8079218, "cdcd62bd33293897f24824c6713d044950e561780c944739532d0ee4a73184de"),
    (118682, "7eff32414c0f1fa47dfe6f5150e6a06cb2c015a63e3f6d70877cbe64e80cc506",
     "code_p.dat", 460474, "011cd3c1bb5e04754efd0f068dbcb0f58f98caca4dfab3f4ac2b6c0142be7e72"),
)
ORIGINS = (b"2024010116102257", b"2024010116100954", b"2024010116100833")
INTENSITIES = frozenset(b"12347ABCD9")


def pinned_member(path, pin):
    size, digest, member, member_size, member_digest = pin
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{member}: archive vintage does not match pinned bytes")
    with ZipFile(BytesIO(raw)) as archive:
        if archive.namelist() != [member] or archive.getinfo(member).file_size != member_size:
            raise ValueError(f"{member}: unexpected archive structure")
        payload = archive.read(member)
    if hashlib.sha256(payload).hexdigest() != member_digest:
        raise ValueError(f"{member}: unexpected payload")
    return payload


def station_ids(payload):
    ids = set()
    for line in payload.decode("utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) != 6 or not re.fullmatch(r"[0-9]{7}", fields[0]):
            raise ValueError("unexpected six-column station TSV")
        if fields[0] in ids:
            raise ValueError("duplicate station metadata key")
        ids.add(fields[0])
    return ids


def classify_origins(origins):
    if origins == (b"A",):
        return "single_origin_not_yet_a_holdout"
    if origins and len(set(origins)) == 1 and origins[0] in (b"B", b"D"):
        return "combined_unseparated_not_a_single_event_holdout"
    raise ValueError("inconsistent hypocenter group")


def diagnose(payload, roster):
    rows = payload.split(b"\r\n")
    if len(rows) == 1:  # Source line endings may be independently checked by the pin.
        rows = payload.split(b"\n")
    if rows[-1:] == [b""]:
        rows.pop()
    if not rows or any(len(row) != 96 for row in rows):
        raise ValueError("unexpected 96-byte fixed-width bulletin")
    hits = [i for i, row in enumerate(rows) if row[:1] in (b"A", b"B", b"D")
            and row[1:17] == ORIGINS[0]]
    if len(hits) != 1:
        raise ValueError("primary hypocenter must occur exactly once")
    index = hits[0]
    group = rows[index:index + len(ORIGINS)]
    if tuple(row[1:17] for row in group) != ORIGINS:
        raise ValueError("unexpected Noto group origins")
    kind = classify_origins(tuple(row[:1] for row in group))
    declared = int(group[0][90:95])
    station_rows = []
    for row in rows[index + len(group):]:
        if row[:1] in (b"A", b"B", b"D"):
            break
        station_rows.append(row)
    if not station_rows or len(station_rows) != declared:
        raise ValueError("station count differs from published header")
    found = set()
    classes = Counter()
    for row in station_rows:
        if not re.fullmatch(rb"[0-9]{7}", row[:7]) or row[18] not in INTENSITIES:
            raise ValueError("unexpected station record or intensity code")
        key = row[:7].decode("ascii")
        if key in found or key not in roster:
            raise ValueError("duplicate station or absent roster match")
        found.add(key)
        classes[chr(row[18])] += 1
    return {
        "disposition": kind,
        "origin_tokens_jst_yyyymmddhhmmsscc": [item.decode("ascii") for item in ORIGINS],
        "hypocenter_count": len(group),
        "station_count": len(found),
        "roster_size": len(roster),
        "jma_intensity_code_counts": dict(sorted(classes.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intensity_zip")
    parser.add_argument("roster_zip")
    args = parser.parse_args()
    bulletin = pinned_member(args.intensity_zip, PRODUCTS[0])
    roster = station_ids(pinned_member(args.roster_zip, PRODUCTS[1]))
    print(json.dumps(diagnose(bulletin, roster), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
