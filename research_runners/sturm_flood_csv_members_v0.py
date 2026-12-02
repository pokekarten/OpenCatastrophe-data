# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Bounded original CSV member checks; never emit source rows or extract to disk."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import struct
import zlib
from urllib.request import ProxyHandler, Request, build_opener

from research_runners.sturm_flood_metadata_preflight_v0 import FILE_SIZE, FILE_URL
from research_runners.sturm_flood_zip_suffix_v0 import NoRedirect
from research_runners.sturm_flood_zip_directory_v0 import OFFSET, SIZE, COUNT, inspect_directory

DIRECTORY_SHA = "26dd67a4d949feecd50d395e047f7619a9a052e08ec38a4ee478e969ba811296"
MAX_PACKED = 4 * 1024 * 1024
MAX_RAW = 16 * 1024 * 1024
MAX_HEADER = 131100

# Exact original member observations independently reproduced in trusted main
# Actions runs 46297801562 and 46837241522. No source rows are committed.
PINNED_CSV_MEMBERS = {
    "d4871e9860eb279dd6f55f6c3979a21ca4d408f76107c76a74c2e65a8f266dfe": (
        "1f0d86ba7408d91955eb6ac4e74dfd3cb7e8530dbeec5f16e81cb7ccfd102840",
        3293029, 21602, "e78f9513",
    ),
    "94a960f207ec97d7887b16c555a49fe58b0e6609496879e4980f33bd558d2143": (
        "8757107bdf8a696419936cbfe5b31fcebc357a5ea56867e8b9acb89ae5a17a89",
        385957, 2675, "e6cfca0a",
    ),
}


def fetch(start, length):
    if start < 0 or length <= 0 or length > max(SIZE, MAX_PACKED, MAX_HEADER) or start + length > FILE_SIZE:
        raise ValueError("range outside acquisition budget")
    end = start + length - 1
    request = Request(FILE_URL, headers={
        "Range": f"bytes={start}-{end}", "Accept-Encoding": "identity",
        "User-Agent": "OpenCatastrophe-data/0.1 bounded CSV research",
    })
    with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=30) as r:
        if (r.status != 206 or r.geturl() != FILE_URL or
                r.headers.get("Content-Range") != f"bytes {start}-{end}/{FILE_SIZE}" or
                r.headers.get("Content-Length") not in (None, str(length)) or
                r.headers.get("Content-Encoding", "identity").lower() != "identity"):
            raise ValueError("unexpected original transport")
        raw = r.read(length + 1)
    if len(raw) != length:
        raise ValueError("range length drift")
    return raw


def select_csv(raw):
    proof = inspect_directory(raw)
    if proof["directory_sha256"] != DIRECTORY_SHA:
        raise ValueError("original directory identity drift")
    pos = 0
    selected = []
    for _ in range(COUNT):
        (_, _, flags, method, _, _, crc, packed, unpacked, n, extra,
         comment, _, _, _, local) = struct.unpack_from("<6H3I5H2I", raw, pos+4)
        name = raw[pos+46:pos+46+n]
        pos += 46+n+extra+comment
        if name.lower().endswith(b".csv"):
            if method != 8 or flags & ~0x80e or not 0 < packed <= MAX_PACKED or not 0 < unpacked <= MAX_RAW:
                raise ValueError("CSV member outside reviewed compression or size budget")
            selected.append((name, flags, method, crc, packed, unpacked, local))
    if len(selected) != 2:
        raise ValueError("expected exactly two CSV members")
    return selected


def member_bytes(record, read=fetch):
    name, flags, method, crc, packed, unpacked, local = record
    if (method != 8 or flags & ~0x80e or not 0 < packed <= MAX_PACKED
            or not 0 < unpacked <= MAX_RAW or local < 0 or local+30 > OFFSET):
        raise ValueError("member outside reviewed bounds")
    fixed = read(local, 30)
    signature, _, f, m, _, _, c, p, u, n, extra = struct.unpack("<4s5H3I2H", fixed)
    if signature != b"PK\x03\x04" or (f,m) != (flags,method) or n != len(name):
        raise ValueError("local header identity mismatch")
    if flags & 8:
        if any(a not in (0,b) for a,b in zip((c,p,u),(crc,packed,unpacked))):
            raise ValueError("local descriptor metadata drift")
    elif (c,p,u) != (crc,packed,unpacked):
        raise ValueError("local size/CRC drift")
    start = local+30+n+extra
    if start+packed > OFFSET or n+extra > MAX_HEADER:
        raise ValueError("member outside original payload")
    if read(local+30,n+extra)[:n] != name:
        raise ValueError("local name drift")
    stream = zlib.decompressobj(-15)
    out = stream.decompress(read(start, packed), unpacked+1)
    if (not stream.eof or stream.unused_data or stream.unconsumed_tail
            or len(out) != unpacked or zlib.crc32(out) != crc):
        raise ValueError("member DEFLATE, size or CRC mismatch")
    return out


