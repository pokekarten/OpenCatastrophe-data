# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from research_runners import wdi_population_sample_v0 as wdi

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/worldbank_wdi_population/usa-sp-poptotl-2022-2024.json.b64"


class WdiPopulationSampleTests(unittest.TestCase):
    def test_actual_pinned_source_sample(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        result = wdi.parse(raw)
        self.assertEqual(result["source_sha256"], "6e9ec9c290adc19e46ce4226d8d78a757368227b2eb0e697075818f65999af5b")
        self.assertEqual([x["year"] for x in result["observations"]], ["2024", "2023", "2022"])
        self.assertEqual([x["value"] for x in result["observations"]], [340003797, 336755052, 333996304])
        self.assertFalse(any(x["missing"] for x in result["observations"]))

    def test_mutated_hash_bad_identity_duplicate_and_null_rejected_or_preserved(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        with self.assertRaisesRegex(wdi.WdiError, "SHA-256"):
            wdi.parse(raw + b" ")
        envelope = json.loads(raw)
        envelope[1][0]["countryiso3code"] = "CAN"
        changed = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(changed).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "country or indicator"):
                wdi.parse(changed)
        envelope = json.loads(raw)
        envelope[1][1]["date"] = envelope[1][0]["date"]
        dup = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(dup).hexdigest()):
            with self.assertRaisesRegex(wdi.WdiError, "duplicate"):
                wdi.parse(dup)
        envelope = json.loads(raw)
        envelope[1][0]["value"] = None
        missing = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(missing).hexdigest()):
            self.assertTrue(wdi.parse(missing)["observations"][0]["missing"])

    def test_absent_value_not_explicit_null_and_wrong_page(self):
        raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)
        for edit, message in (
            (lambda e: e[1][0].pop("value"), "explicit null"),
            (lambda e: e[0].update(pages=2), "coverage"),
            (lambda e: e[1][0].update(decimal=1), "unit"),
        ):
            envelope = json.loads(raw)
            edit(envelope)
            changed = json.dumps(envelope, separators=(",", ":")).encode()
            with patch.object(wdi, "SOURCE_SHA256", hashlib.sha256(changed).hexdigest()):
                with self.assertRaisesRegex(wdi.WdiError, message):
                    wdi.parse(changed)


if __name__ == "__main__":
    unittest.main()
