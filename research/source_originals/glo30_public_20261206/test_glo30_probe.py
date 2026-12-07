# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import struct
import hashlib
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path
from glo30_probe import inspect_tiff, acquire

class TestProbe(unittest.TestCase):
    def fixture(self, width=3600, height=3600, order='<'):
        return (b'II' if order=='<' else b'MM')+struct.pack(order+'HIH',42,8,2)+b''.join(struct.pack(order+'HHII',tag,4,1,n) for tag,n in [(256,width),(257,height)])+b'\0'*4
    def check_bytes(self, data):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tile.tif';p.write_bytes(data);return inspect_tiff(p)
    def test_little_endian(self): self.assertEqual(self.check_bytes(self.fixture())['width'],3600)
    def test_big_endian(self): self.assertEqual(self.check_bytes(self.fixture(order='>'))['height'],3600)
    def test_missing_height_tag_is_validation_error(self):
        data = (b'II' + struct.pack('<HIH', 42, 8, 1)
                + struct.pack('<HHII', 256, 4, 1, 3600) + b'\0'*4)
        with self.assertRaisesRegex(ValueError, 'Missing required TIFF tag 257'):
            self.check_bytes(data)
    def test_missing_width_tag_is_validation_error(self):
        data = (b'II' + struct.pack('<HIH', 42, 8, 1)
                + struct.pack('<HHII', 257, 4, 1, 3600) + b'\0'*4)
        with self.assertRaisesRegex(ValueError, 'Missing required TIFF tag 256'):
            self.check_bytes(data)
    def test_reject_90m(self):
        with self.assertRaises(ValueError): self.check_bytes(self.fixture(1200,1200))
    def test_reject_html(self):
        with self.assertRaises(ValueError): self.check_bytes(b'<html>error</html>')
    def test_reject_truncated(self):
        with self.assertRaises(ValueError): self.check_bytes(self.fixture()[:-5])

class FakeResponse:
    def __init__(self, data, url, declared=None):
        self.data = data
        self.url = url
        self.headers = {'Content-Length': str(declared if declared is not None else len(data))}
        self.pos = 0
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def geturl(self): return self.url
    def read(self, n):
        chunk = self.data[self.pos:self.pos+n]
        self.pos += len(chunk)
        return chunk

class TestBoundedAcquisition(unittest.TestCase):
    def check(self, data, limit, declared=None, redirected=False):
        url = 'https://example.test/tile'
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'tile'
            response = FakeResponse(data, url + '/redirect' if redirected else url, declared)
            with patch('glo30_probe.urllib.request.urlopen', return_value=response):
                try:
                    result = acquire(url, p, limit)
                    return result, p.exists()
                except ValueError as exc:
                    return str(exc), p.exists()

    def test_hash_and_complete_file(self):
        result, exists = self.check(b'abc', 10)
        self.assertTrue(exists)
        self.assertEqual(result['sha256'], hashlib.sha256(b'abc').hexdigest())

    def test_reject_oversized_stream_and_clean_up(self):
        error, exists = self.check(b'abcdef', 4, declared=4)
        self.assertIn('exceeds limit', error)
        self.assertFalse(exists)

    def test_reject_truncated_response_and_clean_up(self):
        error, exists = self.check(b'abc', 10, declared=5)
        self.assertIn('Incomplete', error)
        self.assertFalse(exists)

    def test_reject_empty_response_and_clean_up(self):
        error, exists = self.check(b'', 10)
        self.assertIn('Empty response', error)
        self.assertFalse(exists)

    def test_reject_empty_declared_zero_and_clean_up(self):
        error, exists = self.check(b'', 10, declared=0)
        self.assertIn('Empty response', error)
        self.assertFalse(exists)

    def test_reject_redirect_and_clean_up(self):
        error, exists = self.check(b'abc', 10, redirected=True)
        self.assertIn('redirect', error)
        self.assertFalse(exists)

if __name__=='__main__': unittest.main()
