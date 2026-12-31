# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json,unittest
from datetime import date
from research_runners.usdm_national_weekly_json_v0 import validate,parse
def fixture():
    common={'mapDate':'2026-01-06T00:00:00','areaOfInterest':'CONUS','validStart':'2026-01-06T00:00:00','validEnd':'2026-01-12T23:59:59','none':20}
    a=common|{'statisticFormatID':1,'d0':80,'d1':40,'d2':20,'d3':10,'d4':0}
    b=common|{'statisticFormatID':2,'d0':40,'d1':20,'d2':10,'d3':10,'d4':0}
    c={'name':'CONUS','mapDate':common['mapDate'],'dsci':150}
    return a,b,c
def wire(*rows):return json.dumps(list(rows)).encode()
class TestNational(unittest.TestCase):
    def test_source_gap_and_calendar_clipping(self):
        a,b,c=fixture();r=validate(wire(a),wire(b),wire(c),'CONUS',date(2026,1,1),date(2026,1,15))
        self.assertEqual(r['missing_map_dates'],['2025-12-30','2026-01-13'])
        self.assertEqual(r['covered_days'],7);self.assertEqual(r['requested_days'],15)
        self.assertFalse(r['model_admission'])
    def test_mismatches(self):
        a,b,c=fixture()
        for bad in (a|{'statisticFormatID':True},a|{'d0':True},a|{'validEnd':'2026-01-13T23:59:59'},a|{'areaOfInterest':'US'}):
            with self.assertRaises(ValueError):parse(wire(bad),'cumulative','CONUS')
        with self.assertRaises(ValueError):parse(wire(a,a),'cumulative','CONUS')
        with self.assertRaises(ValueError):validate(wire(a),wire(b|{'d0':39}),wire(c),'CONUS',date(2026,1,1),date(2026,1,15))
        with self.assertRaises(ValueError):parse(b'[{"mapDate":"2026-01-06T00:00:00","name":"CONUS","dsci":150,"dsci":120}]','dsci','CONUS')
