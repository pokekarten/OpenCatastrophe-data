# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline TIFF signature and SHA256 preflight; NOT geospatial QC or admission."""
import argparse
import hashlib
import json
from pathlib import Path

MAX = 100 * 1024 * 1024
SIGNATURES = tuple(bytes.fromhex(x) for x in
                   ("49492a00", "4d4d002a", "49492b00", "4d4d002b"))


def inspect(path):
    p = Path(path)
    if p.is_symlink() or not p.is_file() or not 4 <= p.stat().st_size <= MAX:
        raise ValueError("unsafe path or size")
    h = hashlib.sha256()
    size = 0
    with p.open("rb") as stream:
        signature = stream.read(4)
        if signature not in SIGNATURES:
            raise ValueError("not TIFF")
        h.update(signature)
        size = 4
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(block)
            if size > MAX:
                raise ValueError("too large")
            h.update(block)
    if size != p.stat().st_size:
        raise ValueError("changed file")
    return {"bytes": size, "sha256": h.hexdigest(),
            "evidence_class": "TIFF_SIGNATURE_ONLY",
            "geospatial_qc_passed": False, "model_input_approved": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-tile", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.local_tile)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"BLOCKED: {type(exc).__name__}: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
