# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import datetime as dt
import hashlib
import json
import unittest
from pair_predictions import pair

class PairTests(unittest.TestCase):
    def make(self):
        times = [(dt.datetime(2024,9,27)+dt.timedelta(minutes=6*i)).strftime("%Y-%m-%d %H:%M") for i in range(240)]
        return {"metadata":{"id":"8665530"},"data":[{"t":t,"v":"2.1","s":"0.02","q":"v","f":"0,0,0,0"} for t in times]}, {"predictions":[{"t":t,"v":"1.0"} for t in times]}
    def run_pair(self,o,p):
        a,b = json.dumps(o).encode(),json.dumps(p).encode()
        return pair(a,b,hashlib.sha256(a).hexdigest(),hashlib.sha256(b).hexdigest())
    def test_exact_decimal(self):
        o,p = self.make()
        self.assertEqual(self.run_pair(o,p)["peak_residual"]["residual_m"],"1.1")
    def test_duplicate(self):
        o,p = self.make()
        p["predictions"][1]["t"]=p["predictions"][0]["t"]
        with self.assertRaises(ValueError): self.run_pair(o,p)
    def test_missing(self):
        o,p = self.make()
        p["predictions"].pop()
        with self.assertRaises(ValueError): self.run_pair(o,p)
    def test_bad_flag(self):
        o,p = self.make()
        o["data"][0]["q"]="p"
        with self.assertRaises(ValueError): self.run_pair(o,p)
    def test_missing_sigma(self):
        o,p = self.make()
        del o["data"][0]["s"]
        with self.assertRaisesRegex(ValueError, "numeric"): self.run_pair(o,p)
    def test_non_numeric_prediction(self):
        o,p = self.make()
        p["predictions"][0]["v"] = "not-a-number"
        with self.assertRaisesRegex(ValueError, "numeric"): self.run_pair(o,p)
    def test_nonfinite_sigma(self):
        o,p = self.make()
        o["data"][0]["s"] = "NaN"
        with self.assertRaisesRegex(ValueError, "invalid level"): self.run_pair(o,p)
    def test_hash(self):
        with self.assertRaises(ValueError): pair(b"{}",b"{}")

if __name__=="__main__": unittest.main()
