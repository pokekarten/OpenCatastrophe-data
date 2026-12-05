# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline, single-snapshot schema gate for the already captured DWD KONRAD3D archive."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import xml.etree.ElementTree as ET

ARCHIVE_BYTES = 8_792_122
ARCHIVE_SHA256 = "d573694526df63d2233bafa21176510c0336b23c30bb36c84f60155b76e188aa"
MEMBER = "KONRAD3D_20190401T193500.xml"
REFERENCE = "2019-04-01T19:35:00Z"
MAX_XML_BYTES = 2 * 1024 * 1024
MAX_FEATURES = 2_000
MAX_MEMBERS = 9_000
MAX_MEMBER_BYTES_TOTAL = 225 * 1024 * 1024
IDENTIFIER = re.compile(r"[0-9]{1,30}")


def one(parent, path):
    nodes = parent.findall(path)
    if len(nodes) != 1:
        raise ValueError(f"expected exactly one {path}")
    return nodes[0]


def check_snapshot(raw: bytes) -> dict:
    """Verify one fixed-time XML frame; never return locations, IDs or raw data."""
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_XML_BYTES:
        raise ValueError("XML snapshot outside byte budget")
    # UTF-8 only; refuse DTDs/entities before parsing untrusted XML.
    decoded = raw.decode("utf-8")
    if "\x00" in decoded or re.search(r"<!\s*(?:DOCTYPE|ENTITY)", decoded, re.I):
        raise ValueError("XML DTD or entity declarations are not allowed")
    try:
        root = ET.fromstring(decoded)
    except ET.ParseError as exc:
        raise ValueError("invalid snapshot XML") from exc
    if root.tag != "konrad3d" or root.get("data_model_name") != "KONRAD3D" or root.get("data_model_version") != "1.7":
        raise ValueError("unexpected archive XML model identity")
    head_ref = one(root, "./head/metadata/reference_time").text
    cells = one(root, "./cells")
    if head_ref != REFERENCE or cells.get("reference_time") != REFERENCE or cells.get("ensemble_member_id") != "0":
        raise ValueError("snapshot reference-time or analysis-member mismatch")
    if not 0 < len(cells) <= MAX_FEATURES:
        raise ValueError("reviewed positive fixture outside feature count bounds")
    flags, seen = Counter(), set()
    for feature in cells:
        identifier = feature.get("identifier")
        if (feature.tag != "feature" or feature.get("type") != "3D_reflectivity_feature"
                or not identifier or not IDENTIFIER.fullmatch(identifier) or int(identifier) in seen):
            raise ValueError("unexpected or repeated convective-cell identity")
        seen.add(int(identifier))
        value = one(feature, "./intensity/hail_flag").text
        if value not in {"0", "1", "2", "3"}:
            raise ValueError("unknown or missing hail class; never coerce to zero")
        flags[value] += 1
    return {
        "evidence_class": "KONRAD3D_XML_SCHEMA_ONLY",
        "reference_time_utc": REFERENCE,
        "xml_schema_version": "1.7",
        "snapshot_bytes": len(raw),
        "snapshot_sha256": hashlib.sha256(raw).hexdigest(),
        "feature_count": len(cells),
        "radar_hail_flag_counts": {flag: flags[flag] for flag in "0123"},
        "ground_hail_size_observed": False,
        "independent_validation_of_lightning": False,
        "event_frequency_estimated": False,
        "model_input_approved": False,
    }


def audit_archive(raw: bytes) -> dict:
    """Allow only the previously reviewed archive; do not extract files."""
    if len(raw) != ARCHIVE_BYTES or hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("April 2019 archive byte identity mismatch")
    payload, members, size = None, 0, 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r|bz2") as archive:
        for info in archive:
            members += 1
            size += info.size
            path = PurePosixPath(info.name)
            if (members > MAX_MEMBERS or size > MAX_MEMBER_BYTES_TOTAL
                    or path.is_absolute() or ".." in path.parts or "\\" in info.name
                    or not (info.isfile() or info.isdir())):
                raise ValueError("archive member outside structural budget")
            # Reject a shadow copy of the pinned basename in any subdirectory.
            if info.isfile() and path.name == MEMBER and path.as_posix() != MEMBER:
                raise ValueError("target snapshot at unexpected archive path")
            if info.isfile() and path.as_posix() == MEMBER:
                if payload is not None or not 0 < info.size <= MAX_XML_BYTES:
                    raise ValueError("target snapshot repeated or outside byte budget")
                file = archive.extractfile(info)
                if file is None:
                    raise ValueError("target snapshot unreadable")
                with file:
                    payload = file.read(MAX_XML_BYTES + 1)
                if len(payload) != info.size:
                    raise ValueError("snapshot length mismatch")
    if payload is None:
        raise ValueError("known target snapshot not found")
    return dict(check_snapshot(payload),
                evidence_class="PINNED_SINGLE_ORIGINAL_KONRAD3D_FRAME_SCHEMA_ONLY",
                archive_sha256=ARCHIVE_SHA256, network_requests=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-archive", required=True, type=Path)
    args = parser.parse_args()
    try:
        if not args.local_archive.is_file() or args.local_archive.is_symlink():
            raise ValueError("regular non-symlink archive required")
        with args.local_archive.open("rb") as file:
            report = audit_archive(file.read(ARCHIVE_BYTES + 1))
    except (OSError, ValueError, tarfile.TarError, EOFError) as exc:
        parser.exit(2, f"BLOCKED: {type(exc).__name__}; reviewed archive/schema required\n")
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
