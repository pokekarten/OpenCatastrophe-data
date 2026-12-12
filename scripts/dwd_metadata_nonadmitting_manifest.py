#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Non-admitting local SHA256 inventory for bounded DWD station metadata ZIPs.

No download, source admission, rights inference, or original-byte persistence.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import zipfile

MAX_BYTES = 30000
MAX_MEMBERS = 32
MAX_MEMBER_BYTES = 200000
MAX_TOTAL_UNCOMPRESSED_BYTES = 400000


def inspect(path: Path):
    # Never follow a caller-supplied symlink into an unreviewed local file.
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular non-symlink archive required")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("archive exceeds byte limit")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    members = []
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_MEMBERS:
            raise ValueError("too many members")
        seen_names = set()
        total_uncompressed = 0
        for item in infos:
            name = item.filename
            if (not name or name.startswith("/") or "\\" in name or ":" in name
                    or any(p in ("", ".", "..") for p in name.split("/"))):
                raise ValueError("unsafe member name")
            if name in seen_names:
                raise ValueError("duplicate ZIP member name")
            seen_names.add(name)
            mode = (item.external_attr >> 16) & 0xffff
            if stat.S_IFMT(mode) and not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                raise ValueError("unsafe member type")
            if item.flag_bits & 1 or item.compress_type not in (0, 8):
                raise ValueError("unsupported ZIP encryption/compression")
            if item.file_size > MAX_MEMBER_BYTES:
                raise ValueError("oversized member")
            total_uncompressed += item.file_size
            if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
                raise ValueError("archive expansion limit")
            with archive.open(item) as f:
                h = hashlib.sha256()
                size = 0
                while chunk := f.read(8192):
                    size += len(chunk)
                    if size > MAX_MEMBER_BYTES:
                        raise ValueError("member expansion limit")
                    h.update(chunk)
            members.append({"name": name, "size": size, "sha256": h.hexdigest()})
    return {"archive_size": path.stat().st_size, "archive_sha256": digest,
            "members": members, "historical_identity_verified": False,
            "model_input_approved": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archives", nargs="+", type=Path)
    args = parser.parse_args()
    # Keep one result per input. Basename-keyed mappings silently discarded
    # metadata archives with the same filename from different station folders.
    print(json.dumps([{"path": str(x), **inspect(x)} for x in args.archives],
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
