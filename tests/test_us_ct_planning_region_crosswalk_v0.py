# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import csv,hashlib,io,unittest
from research_runners.us_ct_planning_region_crosswalk_v0 import HEADER,parse,attach_stock

def source(rows):
    s=io.StringIO(newline="");w=csv.writer(s,delimiter="|");w.writerow(HEADER);w.writerows(rows);w.writerow(["GLOSSARY"]);w.writerow(["code","description"])
    return s.getvalue().encode()
T1=["09","001","A County","120","B Planning Region","12345","0900112345","0912012345","X town","00000001","43","A","T1"]
T2=["09","001","A County","140","C Planning Region","54321","0900154321","0914054321","Y town","00000002","43","C","T5"]
U=["09","001","A County","120","B Planning Region","00000","0900100000","0912000000","County subdivision not defined","00000000","00","F","Z9"]
class CTPlanningCrosswalk(unittest.TestCase):
    def parse(self,rows):
        raw=source(rows);return parse(raw,hashlib.sha256(raw).hexdigest(),expected=(1,2,2,1))
    def test_nonadditive_candidate_roster(self):
        x=self.parse([T1,T2,U]);self.assertEqual(x["town_relation_candidates"],{"09001":{"09120":["12345"],"09140":["54321"]}})
        self.assertEqual(x["undefined_subdivision_pairs"],[["09001","09120"]])
        self.assertIsNone(x["allocation_weights"]);self.assertFalse(x["model_input_admitted"])
    def test_duplicate_and_bad_identity(self):
        for rows in ([T1,T1,T2,U],[T1,T2[:7]+["0900154321"]+T2[8:],U]):
            with self.assertRaises(ValueError):self.parse(rows)
    def test_source_hash(self):
        with self.assertRaises(ValueError):parse(source([T1,T2,U]),"0"*64,expected=(1,2,2,1))
    def test_existing_pep_consumer(self):
        x=self.parse([T1,T2,U])
        rows={"09120":{"source_label":"B Planning Region, Connecticut","housing_units":{"2025-07-01":3}},
              "09140":{"source_label":"C Planning Region, Connecticut","housing_units":{"2025-07-01":5}}}
        z=attach_stock(x,rows);self.assertEqual(z["regional_stock_roles"],rows);self.assertIsNone(z["legacy_county_allocations"])
        with self.assertRaises(ValueError):attach_stock(x,{"09120":rows["09120"]})
