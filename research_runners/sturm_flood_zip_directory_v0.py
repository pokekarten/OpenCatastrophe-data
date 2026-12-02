# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Inspect the pinned original ZIP directory, without extracting any member."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import PurePosixPath
import struct
from urllib.request import ProxyHandler, Request, build_opener

from research_runners.sturm_flood_metadata_preflight_v0 import FILE_SIZE, FILE_URL
from research_runners.sturm_flood_zip_suffix_v0 import NoRedirect, acquire as suffix

OFFSET = 3980379666
SIZE = 4835495
COUNT = 48562
SUFFIX_SHA = "d1444020599f7260b5f1bd7ac596c65c98f51d5064fafe1251c8e6f2d9ace81d"


def inspect_directory(raw: bytes, *, offset: int = OFFSET, count: int = COUNT,
                      size: int = SIZE) -> dict:
    if len(raw) != size or size > SIZE or count > COUNT or count <= 0:
        raise ValueError("directory bounds mismatch")
    pos = 0
    names = set()
    offsets = set()
    extensions = Counter()
    methods = Counter()
    directories = 0
    inflated = 0
    compressed = 0
    for _ in range(count):
        if pos + 46 > size or raw[pos:pos+4] != b"PK\x01\x02":
            raise ValueError("invalid central directory header")
        (_, _, flags, method, _, _, _, packed, unpacked, n, extra,
         comment, disk, _, attrs, local) = struct.unpack_from(
            "<6H3I5H2I", raw, pos + 4)
        finish = pos + 46 + n + extra + comment
        if not n or finish > size or disk or flags & 0x2041:
            raise ValueError("invalid entry bounds, disk or encryption")
        if 0xffffffff in (packed, unpacked, local):
            raise ValueError("ZIP64 member unsupported")
        name = raw[pos+46:pos+46+n].decode(
            "utf-8" if flags & 0x800 else "cp437", errors="strict")
        parts = name.rstrip("/").split("/")
        if ("\\" in name or "\x00" in name or
                any(ord(c) < 32 or ord(c) == 127 for c in name) or
                any(p in ("", ".", "..") or ":" in p for p in parts)):
            raise ValueError("unsafe archive member path")
        canonical = name.rstrip("/")
        if canonical in names or local in offsets or local + 30 + packed > offset:
            raise ValueError("duplicate or out-of-bounds member")
        if (attrs >> 16) & 0o170000 == 0o120000:
            raise ValueError("symlink member unsupported")
        names.add(canonical)
        offsets.add(local)
        if name.endswith("/"):
            directories += 1
        else:
            ext = PurePosixPath(name).suffix.lower()
            extensions[ext if ext.isascii() and len(ext) <= 16
                       and ext[1:].isalnum() else "(other)"] += 1
        methods[str(method)] += 1
        inflated += unpacked
        compressed += packed
        pos = finish
    if pos != size:
        raise ValueError("directory not exactly consumed")
    return {
        "evidence_class": "ORIGINAL_ZIP_DIRECTORY_ONLY",
        "directory_sha256": hashlib.sha256(raw).hexdigest(),
        "directory_bytes": size,
        "directory_entries": count,
        "directory_claim_folders": directories,
        "directory_claim_files": count - directories,
        "extension_counts": dict(sorted(extensions.items())),
        "compression_method_counts": dict(sorted(methods.items())),
        "directory_claim_compressed_bytes": compressed,
        "directory_claim_uncompressed_bytes": inflated,
        "member_bytes_checked": False,
        "archive_bytes_checked": False,
        "scientific_admitted": False,
        "original_asset_admitted": False,
    }


def acquire() -> dict:
    proof = suffix()
    if (proof["suffix_sha256"], proof["directory_claim_offset"],
        proof["directory_claim_size"], proof["directory_claim_members"]) != (
            SUFFIX_SHA, OFFSET, SIZE, COUNT):
        raise ValueError("original suffix identity drift")
    end = OFFSET + SIZE - 1
    request = Request(FILE_URL, headers={
        "Range": f"bytes={OFFSET}-{end}", "Accept-Encoding": "identity",
        "User-Agent": "OpenCatastrophe-data/0.1 bounded directory research",
    })
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(request, timeout=30) as response:
        if (response.status != 206 or response.geturl() != FILE_URL or
                response.headers.get("Content-Range") != f"bytes {OFFSET}-{end}/{FILE_SIZE}" or
                response.headers.get("Content-Length") not in (None, str(SIZE)) or
                response.headers.get("Content-Encoding", "identity").lower() != "identity"):
            raise ValueError("unexpected transport before body read")
        return inspect_directory(response.read(SIZE + 1))


if __name__ == "__main__":
    print(json.dumps(acquire(), sort_keys=True))
