# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from acquire_pinned import acquire, run

class Response:
    def __init__(self, data, url): self.data, self.url = data, url
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def read(self, n): return self.data[:n]
    def geturl(self): return self.url

class AcquisitionTests(unittest.TestCase):
    URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=8665530"
    def test_exact_hash(self):
        data = b'{"data":[]}'
        self.assertEqual(acquire(self.URL, hashlib.sha256(data).hexdigest(), lambda req, timeout: Response(data, req.full_url)), data)
    def test_changed_hash(self):
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            acquire(self.URL, "0"*64, lambda req, timeout: Response(b"{}", req.full_url))
    def test_oversize(self):
        with self.assertRaisesRegex(ValueError, "oversized"):
            acquire(self.URL, "0"*64, lambda req, timeout: Response(b"x"*32769, req.full_url))
    def test_redirect(self):
        with self.assertRaisesRegex(ValueError, "redirect"):
            acquire(self.URL, "0"*64, lambda req, timeout: Response(b"{}", "https://example.org/"))
    def test_unapproved_host(self):
        with self.assertRaisesRegex(ValueError, "unapproved"):
            acquire("https://example.org/x", "0"*64, lambda req, timeout: None)
    def test_non_json_with_matching_hash(self):
        data = b"not-json"
        with self.assertRaises(json.JSONDecodeError):
            acquire(self.URL, hashlib.sha256(data).hexdigest(),
                    lambda req, timeout: Response(data, req.full_url))
    def test_array_root_with_matching_hash(self):
        data = b"[]"
        with self.assertRaisesRegex(ValueError, "unexpected JSON root"):
            acquire(self.URL, hashlib.sha256(data).hexdigest(),
                    lambda req, timeout: Response(data, req.full_url))
    def test_empty_response_with_matching_hash(self):
        data = b""
        with self.assertRaises(json.JSONDecodeError):
            acquire(self.URL, hashlib.sha256(data).hexdigest(),
                    lambda req, timeout: Response(data, req.full_url))
    def test_no_partial_output_on_failed_second_hash(self):
        with tempfile.TemporaryDirectory() as d:
            with patch("acquire_pinned.OBS_SHA", hashlib.sha256(b"{}").hexdigest()):
                with patch("acquire_pinned.PRED_SHA", "0"*64):
                    with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                        run(Path(d), lambda req, timeout: Response(b"{}", req.full_url))
            self.assertEqual(list(Path(d).iterdir()), [])

if __name__ == "__main__": unittest.main()
