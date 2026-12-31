# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from research_runners.cems_public_activation_availability_v0 import review

CODE = "EMSR999"
BASE = {"results": [{"code": CODE, "sensitive": False, "aois": [{
    "number": 1, "activationCode": CODE, "products": [
        {"id": 1, "activationCode": CODE, "aoiNumber": 1,
         "version": {"number": 2, "statusCode": "F"},
         "downloadPath": "https://rapidmapping.emergency.copernicus.eu/backend/EMSR999/AOI01/GRA_PRODUCT/EMSR999_AOI01_GRA_PRODUCT_v2.zip",
         "stats": {"synthetic": 1}},
        {"id": 2, "activationCode": CODE, "aoiNumber": 1,
         "version": {"number": 1, "statusCode": "W"},
         "downloadPath": "", "stats": None},
    ]
}]}]}


class TestAvailability(unittest.TestCase):
    def run_bytes(self, raw, pin=None):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "metadata.json"
            p.write_bytes(raw)
            return review(p, CODE, pin or hashlib.sha256(raw).hexdigest())

    def check(self, b):
        return self.run_bytes(json.dumps(b).encode())

    def test_final_held_distinct(self):
        r = self.check(BASE)
        self.assertEqual(r["availability_counts"], {
            "reported_final_zip_and_stats": 1, "not_final_held_metadata": 1})
        self.assertIsNone(r["actual_loss"])
        self.assertFalse(r["acquisition_authorized"])
        self.assertNotIn("downloadPath", json.dumps(r))

    def test_final_missing_stats_not_zero(self):
        b = copy.deepcopy(BASE)
        b["results"][0]["aois"][0]["products"][0]["stats"] = None
        self.assertEqual(self.check(b)["availability_counts"]["final_but_incomplete_metadata"], 1)

    def test_invalid_source_metadata(self):
        for mut in (
            lambda b: b["results"][0].update(sensitive=True),
            lambda b: b["results"][0]["aois"][0]["products"][0].update(id=True),
            lambda b: b["results"][0]["aois"][0]["products"][1].update(id=1),
            lambda b: b["results"][0]["aois"][0]["products"][0].update(aoiNumber=2),
            lambda b: b["results"][0]["aois"][0]["products"][0].update(aoiNumber=True),
            lambda b: b["results"][0]["aois"][0]["products"][0]["version"].update(number=1),
            lambda b: b["results"][0]["aois"][0]["products"][0].update(downloadPath="https://evil.example/file.zip"),
            lambda b: b["results"][0]["aois"][0]["products"][0].update(downloadPath=BASE["results"][0]["aois"][0]["products"][0]["downloadPath"]+"?secret=1"),
        ):
            b = copy.deepcopy(BASE)
            mut(b)
            with self.subTest(b=b), self.assertRaises(ValueError):
                self.check(b)

    def test_hash_duplicate_and_nonfinite(self):
        with self.assertRaises(ValueError):
            self.run_bytes(json.dumps(BASE).encode(), "0"*64)
        with self.assertRaises(ValueError):
            self.run_bytes(b'{"results":[],"results":[]}')
        with self.assertRaises(ValueError):
            self.run_bytes(b'{"results":NaN}')
        with self.assertRaises(ValueError):
            self.run_bytes(b'[]')
