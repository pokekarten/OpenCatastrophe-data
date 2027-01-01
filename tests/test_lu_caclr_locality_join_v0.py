# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from research_runners import lu_caclr_locality_join_v0 as m


def comm(canton, commune, flag):
    return commune+b" "*90+canton+flag


def loc(ident, canton, commune, end=b" "*10):
    return ident+b" "*83+end+b" "*11+canton+b" "+commune+b" "


class CACLR(unittest.TestCase):
    def test_composite_key_not_commune_alone(self):
        x=m.aggregate([comm(b"01",b"02",b"O"),comm(b"03",b"02",b"N")],
          [loc(b"00001",b"01",b"02"),loc(b"00002",b"03",b"02",b"01.01.2020")],[],[])
        self.assertEqual(x["commune_codes_alone"],1)
        self.assertEqual(x["commune_composite_keys"],2)
        self.assertEqual(x["end_date_by_literal_commune_suffix"],{"blank:O":1,"present:N":1})

    def test_bad_pin_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            x=Path(d)/"invalid.zip";x.write_bytes(b"invalid")
            with self.assertRaises(ValueError):m.inspect(x)
        with self.assertRaises(ValueError):
            m.aggregate([comm(b"01",b"02",b"O")]*2,[],[],[])

    @unittest.skipUnless(os.environ.get("CACLR_ORIGINAL"),"actual original opt-in")
    def test_original_sql_independent(self):
        original=Path(os.environ["CACLR_ORIGINAL"])
        receipt=m.inspect(original)["counts"]
        with ZipFile(original) as z:
            c=z.read("COMMUALL").splitlines();l=z.read("LOCALITE").splitlines()
        db=sqlite3.connect(":memory:")
        db.execute("create table c(row blob)");db.execute("create table l(row blob)")
        db.executemany("insert into c values(?)",[(r,) for r in c]);db.executemany("insert into l values(?)",[(r,) for r in l])
        # SQLite substr is one-based and independently handles the join and grouping.
        counts=db.execute("select count(*),count(distinct substr(row,1,2)),count(distinct hex(substr(row,93,2)||substr(row,1,2))) from c").fetchone()
        self.assertEqual(counts,(132,17,132))
        got=db.execute("select length(trim(cast(substr(l.row,89,10) as text)))>0,cast(substr(c.row,95,1) as text),count(*) from l left join c on substr(l.row,110,2)=substr(c.row,93,2) and substr(l.row,113,2)=substr(c.row,1,2) group by 1,2").fetchall()
        self.assertEqual({f"{'present' if b else 'blank'}:{k}":n for b,k,n in got},receipt["end_date_by_literal_commune_suffix"])
        self.assertEqual(sum(n for _,_,n in got),590)
        self.assertEqual(receipt["unmatched_composite_localities"],0)
        self.assertEqual(receipt["unique_locality_ids"],590)
