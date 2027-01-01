"""Read exact FireM3 daily satellite detection files; emit only aggregate evidence."""
import argparse,csv,hashlib,io,json
from collections import Counter
from datetime import date,datetime,timezone
from decimal import Decimal
from pathlib import Path

FIELDS=("lat","lon","rep_date","source","sensor","fwi","fuel","ros","sfc","tfc","bfc","hfi","estarea")
def parse(raw, expected_sha, source_day):
    if hashlib.sha256(raw).hexdigest()!=expected_sha:raise ValueError("source SHA mismatch")
    day=date.fromisoformat(source_day)
    if day.isoformat()!=source_day:raise ValueError("date format")
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),skipinitialspace=True)
    if tuple(reader.fieldnames or ())!=FIELDS:raise ValueError("unexpected schema")
    sensors=Counter();times=set();keys=set();n=0
    for r in reader:
        if None in r or any(x is None for x in r.values()):raise ValueError("bad row")
        lat,lon=Decimal(r["lat"]),Decimal(r["lon"])
        if not lat.is_finite() or not lon.is_finite() or not -90<=lat<=90 or not -180<=lon<=180:raise ValueError("coordinate range")
        t=datetime.strptime(r["rep_date"],"%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        if t.date()!=day or not r["sensor"] or not r["source"]:raise ValueError("date or sensor")
        sensors[r["sensor"]]+=1;times.add(t);keys.add((r["sensor"],t,lat,lon));n+=1
    if not n:raise ValueError("empty response; no observed coverage claim")
    return {"provider_source":"CWFIS FireM3","source_day":source_day,"source_sha256":expected_sha,
        "source_bytes":len(raw),"satellite_detection_rows":n,"exact_sensor_time_coordinate_keys":len(keys),
        "detections_by_sensor":dict(sorted(sensors.items())),"distinct_detection_times":len(times),
        "utc_first":min(times).isoformat(),"utc_last":max(times).isoformat(),
        "unique_wildfire_events":None,"country_specific_detections":None,"observed_no_fire_coverage":None,
        "burned_area":None,"insured_loss":None,"model_input_approved":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("csv");ap.add_argument("--sha256",required=True);ap.add_argument("--day",required=True);a=ap.parse_args()
    print(json.dumps(parse(Path(a.csv).read_bytes(),a.sha256,a.day),sort_keys=True,separators=(",",":")))
