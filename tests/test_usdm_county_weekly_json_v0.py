# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic validator checks: no redistribution of source bytes."""
import json
from datetime import date
import unittest
from research_runners.usdm_county_weekly_json_v0 import validate

DAY=date(2026,12,29)
ROSTER={'20001':'Example County','20003':'Other County'}
def values():
    common={'state':'KS','county':'Example County','fips':'20001','mapDate':'2026-12-29T00:00:00'}
    return [{**common,'none':20,'d0':80,'d1':50,'d2':20,'d3':10,'d4':0,
             'validStart':common['mapDate'],'validEnd':'2027-01-04T23:59:59','statisticFormatID':1}], [{**common,'dsci':160}]
def run(a,d):
    return validate(json.dumps(a).encode(),json.dumps(d).encode(),'KS',ROSTER,DAY)
class CountyTests(unittest.TestCase):
    def test_valid_and_missing(self):
        out=run(*values())
        self.assertEqual(out['county_roles'][0]['reported_dsci'],160)
        self.assertEqual(out['missing_county_fips'],['20003'])
        self.assertFalse(out['categorical_independent'])
        self.assertIsNone(out['actual_loss'])
    def test_duplicate(self):
        a,d=values()
        with self.assertRaises(ValueError):run(a+a,d)
    def test_identity_and_domain(self):
        for key,val in [('fips','20003'),('state','TX'),('d2',True),('d2',99),('validEnd','2027-01-05T23:59:59')]:
            a,d=values();a[0][key]=val
            with self.assertRaises(ValueError):run(a,d)
    def test_score_mismatch(self):
        a,d=values();d[0]['dsci']=161
        with self.assertRaises(ValueError):run(a,d)
