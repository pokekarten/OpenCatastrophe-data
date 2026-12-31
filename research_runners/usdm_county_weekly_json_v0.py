# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Reconcile supplied USDM CountyStatistics area and DSCI JSON by FIPS and map date."""
import argparse
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import json
import re

from research_runners.usdm_national_weekly_json_v0 import need, read, unique_pairs
from research_runners.usdm_kern_2022_q3_area_v0 import reconcile


def parse(raw, kind, state, roster, day):
    rows = json.loads(raw, parse_float=Decimal, object_pairs_hook=unique_pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
    need(type(rows) is list and rows, 'nonempty original rows')
    result = {}
    for row in rows:
        need(type(row) is dict, 'row object')
        fips = row['fips']
        need(type(fips) is str and re.fullmatch(r'[0-9]{5}', fips)
             and fips in roster and fips not in result, 'county roster and uniqueness')
        need(row['county'] == roster[fips] and row['state'] == state, 'county identity')
        need(row['mapDate'] == day.isoformat()+'T00:00:00' and day.weekday() == 1, 'Tuesday map')
        if kind == 'dsci':
            need(type(row['dsci']) is int and 0 <= row['dsci'] <= 500, 'DSCI domain')
            result[fips] = row['dsci']
        else:
            need(type(row['statisticFormatID']) is int and row['statisticFormatID'] == 1,
                 'cumulative representation')
            need(row['validStart'] == row['mapDate'] and row['validEnd'] ==
                 (day+timedelta(days=6)).isoformat()+'T23:59:59', 'weekly interval')
            fields = tuple(row[k] for k in ('none','d0','d1','d2','d3','d4'))
            need(all(type(v) in (int,Decimal) and 0<=v<=100 for v in fields), 'area domain')
            result[fips] = tuple(Decimal(v) for v in fields)
    return result


def validate(area, dsci, state, roster, day):
    """Roster maps source FIPS to authoritative county names; missing roles stay explicit."""
    need(type(state) is str and re.fullmatch('[A-Z]{2}',state) and bool(roster)
         and all(type(fid) is str and re.fullmatch(r'[0-9]{5}',fid) and type(name) is str
                 and name for fid,name in roster.items()), 'declared roster')
    a = parse(area,'area',state,roster,day)
    d = parse(dsci,'dsci',state,roster,day)
    need(set(a)==set(d), 'area/DSCI roster mismatch')
    roles=[]
    for fips,c in sorted(a.items()):
        # Exclusive areas are derived, not independently downloaded categorical observations.
        k=(c[0],)+tuple(c[i]-c[i+1] for i in range(1,5))+(c[-1],)
        x,y=reconcile(c,k,d[fips])
        need(x==y,'derived cumulative/exclusive identity')
        roles.append({'fips':fips,'county':roster[fips],'reported_dsci':d[fips],
                      'derived_dsci':str(x),'d4_area_pct':str(c[-1])})
    return {'schema':'USDMCountyWeeklyJSONV0','state':state,'map_date':day.isoformat(),
            'source_sha256':{'area':sha256(area).hexdigest(),'dsci':sha256(dsci).hexdigest()},
            'county_roles':roles,'missing_county_fips':sorted(set(roster)-set(a)),
            'categorical_independent':False,'point_in_time_publication_verified':False,
            'actual_affected_population':None,'actual_loss':None,'model_admission':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('area','dsci','roster'):
        p.add_argument(k)
        p.add_argument('--'+k+'-sha256',required=True)
    p.add_argument('--state',required=True)
    p.add_argument('--day',type=date.fromisoformat,required=True)
    a=p.parse_args()
    raws=[read(getattr(a,k),getattr(a,k+'_sha256')) for k in ('area','dsci','roster')]
    roster=json.loads(raws[2],object_pairs_hook=unique_pairs)
    result=validate(raws[0],raws[1],a.state,roster,a.day)
    result['source_sha256']['roster']=sha256(raws[2]).hexdigest()
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
