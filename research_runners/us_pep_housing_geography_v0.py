# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline validation of national Census PEP housing and Gazetteer county roles."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

N={"s":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
MAX_BYTES=20_000_000

class SourceError(ValueError):
    pass

def check(ok,label):
    if not ok: raise SourceError(label)

def pinned(raw,digest):
    check(isinstance(raw,bytes) and 0<len(raw)<=MAX_BYTES,"source byte bound")
    check(bool(re.fullmatch(r"[a-f0-9]{64}",digest or "")) and hashlib.sha256(raw).hexdigest()==digest,"source hash")
    return ZipFile(io.BytesIO(raw))

def member(z,name):
    matches=[v for v in z.infolist() if v.filename==name]
    check(len(matches)==1 and matches[0].file_size<=MAX_BYTES,"bounded unique ZIP member")
    return z.read(matches[0])

def housing_rows(rows,year):
    check(year in (2024,2025),"supported release edition")
    check(rows[1].get("A")==f"Annual Estimates of Housing Units for Counties in the United States: April 1, 2020 to July 1, {year}","title")
    years=list(range(2020,year+1)); cols="BCDEFGH"[:len(years)+1]
    check([rows[3].get(k) for k in cols[1:]]==years and rows[4].get("A")=="United States","vintage and national row")
    check(any(r.get("A")==f"Release Date: May {year+1}" for r in rows),"release date")
    keys=["2020-04-01_base"]+[f"{y}-07-01" for y in years]
    def vals(r):
        check(all(type(r.get(k)) is int and r[k]>=0 for k in cols),"housing count")
        return dict(zip(keys,[r[k] for k in cols],strict=True))
    total=vals(rows[4]); county={}; undotted=[]
    for r in rows[5:]:
        label=r.get("A")
        if not isinstance(label,str) or not any(k in r for k in cols):continue
        check(", " in label and all(k in r for k in cols),"county scope and width")
        name=label.removeprefix(".")
        check(name not in county,"duplicate county name")
        county[name]=vals(r)
        if not label.startswith("."):undotted.append(name)
    check(county and all(sum(v[k] for v in county.values())==x for k,x in total.items()),"national conservation")
    return county,total,undotted

def workbook(raw,digest,year):
    with pinned(raw,digest) as z:
        strings=["".join(t.text or "" for t in si.findall(".//s:t",N)) for si in ET.fromstring(member(z,"xl/sharedStrings.xml")).findall("s:si",N)]
        root=ET.fromstring(member(z,"xl/worksheets/sheet1.xml"))
    rows=[]
    for r in root.findall("s:sheetData/s:row",N):
        row={}
        for c in r.findall("s:c",N):
            v=c.find("s:v",N)
            if v is None:continue
            col=c.attrib["r"].rstrip("0123456789");check(col not in row,"duplicate cell")
            check(c.find("s:f",N) is None,"formula not accepted")
            row[col]=strings[int(v.text)] if c.get("t")=="s" else int(v.text)
        rows.append(row)
    return housing_rows(rows,year)

def gazetteer(raw,digest,year,kind):
    with pinned(raw,digest) as z:
        name=f"{year}_Gaz_"+("counties" if kind=="county" else "state")+"_national.txt"
        check(z.namelist()==[name],"archive layout")
        b=member(z,name)
    return [{k.strip():v.strip() for k,v in r.items()} for r in csv.DictReader([l.rstrip() for l in b.decode("utf-8-sig").splitlines()],delimiter="\t" if year==2024 else "|")]

def join(county,total,states,geos,year):
    st={};stateids=set()
    for r in states:
        g=r["GEOID"];check(re.fullmatch(r"\d{2}",g) and r["USPS"] not in st and g not in stateids,"state ID")
        if year==2025:check(r["GEOIDFQ"]=="0400000US"+g,"state FQ")
        st[r["USPS"]]=(g,r["NAME"]);stateids.add(g)
    ix={};ids=set();pr=[]
    for r in geos:
        g=r["GEOID"];s=r["USPS"]
        check(s in st and re.fullmatch(r"\d{5}",g) and g[:2]==st[s][0] and g not in ids,"county ID")
        ids.add(g)
        if year==2025:check(r["GEOIDFQ"]=="0500000US"+g,"county FQ")
        if s=="PR":pr.append(g);continue
        name=r["NAME"]+", "+st[s][1];check(name not in ix,"duplicate county label");ix[name]=g
    check(set(ix)==set(county),"exact county roster match")
    roles={g:{"source_label":name,"housing_units":county[name]} for name,g in ix.items()}
    check(all(sum(v["housing_units"][k] for v in roles.values())==x for k,x in total.items()),"join conservation")
    return roles,pr

def validate(pep,county,state,hashes,year):
    c,t,u=workbook(pep,hashes["pep"],year)
    rows,pr=join(c,t,gazetteer(state,hashes["state"],year,"state"),gazetteer(county,hashes["county"],year,"county"),year)
    return {"edition":year,"source_hashes":hashes,"county_roles":rows,"national_totals":t,"undotted_labels":u,
            "gazetteer_puerto_rico_outside_scope":pr,"actual_affected_assets":None,"model_input_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("pep","county","state"):
        p.add_argument(k,type=Path);p.add_argument("--"+k+"-sha256",required=True)
    p.add_argument("--year",type=int,choices=(2024,2025),required=True)
    a=p.parse_args()
    def read(path):
        with path.open("rb") as f:return f.read(MAX_BYTES+1)
    print(json.dumps(validate(read(a.pep),read(a.county),read(a.state),{k:getattr(a,k+"_sha256") for k in ("pep","county","state")},a.year),sort_keys=True))
if __name__=="__main__":main()