def profile(raw):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, None)
    if not header or any(not h.strip() for h in header) or len(set(header)) != len(header):
        raise ValueError("empty or duplicate CSV columns")
    rows = 0
    blanks = [0]*len(header)
    for row in reader:
        if len(row) != len(header):
            raise ValueError("ragged CSV")
        rows += 1
        for i, value in enumerate(row):
            blanks[i] += not value.strip()
    if not rows:
        raise ValueError("empty CSV data")
    return {"rows": rows, "columns": len(header), "blank_cells_by_column": blanks,
            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def header_diagnostics(raw):
    """Report structural evidence only; never reinterpret an unnamed column."""
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, [])
    widths = {}
    blank_first = bool(header) and not header[0].strip()
    zero_based = one_based = blank_first
    rows = 0
    for row in reader:
        key = str(len(row))
        widths[key] = widths.get(key, 0) + 1
        rectangular = len(row) == len(header) and bool(row)
        zero_based = zero_based and rectangular and row[0] == str(rows)
        one_based = one_based and rectangular and row[0] == str(rows + 1)
        rows += 1
    return {
        # An observed integer sequence is not proof of index semantics.
        "unnamed_first_column_sequence": (
            "zero_based" if rows >= 2 and zero_based else
            "one_based" if rows >= 2 and one_based else "not_verified"
        ),
        "columns": len(header),
        "blank_header_positions": [i for i, h in enumerate(header) if not h.strip()],
        "duplicate_header_positions": [i for i, h in enumerate(header) if h in header[:i]],
        "row_width_counts": widths,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def pinned_structure(raw, identity):
    """Attest exact known bytes and shape, not the semantics of any column."""
    expected = PINNED_CSV_MEMBERS.get(identity["member_name_sha256"])
    if expected is None:
        raise ValueError("unreviewed CSV member identity")
    sha, size, rows, crc = expected
    if (len(raw) != size or hashlib.sha256(raw).hexdigest() != sha
            or identity["crc32"] != crc or f"{zlib.crc32(raw):08x}" != crc):
        raise ValueError("pinned CSV member byte identity drift")
    result = header_diagnostics(raw)
    if (result["columns"] != 10
            or result["blank_header_positions"] != [0]
            or result["duplicate_header_positions"]
            or result["row_width_counts"] != {"10": rows}
            or result["unnamed_first_column_sequence"] != "zero_based"):
        raise ValueError("pinned CSV member structure drift")
    return {
        **identity, **result,
        "rows": rows,
        "status": "EXACT_ORIGINAL_STRUCTURE_VERIFIED",
        "member_integrity_checked": True,
        "semantic_schema_verified": False,
        "unnamed_first_column_semantics_verified": False,
    }


def acquire():
    records = select_csv(fetch(OFFSET, SIZE))
    members = []
    observed = set()
    for record in records:
        raw = member_bytes(record)
        identity = {"member_name_sha256": hashlib.sha256(record[0]).hexdigest(),
                    "crc32": f"{record[3]:08x}"}
        if identity["member_name_sha256"] in observed:
            raise ValueError("duplicate original CSV member identity")
        members.append(pinned_structure(raw, identity))
        observed.add(identity["member_name_sha256"])
    if observed != set(PINNED_CSV_MEMBERS):
        raise ValueError("incomplete pinned original CSV member set")
    return {"evidence_class": "PINNED_ORIGINAL_CSV_MEMBER_STRUCTURE_ONLY",
            "members": members, "archive_bytes_checked": False,
            "semantic_schema_verified": False,
            "scientific_admitted": False, "original_asset_admitted": False}


if __name__ == "__main__":
    print(json.dumps(acquire(), sort_keys=True))
