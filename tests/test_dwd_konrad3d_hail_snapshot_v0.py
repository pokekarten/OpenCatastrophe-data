# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import hashlib
import io
import tarfile
import unittest
from unittest.mock import patch

from research_runners import dwd_konrad3d_hail_snapshot_v0 as subject


def snapshot(flags=("0", "2")):
    entries = "".join(
        f'<feature identifier="{i}" type="3D_reflectivity_feature"><intensity>'
        f'<hail_flag>{flag}</hail_flag></intensity></feature>'
        for i, flag in enumerate(flags, 1)
    )
    ref = subject.REFERENCE
    return (f'<konrad3d data_model_name="KONRAD3D" data_model_version="1.7">'
            f'<head><metadata><reference_time>{ref}</reference_time></metadata></head>'
            f'<cells reference_time="{ref}" ensemble_member_id="0">{entries}</cells></konrad3d>').encode()


def archive(*entries):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:bz2") as tar:
        for name, body in entries:
            member = tarfile.TarInfo(name)
            member.size = len(body)
            tar.addfile(member, io.BytesIO(body))
    return stream.getvalue()


class SnapshotTests(unittest.TestCase):
    def checked_fake_archive(self, raw):
        with patch.object(subject, "ARCHIVE_BYTES", len(raw)), patch.object(
            subject, "ARCHIVE_SHA256", hashlib.sha256(raw).hexdigest(),
        ):
            return subject.audit_archive(raw)

    def test_explicit_ordinal_counts_and_non_admission(self):
        result = subject.check_snapshot(snapshot())
        self.assertEqual(result["evidence_class"], "KONRAD3D_XML_SCHEMA_ONLY")
        self.assertEqual(result["feature_count"], 2)
        self.assertEqual(result["radar_hail_flag_counts"], {"0": 1, "1": 0, "2": 1, "3": 0})
        self.assertFalse(result["ground_hail_size_observed"])
        self.assertFalse(result["model_input_approved"])

    def test_bad_values_are_not_zero(self):
        for value in ("-1000000000", "", "2.0", "4", " 2", "NaN"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                subject.check_snapshot(snapshot((value,)))

    def test_duplicate_cell_flag_time_and_ensemble_drift(self):
        raw = snapshot()
        for old, new in (
            (b'identifier="2"', b'identifier="01"'),
            (b'<hail_flag>2</hail_flag>', b'<hail_flag>2</hail_flag><hail_flag>1</hail_flag>'),
            (b'19:35:00Z', b'19:30:00Z'),
            (b' ensemble_member_id="0"', b' ensemble_member_id="1"'),
            (b' data_model_version="1.7"', b' data_model_version="1.4"'),
        ):
            with self.subTest(new=new), self.assertRaises(ValueError):
                subject.check_snapshot(raw.replace(old, new, 1))

    def test_dtd_and_invalid_utf8_fail(self):
        for prefix in (b'<!DOCTYPE konrad3d [<!ENTITY flag "0">]>', b"\xff", b"\x00"):
            with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                subject.check_snapshot(prefix + snapshot())

    def test_access_always_offline_and_pin_required(self):
        fixture = archive((subject.MEMBER, snapshot()))
        with self.assertRaises(ValueError):
            subject.audit_archive(fixture)
        result = self.checked_fake_archive(fixture)
        self.assertEqual(result["evidence_class"], "PINNED_SINGLE_ORIGINAL_KONRAD3D_FRAME_SCHEMA_ONLY")
        self.assertEqual(result["network_requests"], 0)

    def test_tar_traversal_and_duplicate_target_rejected(self):
        for entries in (
            (("../" + subject.MEMBER, snapshot()),),
            ((subject.MEMBER, snapshot()), ("sub/" + subject.MEMBER, snapshot())),
            (("wrong.xml", snapshot()),),
            (("sub/" + subject.MEMBER, snapshot()),),
            (("./" + subject.MEMBER, snapshot()),),
            ((subject.MEMBER, snapshot()), ("./" + subject.MEMBER, snapshot())),
        ):
            with self.subTest(entries=len(entries)), self.assertRaises(ValueError):
                self.checked_fake_archive(archive(*entries))


    def test_truncated_and_corrupt_bzip2_fail_closed(self):
        valid = archive((subject.MEMBER, snapshot()))
        for raw in (valid[:len(valid) // 2], b"not a bzip2 stream"):
            with self.subTest(length=len(raw)), self.assertRaises(
                (OSError, EOFError, tarfile.TarError, ValueError)
            ):
                self.checked_fake_archive(raw)

    def test_target_xml_exceeding_byte_budget_is_rejected(self):
        too_large = snapshot() + b" " * (subject.MAX_XML_BYTES + 1)
        with self.assertRaises(ValueError):
            self.checked_fake_archive(archive((subject.MEMBER, too_large)))

    def test_member_count_and_total_uncompressed_budget(self):
        raw = archive((subject.MEMBER, snapshot()), ("other.xml", b"extra"))
        with patch.object(subject, "MAX_MEMBERS", 1):
            with self.assertRaises(ValueError):
                self.checked_fake_archive(raw)
        with patch.object(subject, "MAX_MEMBER_BYTES_TOTAL", len(snapshot())):
            with self.assertRaises(ValueError):
                self.checked_fake_archive(raw)


if __name__ == "__main__":
    unittest.main()
