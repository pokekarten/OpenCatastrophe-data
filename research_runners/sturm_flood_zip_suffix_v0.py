# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Bounded original STURM-Flood ZIP suffix canary; no member extraction."""
from __future__ import annotations

import hashlib
import json
import struct
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from research_runners.sturm_flood_metadata_preflight_v0 import FILE_SIZE, FILE_URL

LIMIT = 65557  # maximum classic ZIP EOCD plus comment
START = FILE_SIZE - LIMIT
END = FILE_SIZE - 1


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("redirect rejected")


def inspect_suffix(raw: bytes, *, status: int, url: str, headers) -> dict:
    if status != 206 or url != FILE_URL:
        raise ValueError("exact original HTTP 206 required")
    if headers.get("Content-Range") != f"bytes {START}-{END}/{FILE_SIZE}":
        raise ValueError("incorrect range")
    if headers.get("Content-Length") not in (None, str(LIMIT)):
        raise ValueError("incorrect content length")
    if headers.get("Content-Encoding", "identity").lower() != "identity":
        raise ValueError("unexpected content encoding")
    if len(raw) != LIMIT:
        raise ValueError("incorrect suffix length")
    matches = []
    pos = raw.find(b"PK\x05\x06")
    while pos >= 0:
        if pos + 22 <= len(raw):
            fields = struct.unpack_from("<4s4H2IH", raw, pos)
            if pos + 22 + fields[-1] == len(raw):
                matches.append((pos, fields))
        pos = raw.find(b"PK\x05\x06", pos + 1)
    if len(matches) != 1:
        raise ValueError("missing or ambiguous ZIP EOCD")
    pos, (_, disk, cd_disk, count_disk, count, size, offset, _) = matches[0]
    if disk or cd_disk or count_disk != count or not count:
        raise ValueError("unsupported multipart or empty ZIP")
    if count == 65535 or size == 0xffffffff or offset == 0xffffffff:
        raise ValueError("ZIP64 requires separate reviewed parser")
    if not size or offset + size != START + pos or size < count * 46:
        raise ValueError("inconsistent central directory bounds")
    return {
        "evidence_class": "ORIGINAL_ZIP_SUFFIX_ONLY",
        "suffix_bytes": LIMIT,
        "suffix_sha256": hashlib.sha256(raw).hexdigest(),
        "directory_claim_members": count,
        "directory_claim_size": size,
        "directory_claim_offset": offset,
        "archive_bytes_checked": False,
        "member_bytes_checked": False,
        "scientific_admitted": False,
        "original_asset_admitted": False,
    }


def acquire() -> dict:
    opener = build_opener(ProxyHandler({}), NoRedirect())
    request = Request(FILE_URL, headers={
        "Range": f"bytes={START}-{END}", "Accept-Encoding": "identity",
        "User-Agent": "OpenCatastrophe-data/0.1 bounded research canary",
    })
    with opener.open(request, timeout=30) as response:
        if response.status != 206 or response.geturl() != FILE_URL:
            raise ValueError("server did not honor exact bounded request")
        if response.headers.get("Content-Range") != f"bytes {START}-{END}/{FILE_SIZE}":
            raise ValueError("unexpected range before body read")
        if response.headers.get("Content-Length") not in (None, str(LIMIT)):
            raise ValueError("unexpected length before body read")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("unexpected encoding before body read")
        return inspect_suffix(response.read(LIMIT + 1), status=response.status,
                              url=response.geturl(), headers=response.headers)


if __name__ == "__main__":
    print(json.dumps(acquire(), sort_keys=True))
