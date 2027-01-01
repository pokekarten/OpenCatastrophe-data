import hashlib,os,sys,unittest,csv,sqlite3
from pathlib import Path
from collections import Counter
from datetime import datetime

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cwfis_firem3_daily_receipt import parse

PINS={"2026-01-13":"6535b2164ebedf2cd63cb065638d2e4177f3835a00bdd9390e57ad47b8a2de3b",
      "2026-01-14":"453f73c328c413afbda1825d5aaaee37e12b9ab981c814bf7a50ec9ac7185688"}

class Tests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("CWFIS_RAW_DIR"),"exact source files required")
    def test_actual(self):
        folder=Path(os.environ["CWFIS_RAW_DIR"])
        for d,pin in PINS.items():
            with self.subTest(d=d):
                p=folder/(d.replace("-","")+".csv")
                a=parse(p.read_bytes(),pin,d)
                with p.open(newline="") as f:
                    rows=list(csv.reader(f,skipinitialspace=True))[1:]
                with sqlite3.connect(":memory:") as db:
                    db.execute("create table r(lat,lon,t,source,sensor)")
                    db.executemany("insert into r values(?,?,?,?,?)",[x[:5] for x in rows])
                    c=db.execute("select sensor,count(*) from r group by sensor").fetchall()
                    n,ts,lo,hi=db.execute("select count(*),count(distinct t),min(t),max(t) from r").fetchone()
                    k=db.execute("select count(*) from (select distinct lat,lon,t,sensor from r)").fetchone()[0]
                self.assertEqual((a["satellite_detection_rows"],a["detections_by_sensor"],a["exact_sensor_time_coordinate_keys"],a["distinct_detection_times"]),(n,dict(c),k,ts))
                self.assertEqual((a["utc_first"],a["utc_last"]),(lo.replace(" ","T")+"+00:00",hi.replace(" ","T")+"+00:00"))
                self.assertIsNone(a["unique_wildfire_events"]);self.assertIsNone(a["country_specific_detections"]);self.assertFalse(a["model_input_approved"])
                with self.assertRaises(ValueError):parse(p.read_bytes()+b" ",pin,d)
    def test_incorrect_date_and_empty(self):
        raw=b"lat,lon,rep_date,source,sensor,fwi,fuel,ros,sfc,tfc,bfc,hfi,estarea\n1,2,2026-01-13 00:00:00,x,MODIS,0,x,0,0,0,0,0,0\n"
        with self.assertRaises(ValueError):parse(raw,hashlib.sha256(raw).hexdigest(),"2026-01-14")
        empty=raw.splitlines(keepends=True)[0]
        with self.assertRaises(ValueError):parse(empty,hashlib.sha256(empty).hexdigest(),"2026-01-13")

if __name__=="__main__":unittest.main()
