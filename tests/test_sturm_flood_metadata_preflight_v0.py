# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Synthetic offline regression tests; never fetch the provider."""

import json
import unittest

from research_runners.sturm_flood_metadata_preflight_v0 import (
    DOI, FILE_MD5, FILE_SIZE, FILE_URL, MAX_METADATA_BYTES, RECORD_ID, audit_metadata,
)


def synthetic_record():
    return {
        "id": RECORD_ID,
        "doi": DOI,
        "metadata": {
            "doi": DOI,
            "title": "STURM-Flood",
            "version": "1.0.0",
            "access_right": "open",
            "license": {"id": "cc-by-4.0"},
        },
        "files": [{
            "key": "Dataset.zip", "size": FILE_SIZE, "checksum": FILE_MD5,
            "links": {"self": FILE_URL},
        }],
    }


def encode(record):
    return json.dumps(record).encode("utf-8")


class SturmFloodMetadataTest(unittest.TestCase):
    def test_valid_synthetic_record_never_admits(self):
        receipt = audit_metadata(encode(synthetic_record()))
        for key in ("archive_bytes_checked", "upstream_rights_reviewed",
                    "scientific_admitted", "original_asset_admitted"):
            self.assertIs(receipt[key], False)
        self.assertEqual(len(receipt["metadata_sha256"]), 64)

    def test_record_id_drift(self):
        record = synthetic_record()
        record["id"] = str(RECORD_ID)
        with self.assertRaises(ValueError):
            audit_metadata(encode(record))

    def test_metadata_drift(self):
        for key, value in (("version", "2.0"), ("access_right", "restricted"),
                           ("license", {"id": "cc-by-nc-4.0"}), ("doi", "other")):
            with self.subTest(key=key):
                record = synthetic_record()
                record["metadata"][key] = value
                with self.assertRaises(ValueError):
                    audit_metadata(encode(record))

    def test_asset_drift(self):
        for key, value in (("size", FILE_SIZE + 1), ("size", float(FILE_SIZE)),
                           ("key", "../Dataset.zip"), ("checksum", "md5:wrong"),
                           ("links", {"self": "https://example.org/file"})):
            with self.subTest(key=key, value=value):
                record = synthetic_record()
                record["files"][0][key] = value
                with self.assertRaises(ValueError):
                    audit_metadata(encode(record))

    def test_extra_or_missing_files(self):
        for extra in (False, True):
            record = synthetic_record()
            record["files"] = record["files"] * (2 if extra else 0)
            with self.assertRaises(ValueError):
                audit_metadata(encode(record))

    def test_malformed_and_oversized(self):
        for data in (b"", b"[]", b"\\xff", b'{"a":1,"a":2}',
                     b"x" * (MAX_METADATA_BYTES + 1)):
            with self.subTest(length=len(data)):
                with self.assertRaises(ValueError):
                    audit_metadata(data)


if __name__ == "__main__":
    unittest.main()
