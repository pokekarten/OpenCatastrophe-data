# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline, exact-release metadata preflight for STURM-Flood.

Accepts a local Zenodo record JSON; never downloads or deserializes assets.
Matching publisher metadata is not evidence of actual archive bytes or admission.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

MAX_METADATA_BYTES = 256 * 1024
RECORD_ID = 12748983
DOI = "10.5281/zenodo.12748983"
FILE_SIZE = 3985215183
FILE_MD5 = "md5:0e4172e74a4cf2e4c608c14d1588d1d9"
FILE_URL = "https://zenodo.org/api/records/12748983/files/Dataset.zip/content"


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _object(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("expected JSON object")
    return value


def audit_metadata(data: bytes) -> dict[str, object]:
    if not data or len(data) > MAX_METADATA_BYTES:
        raise ValueError("empty or oversized metadata")
    record = _object(json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs))
    metadata = _object(record.get("metadata"))
    license_data = _object(metadata.get("license"))
    if (
        type(record.get("id")) is not int or record["id"] != RECORD_ID
        or record.get("doi") != DOI or metadata.get("doi") != DOI
        or metadata.get("title") != "STURM-Flood"
        or metadata.get("version") != "1.0.0"
        or metadata.get("access_right") != "open"
        or license_data.get("id") != "cc-by-4.0"
    ):
        raise ValueError("record identity, version, access or licence differs")
    files = record.get("files")
    if not isinstance(files, list) or len(files) != 1:
        raise ValueError("expected exactly one archive")
    asset = _object(files[0])
    links = _object(asset.get("links"))
    if (
        asset.get("key") != "Dataset.zip"
        or type(asset.get("size")) is not int or asset["size"] != FILE_SIZE
        or asset.get("checksum") != FILE_MD5
        or links.get("self") != FILE_URL
    ):
        raise ValueError("archive identity, size, checksum or URL differs")
    return {
        "evidence_class": "STURM_FLOOD_METADATA_ONLY",
        "doi": DOI,
        "version": "1.0.0",
        "publisher_license": "CC-BY-4.0",
        "publisher_file_size": FILE_SIZE,
        "publisher_file_md5": FILE_MD5,
        "metadata_sha256": hashlib.sha256(data).hexdigest(),
        "archive_bytes_checked": False,
        "upstream_rights_reviewed": False,
        "scientific_admitted": False,
        "original_asset_admitted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    args = parser.parse_args()
    try:
        with args.metadata.open("rb") as stream:
            receipt = audit_metadata(stream.read(MAX_METADATA_BYTES + 1))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "STURM-Flood metadata preflight rejected input\n")
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
