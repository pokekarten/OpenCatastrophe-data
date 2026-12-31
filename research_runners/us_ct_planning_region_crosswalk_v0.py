# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Validate Census Connecticut legacy county-to-planning region relations offline."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,re
from pathlib import Path

from research_runners.us_pep_housing_geography_v0 import check

SOURCE_URL="https://www2.census.gov/geo/docs/reference/ct_change/ct_cou_to_cousub_crosswalk.txt"
SOURCE_SHA256="13ad002564e30e6dcd1df112fdaa985f2cd0cdb908f7f3017cd2723db294cff8"
HEADER=["STATEFP\n(INCITS38)","OLD_COUNTYFP\n(INCITS31)","OLD_COUNTY_NAMELSAD","NEW_COUNTYFP\n(INCITS31)",
        "NEW_COUNTY_NAMELSAD","COUSUBFP","OLD_COUSUB_GEOID","NEW_COUSUB_GEOID","COUSUB_NAMELSAD",
        "COUSUBNS\n(INCITS446)","COUSUB_LSAD","COUSUB_FUNCSTAT","COUSUB_CLASSFP"]

def parse(raw:bytes,digest:str,expected=(8,9,169,5)):
    check(type(raw) is bytes and 0<len(raw)<1_000_000,"bounded original")
    check(hashlib.sha256(raw).hexdigest()==digest,"exact source hash")
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""),delimiter="|")
    check(next(reader)==HEADER,"exact crosswalk header")
    old,new,towns,undefined,ansi={}, {}, {}, set(),set()
    footer=False;glossary_rows=0
    for row in reader:
        if not row:continue
        if row and row[0]=="GLOSSARY":
            check(not footer,"single glossary boundary");footer=True;continue
        if footer:
            check(len(row)<6 or not row[5],"glossary contains no data role")
            glossary_rows+=1;continue
        check(len(row)==13 and row[0]=="09","CT source row")
        st,a,al,b,bl,t,ag,bg,name,ns,lsad,func,cls=row
        check(bool(re.fullmatch(r"\d{3}",a) and re.fullmatch(r"\d{3}",b) and re.fullmatch(r"\d{5}",t)),"source codes")
        a,b=st+a,st+b
        check(ag==a+t and bg==b+t,"exact composed identifiers")
        check(al and bl and old.setdefault(a,al)==al and new.setdefault(b,bl)==bl,"stable source labels")
        if t=="00000":
            check(func=="F" and cls=="Z9" and (a,b) not in undefined,"undefined subdivision role")
            undefined.add((a,b));continue
        check(t not in towns and re.fullmatch(r"\d{8}",ns) and ns not in ansi and func in ("A","C") and bool(name),"unique town role")
        ansi.add(ns);towns[t]={"legacy_county":a,"planning_region":b,"old_geoid":ag,"new_geoid":bg,"ansi_code":ns,"source_label":name}
    check(footer and glossary_rows>0,"source glossary")
    check((len(old),len(new),len(towns),len(undefined))==expected,"source roster counts")
    pairs={}
    for t,r in towns.items():pairs.setdefault(r["legacy_county"],{}).setdefault(r["planning_region"],[]).append(t)
    check(sum(len(ts) for p in pairs.values() for ts in p.values())==len(towns),"town conservation")
    return {"source_sha256":digest,"legacy_counties":old,"planning_regions":new,"town_roles":towns,
            "undefined_subdivision_pairs":[list(x) for x in sorted(undefined)],"town_relation_candidates":pairs,
            "glossary_rows":glossary_rows,"allocation_weights":None,"actual_exposure":None,"model_input_admitted":False}

def attach_stock(context,pep_roles):
    """Consume existing validated PEP role dictionary, not county interpolation."""
    rows={k:v for k,v in pep_roles.items() if k.startswith("09")}
    check(set(rows)==set(context["planning_regions"]),"exact planning region roster")
    for k,v in rows.items():
        check(v["source_label"]==context["planning_regions"][k]+", Connecticut","exact PEP label")
    return {"regional_stock_roles":rows,"legacy_county_allocations":None,"actual_exposure":None}

def main():
    p=argparse.ArgumentParser();p.add_argument("crosswalk",type=Path);p.add_argument("--sha256",default=SOURCE_SHA256)
    a=p.parse_args();x=parse(a.crosswalk.read_bytes(),a.sha256)
    print(json.dumps(x,sort_keys=True,indent=2))
if __name__=="__main__":main()
