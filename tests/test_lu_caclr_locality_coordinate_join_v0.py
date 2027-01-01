# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from research_runners import lu_caclr_locality_coordinate_join_v0 as m

def coordinate(ident,official="OUI"):
    return ("A","B",ident,"label",official,None,1,2,6.0,49.0)
def locality(ident,end=b" "*10):
    return ident.encode()+b" "*83+end+b" "*17

class LocalityCoordinates(unittest.TestCase):
    def test_exact_not_name_match(self):
        counts=m.aggregate([coordinate("00001"),coordinate(None,"NON")],[locality("00001"),locality("00002",b"01.01.2020")])
        self.assertEqual(counts["exact_id_matches"],1)
        self.assertEqual(counts["unmatched_register_present_end"],1)
        self.assertEqual(counts["nonofficial_without_id"],1)

    def test_bad_identity_or_original_fails(self):
        for rows in ([coordinate("00001"),coordinate("00001")],[coordinate("00001","NON")],[coordinate(None)]):
            with self.assertRaises(ValueError):
                m.aggregate(rows,[])
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.xlsx";p.write_bytes(b"bad")
            with self.assertRaises(ValueError):m.inspect(p,p)

    @unittest.skipUnless(os.environ.get("LOCALITY_COORD_ORIGINAL") and os.environ.get("CACLR_ORIGINAL"),"actual originals opt-in")
    def test_real_independent_sqlite(self):
        import openpyxl
        x=os.environ["LOCALITY_COORD_ORIGINAL"];z=os.environ["CACLR_ORIGINAL"]
        actual=m.inspect(x,z)["counts"]
        w=openpyxl.load_workbook(x,read_only=True,data_only=True)
        try:c=[(r[2],r[4]) for r in w.active.iter_rows(min_row=2,values_only=True) if r[4] is not None]
        finally:w.close()
        with ZipFile(z) as archive:r=[(row[:5].decode(),int(bool(row[88:98].strip()))) for row in archive.read("LOCALITE").splitlines()]
        db=sqlite3.connect(":memory:")
        db.execute("create table c(id text, official text)");db.execute("create table r(id text primary key, end_present int)")
        db.executemany("insert into c values (?,?)",c);db.executemany("insert into r values (?,?)",r)
        self.assertEqual(db.execute("select count(*),count(id),count(distinct id) from c").fetchone(),(988,565,565))
        self.assertEqual(db.execute("select count(*),sum(r.end_present) from c join r using(id)").fetchone(),(565,0))
        self.assertEqual(db.execute("select count(*),sum(r.end_present) from r left join c using(id) where c.id is null").fetchone(),(25,25))
        self.assertEqual((actual["coordinate_rows"],actual["exact_id_matches"],actual["register_ids_absent_in_coordinate_file"]),(988,565,25))
