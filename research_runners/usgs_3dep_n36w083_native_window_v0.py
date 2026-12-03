# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline replay of one native USGS TIFF block, never the full staged tile."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT = ("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/"
        "n36w083/USGS_13_n36w083")
ETAG = '"2d0ed9c4dd7468f1ee30798073c9dae9-92"'
OBJECT_BYTES = 481_732_380
HEADER = (262_144, "0005ca25328639c4302a68d66b5f8da3b76212bcdaeb4b283f37c361118e7264")
BLOCK = (778_608, "6e5152ef009ea013861eb33751c346006cdb9f6361f488db6ca9a9aaee82b92b")
METADATA = (14_525, "13212e6f08736693e77d3e5e19f99e8559ec3797e77c9e7a916134dc7cd2cde8")
BLOCK_OFFSET = 271_155_171
CROP = (6545, 4170, 96, 96)
PIXELS = "5b727da5ae3dd66816fea4cc5eca6af2b38d303f0b01441fce2a6678dadcf9fe"


def verified(path, size_digest):
    size, digest = size_digest
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError("unexpected source size or SHA-256")
    return raw


def window_block(window):
    x, y, w, h = window
    if w < 1 or h < 1 or not (0 <= x < x + w <= 10812 and 0 <= y < y + h <= 10812):
        raise ValueError("invalid native pixel window")
    if x // 512 != (x + w - 1) // 512 or y // 512 != (y + h - 1) // 512:
        raise ValueError("window requires data outside one authenticated TIFF block")
    return y // 512 * 22 + x // 512


def span(header):
    if header[:4] != b"II*\0":
        raise ValueError("expected little-endian classic TIFF")
    ifd, = struct.unpack_from("<I", header, 4)
    if ifd != 192:
        raise ValueError("unexpected primary IFD")
    count, = struct.unpack_from("<H", header, ifd)
    if count != 20:
        raise ValueError("unexpected TIFF tag count")
    entries = {
        tag: (kind, n, value)
        for tag, kind, n, value in (
            struct.unpack_from("<HHII", header, ifd + 2 + i * 12) for i in range(count)
        )
    }
    index = window_block(CROP)
    offsets, counts = entries[324], entries[325]
    if offsets[:2] != (4, 484) or counts[:2] != (4, 484):
        raise ValueError("unexpected TIFF block index")
    offset, = struct.unpack_from("<I", header, offsets[2] + index * 4)
    size, = struct.unpack_from("<I", header, counts[2] + index * 4)
    if (offset, size) != (BLOCK_OFFSET, BLOCK[0]):
        raise ValueError("unexpected TIFF block span")
    return offset


def inspect(header_path, block_path, metadata_path):
    header = verified(header_path, HEADER)
    block = verified(block_path, BLOCK)
    metadata = ET.fromstring(verified(metadata_path, METADATA))
    title = metadata.findtext(".//citation/citeinfo/title")
    datum = metadata.findtext(".//altdatum")
    if (title, datum, metadata.findtext(".//altunits")) != (
        "USGS 1/3 Arc Second n36w083 20220512", "North American Vertical Datum of 1988", "meters"
    ):
        raise ValueError("unexpected source product or elevation datum/units")
    offset = span(header)
    # Only the authenticated block and prefix are populated in this temporary
    # logical file. Never read or translate a window crossing its block.
    from osgeo import gdal
    import numpy as np
    gdal.UseExceptions()
    with TemporaryDirectory() as work:
        path = Path(work) / "sparse.tif"
        with path.open("wb") as stream:
            stream.write(header)
            stream.seek(offset)
            stream.write(block)
            stream.truncate(OBJECT_BYTES)
        dataset = gdal.Open(str(path))
        band = dataset.GetRasterBand(1)
        if (dataset.RasterXSize, dataset.RasterYSize, dataset.RasterCount,
                dataset.GetSpatialRef().GetAuthorityCode(None), band.GetBlockSize(),
                band.GetNoDataValue(), band.DataType) != (
                    10812, 10812, 1, "4269", [512, 512], -999999.0, gdal.GDT_Float32
                ):
            raise ValueError("unexpected raster contract")
        data = band.ReadAsArray(*CROP)
        geo = dataset.GetGeoTransform()
        band = dataset = None
    if data.shape != (96, 96) or not np.isfinite(data).all() or (data == -999999).any():
        raise ValueError("invalid raster values in bounded window")
    digest = sha256(data.astype("<f4").tobytes()).hexdigest()
    if digest != PIXELS:
        raise ValueError("decoded native window hash mismatch")
    x, y, w, h = CROP
    return {
        "tiff_url": ROOT + ".tif", "metadata_url": ROOT + ".xml", "object_bytes": OBJECT_BYTES,
        "range_bytes": [HEADER[0], BLOCK[0]], "etag": ETAG, "product": title,
        "pixel_window_xywh": list(CROP), "horizontal_epsg": 4269, "vertical_datum": datum,
        "unit": "m", "valid_cells": int(data.size), "nodata_cells": 0,
        "bbox_wsen": [geo[0] + x * geo[1], geo[3] + (y + h) * geo[5],
                      geo[0] + (x + w) * geo[1], geo[3] + y * geo[5]],
        "minimum_m": round(float(data.min()), 3), "maximum_m": round(float(data.max()), 3),
        "median_m": round(float(np.median(data)), 3), "decoded_float32_le_sha256": digest,
        "use": "one native terrain context window; no flood depth, exposure or event inference",
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("header", "block", "metadata"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    print(json.dumps(inspect(args.header, args.block, args.metadata), indent=2, allow_nan=False))
