# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import io
import struct
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from research_runners import sturm_flood_pairing_v0 as pairing


def observe(paths):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for i, path in enumerate(paths):
            archive.writestr(path, str(i))
    raw = buffer.getvalue()
    _, _, _, _, count, size, offset, _ = struct.unpack_from("<4s4H2IH", raw, len(raw) - 22)
    directory = raw[offset:offset + size]
    digest = hashlib.sha256(directory).hexdigest()
    check = pairing.indexed_pairs(directory, offset=offset, count=count, size=size, digest=digest)
    return pairing.report(*check)


class PairingTests(unittest.TestCase):
    def setUp(self):
        self.stem = "EMSR42_AOI02_1_2"
        self.s1 = [f"Dataset/Sentinel1/{role}/{self.stem}.tif" for role in ("S1", "Floodmaps")]
        self.s2 = [f"Dataset/Sentinel2/{role}/{self.stem}.tif" for role in ("S2", "Floodmaps")]

    def test_exact_stem_and_sensor(self):
        with patch.object(pairing, "EXPECTED", {"1": 1, "2": 1}):
            result = observe(self.s1 + self.s2)
        self.assertTrue(result["complete_pairing"])
        self.assertEqual(result["activations_shared"], 1)
        self.assertEqual(result["activations_union"], 1)
        self.assertFalse(result["member_bytes_checked"])
        self.assertFalse(result["scientific_admitted"])
        self.assertNotIn(self.stem, str(result))

    def test_missing_and_cross_sensor_mates_do_not_pair(self):
        result = observe([self.s1[0], self.s2[1]])
        self.assertFalse(result["complete_pairing"])
        self.assertEqual([x["unpaired_stems"] for x in result["counts_by_sensor"].values()], [1, 1])

    def test_invalid_folders_and_case_are_not_guessed(self):
        result = observe([self.s1[0].replace("/S1/", "/S2/"), self.s1[1].replace(".tif", ".TIFF")])
        self.assertEqual(result["invalid_tiff_paths"], 2)
        self.assertFalse(result["complete_pairing"])

    def test_directory_pin_rejects_modified_input(self):
        with self.assertRaises(ValueError):
            pairing.indexed_pairs(b"x", size=1, count=1)

    def test_changed_mate_cannot_satisfy_pair_count(self):
        result = observe([self.s1[0], self.s1[1].replace("AOI02", "AOI03")])
        self.assertEqual(result["counts_by_sensor"]["1"]["unpaired_stems"], 2)
        self.assertFalse(result["complete_pairing"])


if __name__ == "__main__":
    unittest.main()
