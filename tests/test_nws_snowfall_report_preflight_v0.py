# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

from research_runners.nws_snowfall_report_preflight_v0 import audit, parse_block

HEADER = "Location     Amount    Time/Date      Provider\n...Synthetic County...\n"
DATES = [date(2026, 12, 31), date(2027, 1, 1)]

class TestSnowfallQC(unittest.TestCase):
    def test_trace_zero_and_later_date_distinct(self):
        block=HEADER+"Synthetic Place A    T in   0100 PM 12/31   Synthetic Provider\n"
        block+="Synthetic Place B    0.0 in   0300 AM 01/01   Synthetic Provider\n"
        r=parse_block(block,DATES)
        self.assertIsNone(r[0]["amount_inches"])
        self.assertTrue(r[0]["trace"])
        self.assertEqual(r[1]["amount_inches"],Decimal("0.0"))
        self.assertFalse(r[1]["trace"])
        self.assertEqual(r[1]["observation_day_local"],"2027-01-01")

    def test_bad_date_clock_and_numeric_fail_closed(self):
        for row in ["Synthetic Place    2.1 in   1300 PM 12/31   Fake",
                    "Synthetic Place    2.1 in   0100 PM 12/30   Fake",
                    "Synthetic Place    -1 in   0100 PM 12/31   Fake",
                    "Synthetic Place    2.1 cm   0100 PM 12/31   Fake"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse_block(HEADER+row,DATES)
        with self.assertRaises(ValueError):
            parse_block(HEADER+"Synthetic Place    2.1 in   0100 PM 12/31   Fake",DATES+[date(2027,12,31)])

    def test_no_implicit_county_or_partial_parse(self):
        with self.assertRaises(ValueError):
            parse_block("Location Amount Time/Date Provider\nFake    1 in   0100 PM 12/31   Fake",DATES)
        with self.assertRaises(ValueError):
            parse_block(HEADER+"Fake    1 in   0100 PM 12/31   Fake\nunparsed extra row",DATES)

    def test_hash_gate_and_role_summary(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"synthetic.html"
            p.write_text("<pre>"+HEADER+"Fake    T in   0100 PM 12/31\n</pre>")
            digest=sha256(p.read_bytes()).hexdigest()
            x=audit(p,digest,DATES)
            self.assertEqual(x["report_roles"],1)
            self.assertEqual(x["trace_roles"],1)
            self.assertEqual(x["explicit_numeric_zero_roles"],0)
            self.assertIsNone(x["max_displayed_inches"])
            self.assertEqual(x["missing_provider_roles"],1)
            self.assertIsNone(x["actual_loss"])
            self.assertFalse(x["scientific_admission"])
            with self.assertRaises(ValueError):audit(p,"0"*64,DATES)
