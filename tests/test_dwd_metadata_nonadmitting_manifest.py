# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic-only tests for non-admitting DWD metadata manifest."""
import tempfile
import warnings
import unittest
import zipfile
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from scripts.dwd_metadata_nonadmitting_manifest import inspect, main


class ManifestTests(unittest.TestCase):
    def make_zip(self, directory, name, content, compression=zipfile.ZIP_STORED):
        path = Path(directory) / "sample.zip"
        with zipfile.ZipFile(path, "w", compression=compression) as archive:
            archive.writestr(name, content)
        return path

    def test_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            result = inspect(self.make_zip(directory, "metadata.txt", "DWD"))
            self.assertEqual(len(result["members"]), 1)
            self.assertFalse(result["historical_identity_verified"])
            self.assertFalse(result["model_input_approved"])

    def test_manifest_binds_members_and_archive_to_one_snapshot(self):
        import hashlib
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, "metadata.txt", "original")
            original = path.read_bytes()
            replacement = path.with_name("replacement.zip")
            with zipfile.ZipFile(replacement, "w") as archive:
                archive.writestr("renamed.txt", "different byte count")
            real_sha256 = hashlib.sha256

            def replace_after_snapshot(payload=b""):
                if payload == original:
                    replacement.replace(path)
                return real_sha256(payload)

            with patch("scripts.dwd_metadata_nonadmitting_manifest.hashlib.sha256",
                       side_effect=replace_after_snapshot):
                result = inspect(path)

            self.assertEqual(result["archive_size"], len(original))
            self.assertEqual(result["archive_sha256"], real_sha256(original).hexdigest())
            self.assertEqual(result["members"], [
                {"name": "metadata.txt", "size": len(b"original"),
                 "sha256": real_sha256(b"original").hexdigest()},
            ])

    def test_symlink_archive_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self.make_zip(directory, "metadata.txt", "DWD")
            link = Path(directory) / "alias.zip"
            link.symlink_to(archive)
            with self.assertRaisesRegex(ValueError, "non-symlink"):
                inspect(link)

    def test_directory_archive_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "regular"):
                inspect(Path(directory))

    def test_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                inspect(self.make_zip(directory, "../bad", "x"))

    def test_windows_drive(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                inspect(self.make_zip(directory, "C:/bad", "x"))

    def test_duplicate_member_name(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.zip"
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("metadata.txt", "old")
                    archive.writestr("metadata.txt", "new")
            with self.assertRaisesRegex(ValueError, "duplicate ZIP member"):
                inspect(path)

    def test_aggregate_expansion_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "aggregate.zip"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("a.txt", "a" * 150000)
                archive.writestr("b.txt", "b" * 150000)
                archive.writestr("c.txt", "c" * 150000)
            with self.assertRaisesRegex(ValueError, "archive expansion limit"):
                inspect(path)

    def test_expansion_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, "large", "x" * 200001, zipfile.ZIP_DEFLATED)
            with self.assertRaises(ValueError):
                inspect(path)

    def test_cli_preserves_archives_with_same_basename(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "station-1" / "metadata.zip"
            second = root / "station-2" / "metadata.zip"
            first.parent.mkdir()
            second.parent.mkdir()
            for path, contents in ((first, "first"), (second, "second")):
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("metadata.txt", contents)
            output = StringIO()
            with patch("sys.argv", ["dwd_metadata_nonadmitting_manifest", str(first), str(second)]), \
                 redirect_stdout(output):
                main()
            results = json.loads(output.getvalue())
            self.assertEqual(len(results), 2)
            self.assertEqual({item["path"] for item in results}, {str(first), str(second)})


if __name__ == "__main__":
    unittest.main()
