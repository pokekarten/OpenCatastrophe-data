# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic regressions for published housing/geography structure."""
import unittest
from research_runners.us_pep_housing_geography_v0 import housing_rows,join,SourceError
def fake():
    return [{},{"A":"Annual Estimates of Housing Units for Counties in the United States: April 1, 2020 to July 1, 2025"},{},
            dict(zip("CDEFGH",range(2020,2026))),{"A":"United States",**dict.fromkeys("BCDEFGH",5)},
            {"A":"First County, State",**dict.fromkeys("BCDEFGH",2)},{"A":".Second County, State",**dict.fromkeys("BCDEFGH",3)},{"A":"Release Date: May 2026"}]
def geo(g,name,state="ST"):
    return {"GEOID":g,"GEOIDFQ":"0500000US"+g,"NAME":name,"USPS":state}
ST=[{"USPS":"ST","GEOID":"99","NAME":"State","GEOIDFQ":"0400000US99"},{"USPS":"PR","GEOID":"72","NAME":"Puerto Rico","GEOIDFQ":"0400000US72"}]
G=[geo("99001","First County"),geo("99003","Second County"),geo("72001","Example Municipio","PR")]
class TestPEP(unittest.TestCase):
    def test_undotted(self):
        c,t,u=housing_rows(fake(),2025)
        self.assertEqual(u,["First County, State"])
        rows,pr=join(c,t,ST,G,2025)
        self.assertEqual(rows["99001"]["housing_units"]["2025-07-01"],2)
        self.assertEqual(pr,["72001"])
    def test_conservation(self):
        r=fake();r[4]["H"]=6
        with self.assertRaises(SourceError):housing_rows(r,2025)
    def test_duplicate(self):
        r=fake();r[6]["A"]=".First County, State"
        with self.assertRaises(SourceError):housing_rows(r,2025)
    def test_bad_geo(self):
        c,t,_=housing_rows(fake(),2025)
        for g in (G[:-2],G+[G[0]],[{**G[0],"GEOIDFQ":"wrong"},*G[1:]]):
            with self.subTest(g=g),self.assertRaises(SourceError):join(c,t,ST,g,2025)
