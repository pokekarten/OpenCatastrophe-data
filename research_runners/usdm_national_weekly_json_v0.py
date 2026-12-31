# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Validate supplied national USDM cumulative, categorical and DSCI JSON editions."""
import argparse
from datetime import date,timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from research_runners.usdm_kern_2022_q3_area_v0 import reconcile

def need(c,m):
    if not c:raise ValueError(m)

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON object key')
        out[k]=v
    return out

def parse(raw,kind,region):
    rows=json.loads(raw,parse_float=Decimal,object_pairs_hook=unique_pairs,
                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
    need(isinstance(rows,list) and rows,'nonempty JSON array required')
    result={}
    for row in rows:
        need(isinstance(row,dict),'source row object')
        day=date.fromisoformat(row['mapDate'][:10])
        need(row['mapDate']==day.isoformat()+'T00:00:00' and day.weekday()==1 and day not in result,'unique Tuesday map')
        if kind=='dsci':
            need(row['name']==region and type(row['dsci']) is int and 0<=row['dsci']<=500,'DSCI source identity/domain')
            result[day]=row['dsci']
        else:
            need(row['areaOfInterest']==region and type(row['statisticFormatID']) is int and row['statisticFormatID']=={'cumulative':1,'categorical':2}[kind],'source area/representation')
            need(row['validStart']==row['mapDate'] and row['validEnd']==(day+timedelta(days=6)).isoformat()+'T23:59:59','weekly map interval')
            cells=tuple(row[k] for k in ('none','d0','d1','d2','d3','d4'))
            need(all(type(v) in (int,Decimal) and 0<=v<=100 for v in cells),'numeric area domain')
            result[day]=tuple(Decimal(v) for v in cells)
    return result

def read(path,expected):
    raw=Path(path).read_bytes()
    need(sha256(raw).hexdigest()==expected,'exact original SHA256')
    return raw

def validate(cumulative,categorical,dsci,region,start,end):
    need(region == 'CONUS' and start<=end,'declared source region/window')
    sets=[parse(data,kind,region)for data,kind in [(cumulative,'cumulative'),(categorical,'categorical'),(dsci,'dsci')]]
    c,k,d=sets;need(set(c)==set(k)==set(d),'same keyed map roster')
    first=start-timedelta(days=(start.weekday()-1)%7)
    expected=set()
    while first<=end:
        expected.add(first);first+=timedelta(weeks=1)
    need(set(c)<=expected,'map outside requested validity window')
    rows=[]
    for day in sorted(c):
        x,y=reconcile(c[day],k[day],d[day])
        last=day+timedelta(days=6)
        rows.append({'map_date':day.isoformat(),'valid_end_inclusive':last.isoformat(),
                     'days_in_requested_window':(min(last,end)-max(day,start)).days+1,
                     'reported_dsci':d[day],'cumulative_dsci_from_area':str(x),'categorical_dsci_from_area':str(y),
                     'd4_area_pct':str(c[day][-1])})
    missing=sorted(expected-set(c))
    return {'schema':'USDMNationalWeeklyJSONV0','region':region,'requested_start':start.isoformat(),'requested_end':end.isoformat(),
            'source_sha256':{n:sha256(v).hexdigest()for n,v in zip(('cumulative','categorical','dsci'),(cumulative,categorical,dsci))},
            'weekly_rows':rows,'missing_map_dates':[x.isoformat()for x in missing],'covered_days':sum(x['days_in_requested_window']for x in rows),
            'requested_days':(end-start).days+1,'point_in_time_publication_verified':False,'actual_loss':None,'model_admission':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('cumulative','categorical','dsci'):
        p.add_argument(k);p.add_argument('--'+k+'-sha256',required=True)
    p.add_argument('--region',default='CONUS');p.add_argument('--start',type=date.fromisoformat,required=True);p.add_argument('--end',type=date.fromisoformat,required=True)
    a=p.parse_args();raw=[read(getattr(a,k),getattr(a,k+'_sha256'))for k in ('cumulative','categorical','dsci')]
    print(json.dumps(validate(*raw,a.region,a.start,a.end),indent=2,sort_keys=True))
if __name__=='__main__':main()
