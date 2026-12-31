# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic tests only; source observations stay external."""
import json
import unittest
from datetime import date
from research_runners.usdm_county_population_basis_v0 import validate
DAY=date(2026,12,29)
CENSUS=b'SUMLEV,STATE,COUNTY,CTYNAME,CENSUS2010POP\n050,40,001,Example County,1000\n050,40,003,Other County,500\n'
def fixtures():
    base={'state':'OK','county':'Example County','fips':'40001','mapDate':'2026-12-29T00:00:00',
          'validStart':'2026-12-29T00:00:00','validEnd':'2027-01-04T23:59:59','statisticFormatID':1}
    return [{**base,'none':200,'d0':800,'d1':500,'d2':200,'d3':100,'d4':0}], [{**base,'none':20,'d0':80,'d1':50,'d2':20,'d3':10,'d4':0}]
def run(a,p,c=CENSUS):
    return validate(json.dumps(a).encode(),json.dumps(p).encode(),c,'OK','40',DAY)
class BasisTests(unittest.TestCase):
    def test_valid_missing(self):
        r=run(*fixtures());self.assertEqual(r['population_value_checks'],6)
        self.assertEqual(r['missing_counties'],['40003']);self.assertIsNone(r['actual_affected_population'])
    def test_mismatch(self):
        a,p=fixtures();a[0]['d1']=550
        with self.assertRaises(ValueError):run(a,p)
        a,p=fixtures();a[0]['none']=201
        with self.assertRaises(ValueError):run(a,p)
    def test_identity_and_duplicate(self):
        for k,v in [('county','Other County'),('validEnd','2027-01-05T23:59:59'),('d4',True)]:
            a,p=fixtures();a[0][k]=v
            with self.assertRaises(ValueError):run(a,p)
        a,p=fixtures()
        with self.assertRaises(ValueError):run(a+a,p)
    def test_held_missing_pair(self):
        a,p=fixtures()
        p[0].update(fips='40003',county='Other County')
        with self.assertRaises(ValueError):run(a,p)
