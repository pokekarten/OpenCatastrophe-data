#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline time-coordinate audit for hash-pinned NOAA bulk details.

Local event date/time is not release time, and an event ID is not an
independent catastrophe. Only explicitly signed timezone offsets are parsed.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import json
import re

from research_runners.noaa_storm_events_relational_audit_v0 import _table, _id, StormAuditError

TIME_FIELDS=("EVENT_ID","YEAR","CZ_TIMEZONE", *(p+"_"+s for p in ("BEGIN","END") for s in ("YEARMONTH","DAY","TIME","DATE_TIME")))
MONTHS="JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def local_time(row, prefix):
    ym,day,clock,text=(row[prefix+"_"+s] for s in ("YEARMONTH","DAY","TIME","DATE_TIME"))
    if not (re.fullmatch(r"[0-9]{6}",ym) and re.fullmatch(r"[0-9]{1,2}",day) and re.fullmatch(r"[0-9]{1,4}",clock)):
        raise StormAuditError("malformed numeric local clock")
    h,m=divmod(int(clock),100)
    try: dt=datetime(int(ym[:4]),int(ym[4:]),int(day),h,m)
    except ValueError as exc: raise StormAuditError("invalid local clock") from exc
    match=re.fullmatch(r"([0-9]{1,2})-([A-Z]{3})-([0-9]{2}) ([0-9]{2}):([0-9]{2}):([0-9]{2})",text)
    if not match or match[2] not in MONTHS:
        raise StormAuditError("malformed text local clock")
    parts=(int(match[1]),MONTHS.index(match[2])+1,int(match[3]),int(match[4]),int(match[5]),int(match[6]))
    if parts!=(dt.day,dt.month,dt.year%100,dt.hour,dt.minute,dt.second):
        raise StormAuditError("numeric/text local clock disagreement")
    return dt

def time_role(row):
    begin,end=(local_time(row,p) for p in ("BEGIN","END"))
    if row["YEAR"]!=str(begin.year) or end<begin:
        raise StormAuditError("data year or chronology contradiction")
    code=row["CZ_TIMEZONE"]
    match=re.fullmatch(r"[A-Z]{2,5}([+-][0-9]{1,2})",code)
    offset=int(match[1]) if match else None
    if offset is None or not -12<=offset<=14:
        return begin,end,None,None
    tz=timezone(timedelta(hours=offset))
    return begin,end,begin.replace(tzinfo=tz).astimezone(timezone.utc),end.replace(tzinfo=tz).astimezone(timezone.utc)

def audit(blob,pin):
    rows=_table("details",blob,pin,keep=TIME_FIELDS)
    if not rows: raise StormAuditError("empty source")
    seen=set(); codes=Counter(); unknown=Counter(); changes=Counter(); years=Counter(); zeros=0
    for row in rows:
        key=_id(row["EVENT_ID"])
        if key in seen: raise StormAuditError("duplicate event ID")
        seen.add(key)
        b,e,ub,ue=time_role(row)
        codes[row["CZ_TIMEZONE"]]+=1
        years[str(b.year)]+=1
        zeros+=b==e
        if ub is None: unknown[row["CZ_TIMEZONE"]]+=1; continue
        changes["begin_utc_date_differs"]+=ub.date()!=b.date()
        changes["end_utc_date_differs"]+=ue.date()!=e.date()
        changes["begin_utc_year_differs"]+=ub.year!=b.year
        changes["end_utc_year_differs"]+=ue.year!=e.year
    return {"schema":"OpenCatNoaaStormTimeAudit-v0","compressed_sha256":pin,"source_parent_rows":len(seen),
            "local_year_counts":dict(years),"source_timezone_codes":dict(codes),"zero_reported_duration_rows":zeros,
            "explicit_offset_rows":len(seen)-sum(unknown.values()),"unresolved_offset_codes":dict(unknown),
            "utc_conversion_candidate_date_changes":dict(changes),"source_clock_checks":2*len(seen),
            "scope":"Reported local clock agreement and candidate offset conversion only. No DST inference, missing/unsigned offset not assumed; UTC not a certification of physical event times. No event merge, source publication time, primary-loss or model-admission inference."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("details",type=Path);p.add_argument("sha256")
    a=p.parse_args()
    print(json.dumps(audit(a.details.read_bytes(),a.sha256),sort_keys=True,separators=(",",":")))
