# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import unittest
from research_runners.noaa_storm_events_time_audit_v0 import time_role,StormAuditError

def row(code="EST-5"):
    return {"YEAR":"2026","CZ_TIMEZONE":code,"EVENT_ID":"1",
            "BEGIN_YEARMONTH":"202612","BEGIN_DAY":"31","BEGIN_TIME":"2300","BEGIN_DATE_TIME":"31-DEC-26 23:00:00",
            "END_YEARMONTH":"202612","END_DAY":"31","END_TIME":"2359","END_DATE_TIME":"31-DEC-26 23:59:00"}
class TimeTest(unittest.TestCase):
    def test_explicit_offset(self):
        b,e,ub,ue=time_role(row())
        self.assertEqual(ub.isoformat(),"2027-01-01T04:00:00+00:00")
        self.assertEqual(ue.isoformat(),"2027-01-01T04:59:00+00:00")
    def test_unknown_offset(self):
        for code in ("GST10","", "EST","EST-20"):
            self.assertEqual(time_role(row(code))[2:],(None,None))
    def test_disagreement(self):
        for key,value in (("BEGIN_TIME","2400"),("BEGIN_DATE_TIME","31-DEC-26 22:00:00"),("YEAR","2025"),("END_TIME","0")):
            with self.assertRaises(StormAuditError):time_role({**row(),key:value})
