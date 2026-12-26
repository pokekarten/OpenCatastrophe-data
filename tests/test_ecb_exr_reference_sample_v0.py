# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import base64
import unittest
from pathlib import Path
from research_runners.ecb_exr_reference_sample_v0 import parse, _observations, SourceError

RAW = base64.b64decode((Path(__file__).parents[1] / "fixtures/ecb_exr_reference/jpy-inr-thb-2025-12-22-to-28.csv.b64").read_bytes())

class TestECBReference(unittest.TestCase):
    def test_exact_source_calendar_and_units(self):
        p = parse(RAW)
        self.assertEqual((p["observed_count"], p["unknown_count"]), (9,12))
        self.assertIsNone(p["historical_publication_timestamp"])
        self.assertTrue(p["informational_only"])
        self.assertFalse(p["transaction_fixing_allowed"])
        rows = {(r["currency"],r["date"]):r for r in p["rows"]}
        self.assertEqual(len(rows), 21)
        for c, expected in {"INR":"105.7755","JPY":"183.83","THB":"36.593"}.items():
            self.assertEqual(rows[c,"2025-12-24"]["rate_decimal"], expected)
            self.assertEqual(rows[c,"2025-12-24"]["unit"],f"{c} per EUR")
            for day in range(25,29):
                r = rows[c,f"2025-12-{day}"]
                self.assertEqual(r["availability"],"not_published_in_pinned_response")
                self.assertIsNone(r["rate_decimal"])
                self.assertIsNone(r["status"])
    def test_raw_mutation(self):
        with self.assertRaises(SourceError):
            parse(RAW.replace(b"105.29",b"105.28",1))
    def test_semantic_negatives(self):
        lines = RAW.splitlines(keepends=True)
        variants = [
            RAW.replace(b"EXR.D.INR.EUR.SP00.A,D,INR,EUR",b"EXR.D.INR.EUR.SP00.A,D,INR,JPY",1),
            RAW.replace(b"105.29,A,F",b"0,A,F",1),
            RAW.replace(b"105.29,A,F",b"NaN,A,F",1),
            RAW.replace(b"105.29,A,F",b"105.29123,A,F",1),
            RAW.replace(b"105.29,A,F",b"105.29,E,F",1),
            RAW.replace(b"2025-12-22",b"2025-12-25",1),
            RAW.replace(b"4F0",b"UNKNOWN",1),
            b"".join(lines[:-1]),
            RAW+lines[-1],
            RAW.replace(b"OBS_VALUE",b"PRICE",1),
        ]
        for i, variant in enumerate(variants):
            with self.subTest(i=i),self.assertRaises(SourceError):
                _observations(variant)
