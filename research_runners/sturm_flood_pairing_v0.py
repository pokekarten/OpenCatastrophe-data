# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pair image/mask directory records; print aggregates, never member names."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

from research_runners.sturm_flood_csv_members_v0 import DIRECTORY_SHA, fetch, member_bytes
from research_runners.sturm_flood_zip_directory_v0 import COUNT, OFFSET, SIZE, inspect_directory

PATH = re.compile(rb"Dataset/Sentinel([12])/(Floodmaps|S[12])/(EMSR[0-9]+_[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+)\.tif")
EXPECTED = {"1": 21602, "2": 2675}


def indexed_pairs(raw: bytes, *, offset=OFFSET, size=SIZE, count=COUNT, digest=DIRECTORY_SHA):
    proof = inspect_directory(raw, offset=offset, count=count, size=size)
    if proof["directory_sha256"] != digest:
        raise ValueError("directory identity drift")
    records, invalid = {}, 0
    pos = 0
    for _ in range(count):
        fields = struct.unpack_from("<6H3I5H2I", raw, pos + 4)
        flags, method = fields[2:4]
        crc, packed, unpacked, n, extra, comment = fields[6:12]
        name = raw[pos + 46:pos + 46 + n]
        pos += 46 + n + extra + comment
        if not name.lower().endswith((b".tif", b".tiff")):
            continue
        match = PATH.fullmatch(name)
        if not match:
            invalid += 1
            continue
        sensor, folder, stem = match.groups()
        if folder not in (b"Floodmaps", b"S" + sensor):
            invalid += 1
            continue
        roles = records.setdefault((sensor.decode(), stem.decode()), {})
        role = "mask" if folder == b"Floodmaps" else "image"
        roles.setdefault(role, []).append((name, flags, method, crc, packed, unpacked, fields[15]))
    return proof, records, invalid


def report(proof, records, invalid):
    counts, activations, inventory = {}, {}, []
    for sensor in EXPECTED:
        grouped = {stem: roles for (s, stem), roles in records.items() if s == sensor}
        summary = Counter({"matched_pairs": 0, "unpaired_stems": 0, "ambiguous_stems": 0})
        activations[sensor] = set()
        for stem, roles in sorted(grouped.items()):
            if any(len(entries) != 1 for entries in roles.values()):
                summary["ambiguous_stems"] += 1
            elif set(roles) != {"image", "mask"}:
                summary["unpaired_stems"] += 1
            else:
                summary["matched_pairs"] += 1
                activations[sensor].add(stem.split("_", 1)[0])
                inventory.append([sensor, stem] + [list(roles[k][0][1:]) for k in ("image", "mask")])
        counts[sensor] = dict(summary, activations=len(activations[sensor]))
    complete = not invalid and all(
        counts[s]["matched_pairs"] == n and not counts[s]["unpaired_stems"]
        and not counts[s]["ambiguous_stems"] for s, n in EXPECTED.items())
    return {
        "evidence_class": "ORIGINAL_ZIP_DIRECTORY_PAIRING_ONLY",
        "directory_sha256": proof["directory_sha256"],
        "pair_membership_sha256": hashlib.sha256(
            json.dumps(inventory, separators=(",", ":"), ensure_ascii=True).encode("ascii")
        ).hexdigest(),
        "counts_by_sensor": counts,
        "activations_union": len(activations["1"] | activations["2"]),
        "activations_shared": len(activations["1"] & activations["2"]),
        "invalid_tiff_paths": invalid,
        "complete_pairing": complete,
        "member_bytes_checked": False,
        "scientific_admitted": False,
        "original_asset_admitted": False,
    }


def sample_geotiff(records, read=fetch):
    """Check one deterministic original Sentinel-1 pair; requires local GDAL."""
    cap = 512 * 1024
    key, roles = min((key, roles) for key, roles in records.items()
                     if key[0] == "1" and set(roles) == {"image", "mask"}
                     and all(len(r) == 1 and 0 < r[0][4] <= cap
                             and 0 < r[0][5] <= cap for r in roles.values()))

    def bounded_read(start, length):
        if not 0 < length <= cap:
            raise ValueError("sample exceeds read cap")
        return read(start, length)

    result, info = {}, {}
    with tempfile.TemporaryDirectory(prefix="sturm-pair-") as tmp:
        for role in ("image", "mask"):
            raw = member_bytes(roles[role][0], read=bounded_read)
            path = Path(tmp) / (role + ".tif")
            path.write_bytes(raw)
            info[role] = data = json.loads(subprocess.check_output(
                ["gdalinfo", "-json", str(path)], timeout=15))
            result[role] = {"raw_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                            "band_types": [b["type"] for b in data["bands"]],
                            "nodata": [b.get("noDataValue") for b in data["bands"]]}
        image, mask = info["image"], info["mask"]
        if (image["size"] != [128, 128] or len(image["bands"]) != 2 or len(mask["bands"]) != 1
                or any(image[k] != mask[k] for k in ("size", "geoTransform", "coordinateSystem"))
                or image["geoTransform"][1:3] != [10, 0] or image["geoTransform"][4:6] != [0, -10]):
            raise ValueError("sample grid/bands do not match")
        values = subprocess.check_output(
            ["gdal_translate", "-q", "-of", "XYZ", str(path), "/vsistdout/"],
            text=True, timeout=15).splitlines()
        if len(values) != 128 * 128:
            raise ValueError("mask sample pixel count mismatch")
        codes = sorted({int(line.split()[2]) for line in values})
        result.update(
            sensor="1", stem_sha256=hashlib.sha256(key[1].encode("ascii")).hexdigest(),
            size=image["size"], pixel_size_m=10, matched_grid=True,
            crs_description=image["coordinateSystem"]["wkt"].splitlines()[0],
            mask_codes_observed=codes, member_bytes_checked=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, help="Local copy of the exact pinned central directory")
    parser.add_argument("--sample-geotiff", action="store_true", help="Also read one original pair using local GDAL")
    args = parser.parse_args()
    if args.directory:
        with args.directory.open("rb") as f:
            raw = f.read(SIZE + 1)
    else:
        raw = fetch(OFFSET, SIZE)
    indexed = indexed_pairs(raw)
    result = report(*indexed)
    if args.sample_geotiff and result["complete_pairing"]:
        result["original_pair_sample"] = sample_geotiff(indexed[1])
    print(json.dumps(result, sort_keys=True))
    return 0 if result["complete_pairing"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
