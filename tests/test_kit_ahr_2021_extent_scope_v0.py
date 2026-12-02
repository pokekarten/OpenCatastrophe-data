# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import io
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from research_runners import kit_ahr_2021_extent_scope_v0 as target


def fake_archive(wrong_path=False):
    out = io.BytesIO()
    with ZipFile(out, "w") as archive:
        archive.writestr(target.DIR + "/", b"")
        for ext, size in target.COMPONENTS.items():
            parent = ".." if wrong_path and ext == "shp" else target.DIR
            archive.writestr(f"{parent}/geo_flooding.{ext}", bytes(size))
    return out.getvalue()


def pin_fixture(data):
    return patch.multiple(target, SIZE=len(data), SHA256=hashlib.sha256(data).hexdigest())


class ArchiveScopeTests(unittest.TestCase):
    def test_original_identity_checked_before_decode(self):
        with self.assertRaisesRegex(ValueError, "ZIP mismatch"):
            target.members(b"non-original")

    def test_exact_member_inventory_only(self):
        data = fake_archive()
        with pin_fixture(data):
            self.assertEqual(
                {k: len(v) for k, v in target.members(data).items()},
                {f"geo_flooding.{k}": v for k, v in target.COMPONENTS.items()},
            )

    def test_nonallowlisted_path_rejected_even_with_fixture_digest(self):
        data = fake_archive(wrong_path=True)
        with pin_fixture(data), self.assertRaisesRegex(ValueError, "inventory"):
            target.members(data)


if __name__ == "__main__":
    unittest.main()
