# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Validate exact municipal statistical geographies. Public output aggregate only."""
import argparse,hashlib,json,sqlite3,struct,subprocess,sys,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from shapely import from_wkb,union_all

LAYER_KEYS={'Köln':'Nummer','Stadtbezirk':'Stadtbezir','Stadtteil':'Stadtteil_','Stadtviertel':'Nummer','Statistisches_Quartier':'Nummer'}
GDAL_READ='''import sys,json
from osgeo import ogr
s=ogr.Open(sys.argv[1],0)
if not s or s.GetLayerCount()!=1:raise RuntimeError('layer')
l=s.GetLayer(0);ref=l.GetSpatialRef();r=[]
for f in l:
 g=f.GetGeometryRef();a={f.GetFieldDefnRef(i).GetName():f.GetField(i) for i in range(f.GetFieldCount())};a['OBJECTID']=f.GetFID();r.append({'attrs':a,'area':g.GetArea(),'geometry_valid':bool(g.IsValid())})
print(json.dumps({'crs':ref.GetAuthorityCode(None),'layer':l.GetName(),'rows':r},ensure_ascii=False))'''
def req(x,m):
 if not x:raise ValueError(m)
def sha(f):
 with open(f,'rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def gpkg_geometry(b):
 req(isinstance(b,bytes) and len(b)>=9 and b[:2]==b'GP' and b[2]==0,'GPKG geometry header')
 flags=b[3];req(not flags&16 and not flags&32,'empty/extended GPKG geometry')
 e=(flags>>1)&7;env={0:0,1:32,2:48,3:48,4:64};req(e in env,'GPKG envelope');end='<' if flags&1 else '>';req(struct.unpack_from(end+'i',b,4)[0]==25832,'geometry header CRS');g=from_wkb(b[8+env[e]:]);req(g.geom_type=='MultiPolygon' and not g.is_empty and g.area>0,'geometry type/area');return g

def analyse(root,pins,gdal_python):
 root=Path(root);cap=root/'capabilities.xml';req(sha(cap)==pins['capabilities']['sha256'],'capabilities hash');cx=ET.parse(cap).getroot();license=' '.join(t.text or '' for t in cx.findall('.//{*}AccessConstraints'));req('Zero' in license and '2.0' in license,'WFS source rights signal');cap_types={t.find('{*}Name').text:t.find('{*}DefaultCRS').text for t in cx.findall('.//{*}FeatureType')};rows={};geoms={};summaries={};checks=0
 for p in pins['layers']:
  l=p['layer'];req(l in LAYER_KEYS and l not in rows and p['file']==l+'.gpkg','exact known layer/file');f=root/p['file'];req(f.stat().st_size==p['bytes'] and sha(f)==p['sha256'],'original file bytes');h=root/(l+'-hits.xml');req(sha(h)==p['hits_sha256'],'hits bytes');hits=ET.parse(h).getroot();req(hits.tag=='{http://www.opengis.net/wfs/2.0}FeatureCollection' and int(hits.attrib['numberMatched'])==p['hit_count'] and hits.attrib['numberReturned']=='0','hits count');req(cap_types.get('Basiskarten_kgg:'+l,'').endswith('25832'),'declared CRS')
  c=sqlite3.connect(f'file:{f.resolve()}?mode=ro&immutable=1',uri=True);c.row_factory=sqlite3.Row;req(c.execute('pragma quick_check').fetchone()[0]=='ok','SQLite quick_check');req([tuple(v) for v in c.execute('select table_name,data_type,srs_id from gpkg_contents')]==[(l,'features',25832)],'GPKG layer CRS');req(tuple(c.execute('select table_name,column_name,geometry_type_name,srs_id,z,m from gpkg_geometry_columns').fetchone())==(l,'SHAPE' if l=='Statistisches_Quartier' else 'Shape','MULTIPOLYGON',25832,0,0),'GPKG declared geometry');req(tuple(c.execute("select organization,organization_coordsys_id from gpkg_spatial_ref_sys where srs_id=25832").fetchone())==('EPSG',25832),'GPKG EPSG reference');
  r=[dict(x) for x in c.execute(f'SELECT * FROM "{l}" ORDER BY OBJECTID')];req(len(r)==p['hit_count'],'GPKG row count equals unconstrained hits');raw=[];gm={};key=LAYER_KEYS[l]
  for a in r:
   g=gpkg_geometry(a.pop('SHAPE' if l=='Statistisches_Quartier' else 'Shape'));req(a[key] is not None and a[key] not in gm,'source code uniqueness');gm[a[key]]=g;raw.append(a)
  req(len({x['globalid'] for x in raw})==len(raw),'provider globalid uniqueness within layer');other=json.loads(subprocess.check_output([gdal_python,'-c',GDAL_READ,str(f)],text=True));req(other['crs']=='25832' and other['layer']==l and len(other['rows'])==len(raw),'independent GDAL layer');ot={x['attrs']['OBJECTID']:x for x in other['rows']};diff=[]
  for a in raw:
   b=ot[a['OBJECTID']];req(a==b['attrs'],'independent GDAL native fields');checks+=len(a);g=gm[a[key]];req(abs(g.area-b['area'])<=max(1e-6,g.area*1e-10) and g.is_valid==b['geometry_valid'],'independent GDAL area/topology');checks+=2
   if a.get('st_area_sh') is not None:diff.append(abs(g.area-a['st_area_sh']))
  invalid=sum(not g.is_valid for g in gm.values());area=sum(g.area for g in gm.values());pub=[a.get('Fläche__qm') for a in raw];summaries[l]={'rows':len(raw),'valid':len(raw)-invalid,'invalid':invalid,'source_field_count_excluding_geometry':len(raw[0]),'published_area_nonnull':sum(v is not None for v in pub),'published_area_sum_m2':sum(v for v in pub if v is not None),'computed_shape_area_sum_m2':area,'source_st_area_sh_max_abs_difference_m2':max(diff,default=None),'source_key_field':key,'source_globalid_unique':len(raw)};rows[l]=raw;geoms[l]=gm;c.close()
 req(set(rows)==set(LAYER_KEYS),'five pinned layers');city=next(iter(geoms['Köln'].values()));parent={};coverage={}
 for l in ('Stadtbezirk','Stadtteil','Stadtviertel','Statistisches_Quartier'):
  if not city.is_valid or summaries[l]['invalid']:coverage[l]={'status':'held_invalid_geometry'};continue
  u=union_all(list(geoms[l].values()));coverage[l]={'status':'valid_geometry_diagnostic_only','union_m2':u.area,'additive_area_minus_union_m2':summaries[l]['computed_shape_area_sum_m2']-u.area,'outside_city_m2':u.difference(city).area,'city_uncovered_m2':city.difference(u).area}
 for child,pairs in {'Stadtteil':[('Stadtbezirk','Stadtbezir','Stadtbez00')],'Stadtviertel':[('Stadtteil','Stadtteil_','Stadtteil'),('Stadtbezirk','Stadtbezir','Stadtbez00')],'Statistisches_Quartier':[('Stadtteil','Stadtteil_','Stadtteil'),('Stadtbezirk','Stadtbezir','Stadtbez00')]}.items():
  for par,k,label in pairs:
   idx={a[k]:a for a in rows[par]};missing=0;label_bad=0;outside=[];held=0
   for a in rows[child]:
    b=idx.get(a[k]);
    if b is None:missing+=1;continue
    if a[label]!=b[label]:label_bad+=1
    g=geoms[child][a[LAYER_KEYS[child]]];pg=geoms[par][b[k]]
    if not g.is_valid or not pg.is_valid:held+=1;continue
    outside.append(g.difference(pg).area)
   parent[child+'→'+par]={'roles':len(rows[child]),'native_parent_code_matches':len(rows[child])-missing,'missing_parent':missing,'native_parent_label_mismatch':label_bad,'spatial_diagnostics_valid':len(outside),'held_invalid_geometry':held,'child_outside_parent_m2_sum':sum(outside),'child_outside_parent_m2_max':max(outside,default=None)}
 return {'schema':'cologne_kgg_native_gpkg_v0','source_credit':'Stadt Köln, KGG Sammeldienst WFS, Datenlizenz Deutschland Zero 2.0 per WFS AccessConstraints; changed analysis, source extent mutable','crs':'EPSG:25832','source_layers':summaries,'independent_gdal_field_area_topology_checks':checks,'native_row_roles':sum(len(r) for r in rows.values()),'parent_context':parent,'city_coverage':coverage,'limitations':'Complete for these five captured WFS layer queries, not all KGG layers, legal or historic boundaries, insured objects, hazard, loss or model admission; parent code and geometric diagnostics are separate; no source IDs, coordinates or geometry in public result.'},rows

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--pins',required=True);p.add_argument('--gdal-python',default='/usr/bin/python3');p.add_argument('--private-native-json');a=p.parse_args();result,rows=analyse(a.root,json.load(open(a.pins)),a.gdal_python)
 if a.private_native_json:Path(a.private_native_json).write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
 print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False))
if __name__=='__main__':main()
