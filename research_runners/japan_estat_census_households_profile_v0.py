# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline profile of Japan 2020/2025 Census household tables, source-only household counts."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
SOURCE_URL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032142552&fileKind=0'
SOURCE_SHA256 = '13226960da0f254db57774f146666c1d51443359aec3152bb85d1698dc7f181f'
SOURCE_2025_URL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040506530&fileKind=0'
SOURCE_2025_SHA256 = '24be0333f55a928b37dcdb713f18c336dc61754efb7f81ac2959e17676e3da45'
EDITIONS = {2020: (SOURCE_URL, SOURCE_SHA256, '第１９－４表', 8, 1965),
            2025: (SOURCE_2025_URL, SOURCE_2025_SHA256, '第２４－４表', 7, 1961)}
CATEGORIES = ('0','1','11','12','13','1301','1302','1303','1304','1305','13R1','13R2','13R3','13R4','13R5','14','2','3')
TENURES = {'0','1','11','111','112','113','114','12','2','3'}

def cell_value(cell, strings):
    if cell.find(NS+'f') is not None:
        raise ValueError('formula not source observation')
    value = cell.find(NS+'v')
    if value is None:
        return None
    s = value.text
    kind = cell.get('t', 'n')
    if kind == 's':
        if not s or not s.isdecimal() or int(s)>=len(strings):
            raise ValueError('bad shared string index')
        return strings[int(s)]
    if kind != 'n' or not s or not re.fullmatch(r'\d+',s):
        raise ValueError('unexpected cell representation')
    return int(s)

def parse_row(cells):
    if len(cells)!=22:
        raise ValueError('wrong source row width')
    role,pref,geography,tenure,*values=cells
    if role not in {'0','1','2','3','a'} or not isinstance(geography,str) or not isinstance(tenure,str):
        raise ValueError('source identity')
    code,sep,name=geography.partition('_')
    key=tenure.split('_',1)[0]
    if not sep or not name or not re.fullmatch(r'\d{5}',code) or key not in TENURES:
        raise ValueError('source code')
    if not all(type(v) is int and v>=0 or v=='-' for v in values):
        raise ValueError('missing/invalid household token')
    return role,code,name,key,tuple(None if v=='-' else v for v in values)

def profile(path, expected_sha256=None, *, year=2020):
    if year not in EDITIONS:
        raise ValueError('unsupported census edition')
    source_url, pin, title, category_row, expected_geographies = EDITIONS[year]
    if expected_sha256 is None:
        expected_sha256 = pin
    with path.open('rb') as handle:
        raw_hash=hashlib.file_digest(handle,'sha256').hexdigest()
    if raw_hash!=expected_sha256:
        raise ValueError('original checksum mismatch')
    with ZipFile(path) as z:
        strings=[''.join(t.text or '' for t in si.iter(NS+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS+'si')]
        rows=ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//'+NS+'row')
    identities={}; totals={}; allkeys=set(); counts=Counter()
    header={};numeric=dashes=zero=0
    for row in rows:
        i=int(row.get('r')); tokens={}
        for cell in row.findall(NS+'c'):
            col=re.fullmatch(r'([A-Z]+)\d+',cell.get('r')).group(1)
            if col in tokens: raise ValueError('duplicate source cell')
            tokens[col]=cell_value(cell,strings)
        cols=[tokens.get(chr(65+j)) for j in range(22)]
        if i in (2,category_row,9):header[i]=cols
        if i<11:continue
        role,code,name,key,v=parse_row(cols)
        if (code,key) in allkeys:raise ValueError('duplicate geography/tenure')
        allkeys.add((code,key))
        if identities.setdefault(code,(role,name))!=(role,name):raise ValueError('inconsistent geography')
        numeric+=sum(x is not None for x in v);dashes+=sum(x is None for x in v);zero+=sum(x==0 for x in v)
        if key=='0':counts[role]+=1;totals[code]=v
    if title not in header[2][0] or tuple(v.split('_',1)[0] for v in header[category_row][4:])!=CATEGORIES or header[9][4:]!=['世帯']*18:
        raise ValueError('wrong table headers')
    if len(identities)!=expected_geographies or len(allkeys)!=expected_geographies*len(TENURES) or any((code,key) not in allkeys for code in identities for key in TENURES):
        raise ValueError('incomplete geography/tenure matrix')
    # National, prefecture and municipal/ward rows are not additive.
    return {'schema':'OpenCatJapanEstatCensusHouseholdsProfileV0','source_url':source_url,'original_sha256':raw_hash,'effective_date':f'{year}-10-01','source_rows':len(allkeys),'geographic_roles':len(identities),'geography_role_counts':dict(counts),'numeric_cells':numeric,'dash_cells':dashes,'explicit_zero_cells':zero,'column_codes':CATEGORIES,'national_household_type_counts':totals['00000'],'kumamoto_prefecture_household_type_counts':totals['43000'],'model_input_approved':False,'scope':'Ordinary households by tenure, dwelling structure, building height and separate occupied floor. Not building counts or insured assets. Dashes preserved as null rather than inferred zero. Parent/child geography and tenure totals nonadditive.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--year',type=int,choices=EDITIONS,default=2020)
    a=p.parse_args(); print(json.dumps(profile(a.source,year=a.year),ensure_ascii=False,sort_keys=True,indent=2))
