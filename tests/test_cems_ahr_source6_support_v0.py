# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline tests for scope, source attribution and exact product pinning."""
import unittest
from unittest.mock import patch

from research_runners import cems_ahr_source6_support_v0 as cems


class CemsAhrScopeTests(unittest.TestCase):
    def test_requires_exact_product_bytes_before_gdal(self):
        for raw in (b"not an archive", b"x" * cems.SIZE):
            with self.subTest(length=len(raw)), self.assertRaisesRegex(ValueError, "pinned CEMS"):
                cems.replay(raw)

    def test_archive_inventory_rejects_missing_exact_components(self):
        import hashlib
        import io
        from zipfile import ZipFile

        buf = io.BytesIO()
        with ZipFile(buf, "w") as archive:
            for n in range(76):
                archive.writestr(str(n), "test")
        raw = buf.getvalue()
        with patch.object(cems, "SIZE", len(raw)), patch.object(
                cems, "SHA256", hashlib.sha256(raw).hexdigest()):
            with self.assertRaisesRegex(ValueError, "unexpected archive inventory"):
                cems.members(raw)

    def test_source_masks_and_traces_stay_separate(self):
        footprints = [
            ({"or_src_id": sid, "obj_type": kind}, label)
            for sid, kind, label in [
                (6, "Image Footprint", "target footprint"), (6, "Not Analysed", "target exclusion"),
                (7, "Image Footprint", "other footprint"), (7, "Not Analysed", "other exclusion"),
            ]
        ]
        events = [
            ({"dmg_src_id": sid, "notation": kind}, label)
            for sid, kind, label in [
                (6, "Flooded area", "target wet"), (6, "Flood trace", "target trace"),
                (7, "Flooded area", "other wet"),
            ]
        ]
        self.assertEqual(cems.select_source(footprints, events),
                         (["target footprint"], ["target exclusion"], ["target wet"]))
