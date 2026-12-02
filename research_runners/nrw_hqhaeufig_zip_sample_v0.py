# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline, exact-member NRW flood-depth GeoTIFF sample; no model admission."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

ARCHIVE_SIZE = 1962764228
SUFFIX_SIZE, WINDOW_SIZE = 65557, 16384
SUFFIX_SHA = "d7a79187b460918bda0e04f2c84154a2ea6def61c51ec9ba588b7f2c44fff52e"
WINDOW_SHA = "eecfccdf6e58e1bef6d51796c49fd35aa3450b831b6edd55621033f23baae91d"
TILE_SHA = "bbba1abfe3ecea749dd46886b24b2eee32e94296daef185d93ecd8e456d9b2a7"
TILE_NAME = b"tiefen_hohew/2741942_Lohgraben_A00.tif"
TILE_OFFSET = 175077370


@dataclass(frozen=True)
class Sample:
    name: bytes
    record: tuple[int, int, int, int, int, int]
    window_size: int
    window_sha: str
    tile_sha: str
    size: tuple[int, int]


LOHGRABEN = Sample(TILE_NAME, (0, 8, 519159162, 4676, 9692, TILE_OFFSET),
                   WINDOW_SIZE, WINDOW_SHA, TILE_SHA, (390, 278))
STRUNDE = Sample(
    b"tiefen_hohew/273568_Strunde_A00.tif",
    (0, 8, 3671604426, 418950, 1331339, 148302527),
    419500, "4c0b3437fa6b6e7913f2723568d444dae945b429369f37f96db1ec9a9d970b02",
    "489d37c6b2b9937b58b7bb2d76346d48210b4ab7f90ee4aef068e4e08880c0d4", (8949, 3873))
SAMPLES = {"lohgraben": LOHGRABEN, "strunde": STRUNDE}
COLOGNE_RISK_WATERCOURSE_MEMBERS = {
    b"tiefen_hohew/2_Rhein_A00.tif", STRUNDE.name,
    b"tiefen_hohew/273566_Frankenforstbach_System_A00.tif",
    b"tiefen_hohew/273688_Mutzbach_A00.tif",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def inspect(suffix, window, sample=LOHGRABEN):
    if (len(suffix), digest(suffix), len(window), digest(window)) != (
            SUFFIX_SIZE, SUFFIX_SHA, sample.window_size, sample.window_sha):
        raise ValueError("original range identity or size drift")
    sig, disk, directory_disk, local_count, count, size, offset, comment = struct.unpack_from(
        "<4s4H2IH", suffix, len(suffix) - 22)
    if (sig, disk, directory_disk, local_count, count, size, offset, comment) != (
            b"PK\x05\x06", 0, 0, 717, 717, 58853, 1962705353, 0):
        raise ValueError("original EOCD drift")
    p, names, extensions, tile = offset - (ARCHIVE_SIZE - len(suffix)), set(), Counter(), None
    for _ in range(count):
        if suffix[p:p + 4] != b"PK\x01\x02":
            raise ValueError("invalid central directory signature")
        fields = struct.unpack_from("<6H3I5H2I", suffix, p + 4)
        flags, method = fields[2:4]
        crc, packed, raw, n, extra, c = fields[6:12]
        name = suffix[p + 46:p + 46 + n]
        p += 46 + n + extra + c
        if not name or name in names or p > len(suffix) - 22:
            raise ValueError("invalid original member bounds")
        names.add(name)
        extensions[Path(name.decode("utf-8" if flags & 0x800 else "cp437")).suffix.lower()] += 1
        if name == sample.name:
            tile = flags, method, crc, packed, raw, fields[15]
    if (p != len(suffix) - 22 or tile != sample.record
            or not COLOGNE_RISK_WATERCOURSE_MEMBERS <= names):
        raise ValueError("unexpected archive inventory or tile record")
    sig, _, flags, method, _, _, crc, packed, raw, n, extra = struct.unpack_from(
        "<4s5H3I2H", window)
    start = 30 + n + extra
    if (sig, flags, method, crc, packed, raw) != (b"PK\x03\x04", *tile[:5]) or (
            window[30:30 + n] != sample.name or start + packed > len(window)):
        raise ValueError("local header does not match the directory")
    stream = zlib.decompressobj(-15)
    out = stream.decompress(window[start:start + packed], raw + 1)
    if (not stream.eof or stream.unused_data or stream.unconsumed_tail
            or len(out) != raw or zlib.crc32(out) != crc or digest(out) != sample.tile_sha):
        raise ValueError("member CRC, size or digest drift")
    return dict(sorted(extensions.items())), out


def gdal_profile(raw, sample=LOHGRABEN):
    with tempfile.TemporaryDirectory(prefix="nrw-tile-") as tmp:
        path = Path(tmp) / "tile.tif"
        path.write_bytes(raw)
        j = json.loads(subprocess.check_output(
            ["gdalinfo", "-json", "-mm", str(path)], timeout=15))
    b, t = j["bands"][0], j["geoTransform"]
    if (j["driverShortName"] != "GTiff" or len(j["bands"]) != 1
            or 'ID["EPSG",25832]' not in j["coordinateSystem"]["wkt"]
            or t[1:3] != [1, 0] or t[4:6] != [0, -1]
            or tuple(j["size"]) != sample.size or b["type"] != "Float32" or b["noDataValue"] != 0):
        raise ValueError("raster schema drift")
    return {"size": j["size"], "crs": "EPSG:25832", "resolution_m": [1, 1],
            "bounds_25832": [t[0], t[3] - j["size"][1], t[0] + j["size"][0], t[3]],
            "bands": 1, "type": b["type"], "nodata": b["noDataValue"],
            "unit": b.get("unit"), "raw_sample_min": b["computedMin"],
            "raw_sample_max": b["computedMax"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suffix", required=True, type=Path)
    parser.add_argument("--tile-window", required=True, type=Path)
    parser.add_argument("--sample", choices=SAMPLES, default="lohgraben")
    args = parser.parse_args()
    sample = SAMPLES[args.sample]
    with args.suffix.open("rb") as f, args.tile_window.open("rb") as w:
        inventory, raw = inspect(f.read(SUFFIX_SIZE + 1), w.read(sample.window_size + 1), sample)
    print(json.dumps({"zip_members_by_extension": inventory, "tile_sha256": digest(raw),
                      "sample": gdal_profile(raw, sample), "sample_id": args.sample,
                      "cologne_listed_watercourse_members": len(COLOGNE_RISK_WATERCOURSE_MEMBERS), "archive_complete": False,
                      "model_admission": False}, sort_keys=True))


if __name__ == "__main__":
    main()
