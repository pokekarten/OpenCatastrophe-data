# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import struct
import unittest

from research_runners.sturm_flood_zip_suffix_v0 import (
    END, FILE_SIZE, FILE_URL, LIMIT, START, inspect_suffix,
)


def sample():
    return b"x" * (LIMIT - 22) + struct.pack(
        "<4s4H2IH", b"PK\x05\x06", 0, 0, 2, 2, 100, END - 21 - 100, 0
    )


class SturmZipSuffixTest(unittest.TestCase):
    def audit(self, raw=None, **changes):
        args = {
            "status": 206, "url": FILE_URL,
            "headers": {"Content-Range": f"bytes {START}-{END}/{FILE_SIZE}",
                        "Content-Length": str(LIMIT)},
        }
        args.update(changes)
        return inspect_suffix(sample() if raw is None else raw, **args)

    def test_receipt(self):
        result = self.audit()
        self.assertEqual(result["directory_claim_members"], 2)
        self.assertFalse(result["member_bytes_checked"])
        self.assertFalse(result["scientific_admitted"])

    def test_transport(self):
        for changes in ({"status": 200}, {"url": "https://example.org"},
                        {"headers": {}}, {"headers": {
                            "Content-Range": f"bytes {START}-{END}/{FILE_SIZE}",
                            "Content-Encoding": "gzip"}}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.audit(**changes)

    def test_corrupt_suffix(self):
        for raw in (b"", sample()[:-1], b"x" * LIMIT, sample() + b"x"):
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                self.audit(raw)

    def test_directory_bounds(self):
        raw = bytearray(sample())
        struct.pack_into("<I", raw, LIMIT - 6, 1)
        with self.assertRaises(ValueError):
            self.audit(bytes(raw))

    def test_zip64_rejected(self):
        raw = bytearray(sample())
        struct.pack_into("<HH", raw, LIMIT - 14, 65535, 65535)
        with self.assertRaises(ValueError):
            self.audit(bytes(raw))


if __name__ == "__main__":
    unittest.main()
