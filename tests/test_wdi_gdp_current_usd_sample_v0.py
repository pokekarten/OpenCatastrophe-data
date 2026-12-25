# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import base64
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from research_runners import wdi_gdp_current_usd_sample_v0 as intake

FIXTURE = Path("fixtures/worldbank_wdi_gdp_current_usd/usa-ny-gdp-mktp-cd-2022-2024.json.b64")


class WdiGdpSampleTests(unittest.TestCase):
    def setUp(self):
        self.raw = base64.b64decode(FIXTURE.read_bytes().strip(), validate=True)

    def test_actual_pinned_sample(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), intake.SOURCE_SHA256)
        result = intake.parse(self.raw)
        self.assertEqual(result["indicator"], "NY.GDP.MKTP.CD")
        self.assertEqual(result["period"], ["2022", "2024"])
        self.assertEqual([row["value"] for row in result["observations"]],
                         [29298013000000, 27811517000000, 26054614000000])
        self.assertTrue(all(not row["missing"] for row in result["observations"]))

    def test_changed_bytes_and_invalid_semantics_rejected(self):
        with self.assertRaisesRegex(intake.WdiGdpError, "SHA-256"):
            intake.parse(self.raw + b" ")
        envelope = json.loads(self.raw)
        envelope[1][0]["indicator"]["id"] = "SP.POP.TOTL"
        wrong_indicator = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(intake, "SOURCE_SHA256", hashlib.sha256(wrong_indicator).hexdigest()):
            with self.assertRaisesRegex(intake.WdiGdpError, "indicator"):
                intake.parse(wrong_indicator)
        envelope = json.loads(self.raw)
        envelope[1][1]["date"] = envelope[1][0]["date"]
        duplicate_year = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(intake, "SOURCE_SHA256", hashlib.sha256(duplicate_year).hexdigest()):
            with self.assertRaisesRegex(intake.WdiGdpError, "duplicate"):
                intake.parse(duplicate_year)

    def test_explicit_null_stays_unknown(self):
        envelope = json.loads(self.raw)
        envelope[1][0]["value"] = None
        explicit_null = json.dumps(envelope, separators=(",", ":")).encode()
        with patch.object(intake, "SOURCE_SHA256", hashlib.sha256(explicit_null).hexdigest()):
            result = intake.parse(explicit_null)
        self.assertEqual(result["observations"][0]["value"], None)
        self.assertTrue(result["observations"][0]["missing"])


if __name__ == "__main__":
    unittest.main()
