# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded acquisition of one public GLO-30 tile; never publishes raw bytes."""
import hashlib
import json
import struct
import tempfile
import urllib.request
from pathlib import Path

BASE = 'https://copernicus-dem-30m.s3.amazonaws.com/'
TILE = 'Copernicus_DSM_COG_10_N48_00_E011_00_DEM'
LIMIT = 80 * 1024 * 1024


def acquire(url, path, limit):
    """Stream a bounded response and remove incomplete files on any failure."""
    digest = hashlib.sha256()
    count = 0
    try:
        with urllib.request.urlopen(url, timeout=30) as response, path.open('wb') as out:
            if response.geturl() != url:
                raise ValueError('Unexpected redirect')
            declared = response.headers.get('Content-Length')
            if declared is not None and int(declared) > limit:
                raise ValueError('Declared size exceeds limit')
            while chunk := response.read(65536):
                count += len(chunk)
                if count > limit:
                    raise ValueError('Downloaded size exceeds limit')
                digest.update(chunk)
                out.write(chunk)
            if count == 0:
                raise ValueError('Empty response')
            if declared is not None and count != int(declared):
                raise ValueError('Incomplete response')
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return {'size_bytes': count, 'sha256': digest.hexdigest()}


def inspect_tiff(path):
    """Check classic TIFF header and dimensions, not raster pixel semantics."""
    with path.open('rb') as f:
        header = f.read(8)
        if len(header) != 8 or header[:2] not in (b'II', b'MM'):
            raise ValueError('Invalid TIFF header')
        order = '<' if header[:2] == b'II' else '>'
        magic, offset = struct.unpack(order + 'HI', header[2:])
        if magic != 42 or not 8 <= offset <= path.stat().st_size - 2:
            raise ValueError('Not a valid classic TIFF IFD')
        f.seek(offset)
        n = struct.unpack(order + 'H', f.read(2))[0]
        if n > 1024 or offset + 2 + 12*n + 4 > path.stat().st_size:
            raise ValueError('Invalid IFD size')
        tags = {}
        for _ in range(n):
            tag, typ, count, value = struct.unpack(order+'HHI4s', f.read(12))
            if tag in tags:
                raise ValueError('Duplicate TIFF tag')
            tags[tag] = (typ, count, value)
        def scalar(tag):
            if tag not in tags:
                raise ValueError(f'Missing required TIFF tag {tag}')
            typ, count, value = tags[tag]
            if count != 1 or typ not in (3, 4):
                raise ValueError('Invalid scalar tag')
            return struct.unpack(order+('H' if typ == 3 else 'I'), value[:2] if typ == 3 else value)[0]
        width, height = scalar(256), scalar(257)
        if (width, height) != (3600, 3600):
            raise ValueError('Unexpected N48 tile dimensions')
        return {'width': width, 'height': height, 'geokey_tag_present': 34735 in tags,
                'pixel_qc': 'NOT_RUN', 'vertical_datum_verified': False}


def main():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        tile_list = root / 'tileList.txt'
        list_receipt = acquire(BASE+'tileList.txt', tile_list, 4*1024*1024)
        if TILE not in tile_list.read_text(encoding='utf-8').splitlines():
            raise ValueError('Exact tile not listed')
        url = BASE+TILE+'/'+TILE+'.tif'
        path = root / 'original.tif'
        receipt = acquire(url, path, LIMIT)
        print(json.dumps({'source_id':'copernicus.dem.glo-30','url':url,
              'tile_list':list_receipt,'original':receipt,'structural_qc':inspect_tiff(path),
              'license_url':'https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf',
              'admission':'NOT_ADMITTED','neon':'NOT_ATTEMPTED'}, sort_keys=True))


if __name__ == '__main__':
    main()
