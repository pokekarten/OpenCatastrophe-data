# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic table/shell validation regressions; no external data bytes."""
import unittest
from hashlib import sha256
from research_runners.us_acs_housing_marginals_v0 import validate, SourceError

TABLE="B25024"
HEADER="|".join(["GEO_ID"]+[f"{TABLE}_{k}{i:03}" for i in range(1,12) for k in ("E","M")])
SHELL=("Table ID|Line|Indent|Unique ID|Label|Title|Universe|Type\n"+"\n".join(
    f"{TABLE}|{i}.0|{int(i>1)}|{TABLE}_{i:03}|"+("Total:" if i==1 else "synthetic "+str(i))+"|Units in Structure|Housing units|int"
    for i in range(1,12))).encode()
def row(total="10",category="1"):
    return "|".join(["0500000US99001",total,"2"]+[v for _ in range(10) for v in (category,"1")])
def fixture(data,shell=SHELL,ids=None):
    raw=(HEADER+"\n"+data+"\n").encode()
    return validate(raw,shell,TABLE,ids or ["99001","99003"],sha256(raw).hexdigest(),sha256(shell).hexdigest())
class Marginal(unittest.TestCase):
    def test_partition_and_missing(self):
        r=fixture(row());self.assertEqual(r["checked_complete_partitions"],1)
        self.assertEqual(r["county_roles"]["99001"]["B25024_001"]["estimate"],10)
        self.assertIsNone(r["county_roles"]["99003"]);self.assertFalse(r["model_input_approved"])
    def test_suppressed(self):
        r=fixture(row(total="N",category="-666666666"))
        self.assertEqual(r["checked_complete_partitions"],0)
        self.assertIsNone(r["county_roles"]["99001"]["B25024_002"]["estimate"])
    def test_bad_partition_and_duplicate(self):
        for d in (row(total="11"),row()+"\n"+row(),row(category="-1"),row()+"|extra"):
            with self.subTest(d=d), self.assertRaises(SourceError):fixture(d)
    def test_bad_shell_and_county(self):
        with self.assertRaises(SourceError): fixture(row(),SHELL.replace(b"Housing units",b"Buildings"))
        with self.assertRaises(SourceError): fixture(row(),ids=["99000"])
        with self.assertRaises(SourceError): validate(b"x",SHELL,TABLE,["99001"],"0"*64,sha256(SHELL).hexdigest())
