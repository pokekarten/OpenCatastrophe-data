# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import io
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from research_runners import vipava_observed_extent_v0 as probe


def fixture(members):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, length in members.items():
            archive.writestr(name, b"x" * length)
    return buffer.getvalue()


class VipavaObservedExtentTests(unittest.TestCase):
    def test_exact_published_member_shapes(self):
        probe.verify_archive(fixture(probe.MEMBERS))

    def test_wrong_archive_identity(self):
        with self.assertRaisesRegex(ValueError, "digest"):
            probe.verify_pin(b"z" * probe.SIZE)

    def test_actual_digest_logic_with_synthetic_valid_pin(self):
        raw = fixture(probe.MEMBERS)
        with patch.multiple(
            probe, SIZE=len(raw), SHA256=hashlib.sha256(raw).hexdigest(),
            MD5=hashlib.md5(raw, usedforsecurity=False).hexdigest(),
        ):
            probe.verify_pin(raw)

    def test_reject_foreign_member(self):
        members = dict(probe.MEMBERS)
        members["../foreign.shp"] = members.pop(probe.STEM + ".shp")
        with self.assertRaisesRegex(ValueError, "members"):
            probe.verify_archive(fixture(members))

    def test_reject_changed_member_size(self):
        members = dict(probe.MEMBERS)
        members[probe.STEM + ".shp"] += 1
        with self.assertRaisesRegex(ValueError, "metadata"):
            probe.verify_archive(fixture(members))

    def test_union_area_rejects_overlapping_polygons(self):
        with self.assertRaisesRegex(ValueError, "overlap"):
            probe.checked_union_area(200.0, 175.0)

    def test_union_area_accepts_disjoint_polygons(self):
        self.assertEqual(probe.checked_union_area(200.0, 200.0), 200.0)

    def test_union_area_rejects_inconsistent_or_nonfinite(self):
        for total, union in ((200.0, 201.0), (float("nan"), 200.0),
                             (200.0, float("inf")), (0.0, 0.0)):
            with self.subTest(total=total, union=union):
                with self.assertRaises(ValueError):
                    probe.checked_union_area(total, union)


if __name__ == "__main__":
    unittest.main()
