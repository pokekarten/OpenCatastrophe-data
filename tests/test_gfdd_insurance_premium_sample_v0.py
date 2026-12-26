# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import base64,json,unittest
from hashlib import sha256
from pathlib import Path
from research_runners.gfdd_insurance_premium_sample_v0 import parse,_parse,WdiError

D=Path(__file__).parents[1]/"fixtures/worldbank_gfdd_insurance_premium"
RAW={f"GFDD.DI.{i}":base64.b64decode((D/f"jpn-ind-tha-gfdd-di{i}-2019-2022.json.b64").read_bytes()) for i in ("09","10")}

class GFDDPremium(unittest.TestCase):
    def test_exact_pair_and_unknown_states(self):
        for indicator,vals in (("GFDD.DI.09",("5.416317","3.174634")),("GFDD.DI.10",("1.661973","1.314624"))):
            p=parse(RAW[indicator],indicator)
            self.assertEqual(p["source_id"],"32")
            self.assertEqual(p["source_last_updated"],"2022-09-23")
            self.assertEqual(p["source_coverage_counts"],{"observed":4,"source_explicit_null":5,"requested_year_omitted_from_response":3})
            self.assertEqual(p["requested_period"],["2019","2022"])
            self.assertEqual(p["response_period"],["2019","2021"])
            rows={(r["country"],r["year"]):r for r in p["observations"]}
            self.assertEqual(len(rows),12)
            self.assertEqual((rows["JPN","2020"]["value_decimal"],rows["THA","2020"]["value_decimal"]),vals)
            self.assertIsNone(rows["IND","2020"]["value"])
            self.assertEqual(rows["IND","2020"]["availability"],"source_explicit_null")
            self.assertEqual(rows["JPN","2022"]["availability"],"requested_year_omitted_from_response")
            self.assertIsNone(rows["JPN","2022"]["value"])
    def test_exact_role_bound_raw(self):
        for raw in (RAW["GFDD.DI.09"]+b" ",RAW["GFDD.DI.10"]):
            with self.assertRaises(WdiError):parse(raw,"GFDD.DI.09")
        with self.assertRaises(WdiError):parse(RAW["GFDD.DI.09"],"GFDD.DI.11")
    def test_semantic_nonnegative_and_explicit_zero(self):
        indicator="GFDD.DI.09"
        meta,rows=json.loads(RAW[indicator])
        def reparse(meta,rows):
            raw=json.dumps([meta,rows],separators=(",",":")).encode()
            return _parse(raw,indicator,sha256(raw).hexdigest())
        mutated=[dict(r) for r in rows];mutated[0]["value"]=0
        p=reparse(meta,mutated)
        self.assertEqual(p["observations"][0]["value_decimal"],"0")
        self.assertEqual(p["observations"][0]["availability"],"observed")
        for bad in (-1,True,"0",float("nan")):
            m=[dict(r) for r in rows];m[0]["value"]=bad
            with self.subTest(bad=bad),self.assertRaises(WdiError):reparse(meta,m)
        m=[dict(r) for r in rows];del m[0]["value"]
        with self.assertRaises(WdiError):reparse(meta,m)
        with self.assertRaises(WdiError):reparse(dict(meta,sourceid="2"),rows)
        with self.assertRaises(WdiError):reparse(dict(meta,lastupdated="2026-12-16"),rows)
        with self.assertRaises(WdiError):reparse(meta,rows[:-1]+[rows[0]])
        m=[dict(r) for r in rows];m[0]["date"]="2022"
        with self.assertRaises(WdiError):reparse(meta,m)
        m=[dict(r) for r in rows];m[0]["indicator"]=dict(m[0]["indicator"],value="market share")
        with self.assertRaises(WdiError):reparse(meta,m)
