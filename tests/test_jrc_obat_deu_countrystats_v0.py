# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import hashlib
import io
import unittest
from unittest.mock import patch
import zipfile

from research_runners import jrc_obat_deu_countrystats_v0 as probe


def archive(items):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, value in items:
            z.writestr(name, value)
    return out.getvalue()


def fixture(extra=()):
    book = archive([("[Content_Types].xml", b"synthetic"),
                    ("xl/workbook.xml", b"synthetic"), *extra])
    return archive([("synthetic.xlsx", book)])


class ArchivePreflightTests(unittest.TestCase):
    def test_receipt_never_claims_origin_or_model_admission(self):
        raw = fixture()
        receipt = probe.inspect_archive(raw)
        self.assertEqual(receipt["archive_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(len(receipt["workbooks"]), 1)
        self.assertFalse(receipt["provider_origin_verified"])
        self.assertFalse(receipt["scientific_values_verified"])
        self.assertFalse(receipt["model_input_approved"])

    def test_no_workbook(self):
        with self.assertRaises(ValueError):
            probe.inspect_archive(archive([("readme.txt", b"not a workbook")]))

    def test_traversal(self):
        with self.assertRaises(ValueError):
            probe.inspect_archive(archive([("../escape.xlsx", b"bad")]))

    def test_nested_external_link_and_macro(self):
        for path in ("xl/externalLinks/externalLink1.xml", "xl/vbaProject.bin"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                probe.inspect_archive(fixture([(path, b"bad")]))

    def test_missing_workbook_structure(self):
        with self.assertRaises(ValueError):
            probe.inspect_archive(archive([("invalid.xlsx", archive([("a", b"a")]))]))

    def test_byte_budget(self):
        with patch.object(probe, "MAX_ARCHIVE", 2), self.assertRaises(ValueError):
            probe.inspect_archive(fixture())

    def test_expansion_budget(self):
        with patch.object(probe, "MAX_EXPANDED", 20), self.assertRaises(ValueError):
            probe.inspect_archive(fixture())

    def test_combined_workbook_expansion_budget(self):
        book = archive([("[Content_Types].xml", b"x" * 4000),
                        ("xl/workbook.xml", b"x" * 4000)])
        raw = archive([("a.xlsx", book), ("b.xlsx", book)])
        with patch.object(probe, "MAX_EXPANDED", 9000), self.assertRaisesRegex(ValueError, "combined"):
            probe.inspect_archive(raw)

    def test_not_zip(self):
        with self.assertRaises(zipfile.BadZipFile):
            probe.inspect_archive(b"not a zip")


if __name__ == "__main__":
    unittest.main()
