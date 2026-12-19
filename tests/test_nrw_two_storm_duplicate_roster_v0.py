# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Reject order-dependent duplicate input rows in NRW wind replay."""
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research_runners"))
import nrw_hu22_kyrill_ciara_10k_hazard_candidates_v0 as v


class RosterTest(unittest.TestCase):
    def setUp(self):
        self.roster=[{"LocNumber":f"SYN-NRW-{i:05}"} for i in range(10000)]
        self.k=[dict(FictionalLocNumber=r["LocNumber"], KreisAGS2022="05111", KyrillRecalMeanGustMS="30", KyrillLower95GustMS="25", KyrillUpper95GustMS="35", KyrillRawUncontaminatedGustMS="31", SourceXWSRotatedCellRow="1", SourceXWSRotatedCellColumn="2") for r in self.roster]
        self.c=[dict(FictionalLocNumber=r["LocNumber"], WindGustMS="28", EventContext="CIARA_2020-02-08_11") for r in self.roster]
    def test_canonical_order_invariant(self):
        a=v.build_two_event_rows(self.k,self.c,self.roster)
        b=v.build_two_event_rows(self.k[::-1],self.c[::-1],self.roster[::-1])
        self.assertEqual(a,b)
        self.assertEqual(20000,len(a))
    def test_extra_duplicate_conflict_both_orderings(self):
        for i,(key,wind) in enumerate((("FictionalLocNumber","KyrillRecalMeanGustMS"),("FictionalLocNumber","WindGustMS"),("LocNumber",None))):
            bundle=[self.k,self.c,self.roster]
            row={**bundle[i][0]}
            if wind:
                row[wind]="40"
            for side in range(2):
                with self.subTest(i=i,side=side):
                    items=list(bundle)
                    items[i]=([row]+bundle[i]) if side==0 else (bundle[i]+[row])
                    with self.assertRaises(v.HazardCandidateBlocked):
                        v.build_two_event_rows(*items)
    def test_exact_size_missing_replaced_by_duplicate(self):
        with self.assertRaises(v.HazardCandidateBlocked):
            v.build_two_event_rows(self.k[:1]+self.k[:-1],self.c,self.roster)
    def test_extra_identical_record_is_not_new_evidence(self):
        with self.assertRaises(v.HazardCandidateBlocked):
            v.build_two_event_rows(self.k,self.c+[dict(self.c[0])],self.roster)
if __name__=="__main__":
    unittest.main()
