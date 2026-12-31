# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import unittest
from decimal import Decimal as D
from research_runners.jma_longperiod_class_v0 import PERIODS, compare, reconstruct

def synthetic(val="15"):
    return "\n".join(["SITE CODE= Synthetic","LAT= 1.0","LON= 2.0","UNIT= cm/s","INITIAL TIME= 2020 01 01 00 00 00","period,0.050_hz",*(f"{p},{val}" for p in sorted(PERIODS))])

class TestJMA(unittest.TestCase):
    def test_exact_boundaries(self):
        for v,c in [("4.999",0),("5",1),("15",2),("50",3),("100",4)]:
            self.assertEqual(reconstruct(synthetic(v))[1],[c]*8)
    def test_excluded_periods(self):
        self.assertEqual(reconstruct(synthetic()+"\n1.4,1000\n8.0,1000")[1],[2]*8)
    def test_reject_duplicate_missing(self):
        for t in [synthetic()+"\n1.6,15",synthetic().replace("1.6,15\n",""),synthetic("-1"),synthetic("NaN")]:
            with self.assertRaises(ValueError): reconstruct(t)
    def test_compare(self):
        level="x,Synthetic,region,20200101000000,5,2,2,2,2,2,2,2,2,1,2\n"
        self.assertEqual(compare(synthetic(),level,"x")["class_comparisons"],8)
        for t in [level+level,level.replace("Synthetic","Other"),level.replace(",5,2,",",5,3,")]:
            with self.assertRaises(ValueError): compare(synthetic(),t,"x")
