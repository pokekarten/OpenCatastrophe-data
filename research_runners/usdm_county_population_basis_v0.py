# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Validate USDM fractional population estimates against Census 2010 county basis."""
import argparse
import csv
from datetime import date,timedelta
from decimal import Decimal as D
from hashlib import sha256
import json
import re
from research_runners.usdm_national_weekly_json_v0 import need,read,unique_pairs

FIELDS=('none','d0','d1','d2','d3','d4')
def census_roster(raw,state_fips):
    need(re.fullmatch('[0-9]{2}',state_fips) is not None,'state FIPS')
    out={}
    for r in csv.DictReader(raw.decode('latin-1').splitlines(),strict=True):
        if r['SUMLEV']!='050' or r['STATE']!=state_fips:continue
        key=r['STATE']+r['COUNTY']
        need(re.fullmatch('[0-9]{5}',key) is not None and key not in out,'unique county FIPS')
        v=int(r['CENSUS2010POP']);need(v>=0 and bool(r['CTYNAME']),'Census denominator')
        out[key]=(r['CTYNAME'],v)
    need(bool(out),'Census roster required')
    return out

def parse(raw,roster,state,day):
    rows=json.loads(raw,parse_float=D,object_pairs_hook=unique_pairs,
                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
    need(type(rows) is list and bool(rows),'nonempty original')
    out={}
    for r in rows:
        f=r['fips']
        need(f in roster and f not in out and r['county']==roster[f][0] and r['state']==state,'county identity')
        need(type(r['statisticFormatID']) is int and r['statisticFormatID']==1,'cumulative format')
        start=day.isoformat()+'T00:00:00'
        need(day.weekday()==1 and r['mapDate']==r['validStart']==start and r['validEnd']==(day+timedelta(days=6)).isoformat()+'T23:59:59','weekly interval')
        vals=[r[k] for k in FIELDS]
        need(all(type(v) in (int,D) and v>=0 for v in vals),'nonnegative numeric values')
        out[f]=tuple(map(D,vals))
    return out

def validate(absolute,percent,census,state,state_fips,day):
    need(re.fullmatch('[A-Z]{2}',state) is not None,'state abbreviation')
    roster=census_roster(census,state_fips)
    a=parse(absolute,roster,state,day);p=parse(percent,roster,state,day)
    need(a.keys()==p.keys(),'paired cohort')
    denmax=D(0);resmax=D(0);checks=0
    totals=[D(0)]*6
    for f,v in a.items():
        den=D(roster[f][1]);q=p[f]
        need(0<=q[-1]<=q[-2]<=q[-3]<=q[-4]<=q[-5]<=100 and abs(q[0]+q[1]-100)<=D('.02'),'percentage nesting')
        need(0<=v[-1]<=v[-2]<=v[-3]<=v[-4]<=v[-5]<=den+D('.1'),'population nesting')
        e=abs(v[0]+v[1]-den);need(e<=D('.1'),'Census denominator mismatch');denmax=max(denmax,e)
        for j,(x,y) in enumerate(zip(v,q)):
            e=abs(x-den*y/100);need(e<=den*D('.00005')+D('.10'),'display rounding consistency')
            resmax=max(resmax,e);checks+=1;totals[j]+=x
    return {'schema':'USDMCountyPopulationBasisV0','state':state,'map_date':day.isoformat(),
            'source_sha256':{k:sha256(v).hexdigest() for k,v in [('absolute',absolute),('percent',percent),('census',census)]},
            'county_denominator_checks':len(a),'population_value_checks':checks,
            'matched_census_2010_total':sum(roster[f][1] for f in a),
            'missing_counties':sorted(roster.keys()-a.keys()),'maximum_denominator_residual':str(denmax),
            'maximum_display_rounding_residual':str(resmax),'category_order':FIELDS,
            'provider_fractional_population_estimates':list(map(str,totals)),
            'actual_affected_population':None,'actual_loss':None,'model_admission':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('absolute','percent','census'):
        p.add_argument(k);p.add_argument('--'+k+'-sha256',required=True)
    p.add_argument('--state',required=True);p.add_argument('--state-fips',required=True);p.add_argument('--day',type=date.fromisoformat,required=True)
    a=p.parse_args();raw=[read(getattr(a,k),getattr(a,k+'_sha256')) for k in ('absolute','percent','census')]
    print(json.dumps(validate(*raw,a.state,a.state_fips,a.day),indent=2,sort_keys=True))
if __name__=='__main__':main()
