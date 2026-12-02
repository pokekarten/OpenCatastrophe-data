# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import struct
import unittest

from research_runners.sturm_flood_zip_directory_v0 import inspect_directory


def entry(name=b"tiles/a.tif", local=0, flags=0, attrs=0):
    return b"PK\x01\x02" + struct.pack(
        "<6H3I5H2I", 20, 20, flags, 8, 0, 0, 0, 20, 40,
        len(name), 0, 0, 0, 0, attrs, local) + name


def audit(raw, count=1):
    return inspect_directory(raw, offset=1000, count=count, size=len(raw))


class DirectoryTest(unittest.TestCase):
    def test_inventory(self):
        r = audit(entry() + entry(b"labels/b.png", local=100), 2)
        self.assertEqual(r["extension_counts"], {".png": 1, ".tif": 1})
        self.assertFalse(r["member_bytes_checked"])
        self.assertFalse(r["scientific_admitted"])

    def test_paths(self):
        for name in (b"../a", b"/a", b"C:/a", b"a\\b", b"a\x00b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit(entry(name))

    def test_duplicates(self):
        for raw in (entry() + entry(local=100),
                    entry() + entry(b"other.tif")):
            with self.assertRaises(ValueError):
                audit(raw, 2)

    def test_invalid_headers(self):
        for raw in (entry()[:-1], entry()+b"x", entry(flags=1),
                    entry(local=999), entry(attrs=0o120000 << 16)):
            with self.assertRaises(ValueError):
                audit(raw)


if __name__ == "__main__":
    unittest.main()
