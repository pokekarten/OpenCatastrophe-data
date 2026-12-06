# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import struct
import tempfile
import unittest
from pathlib import Path
from glo30_probe import inspect_tiff

class TestProbe(unittest.TestCase):
    def fixture(self, width=3600, height=3600, order='<'):
        return (b'II' if order=='<' else b'MM')+struct.pack(order+'HIH',42,8,2)+b''.join(struct.pack(order+'HHII',tag,4,1,n) for tag,n in [(256,width),(257,height)])+b'\0'*4
    def check_bytes(self, data):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tile.tif';p.write_bytes(data);return inspect_tiff(p)
    def test_little_endian(self): self.assertEqual(self.check_bytes(self.fixture())['width'],3600)
    def test_big_endian(self): self.assertEqual(self.check_bytes(self.fixture(order='>'))['height'],3600)
    def test_reject_90m(self):
        with self.assertRaises(ValueError): self.check_bytes(self.fixture(1200,1200))
    def test_reject_html(self):
        with self.assertRaises(ValueError): self.check_bytes(b'<html>error</html>')
    def test_reject_truncated(self):
        with self.assertRaises(ValueError): self.check_bytes(self.fixture()[:-5])

if __name__=='__main__': unittest.main()
