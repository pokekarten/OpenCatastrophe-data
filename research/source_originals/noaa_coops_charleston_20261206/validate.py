#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded original NOAA CO-OPS water-level JSON validator (stdlib only)."""
import argparse, datetime as dt, hashlib, json, math, pathlib
STATION='8665530'
EXPECTED_SHA='a8fa45bc4417feb222355506ba87d856b30989643b495354fe1eaf79cc6209b6'
URL='https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240927&end_date=20240927&station=8665530&product=water_level&datum=MLLW&time_zone=gmt&units=metric&format=json'
def _unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result

def validate(raw, expected_sha=EXPECTED_SHA):
    sha=hashlib.sha256(raw).hexdigest()
    if expected_sha and sha!=expected_sha: raise ValueError('original byte SHA mismatch')
    doc=json.loads(raw, object_pairs_hook=_unique_keys);meta=doc['metadata']
    if meta['id']!=STATION: raise ValueError('wrong station')
    if not (abs(float(meta['lat'])-32.7808)<1e-7 and abs(float(meta['lon'])+79.9236)<1e-7): raise ValueError('wrong station coordinates')
    rows=doc['data']
    if len(rows)!=240: raise ValueError(f'expected 240, got {len(rows)}')
    values=[];timestamps=[]
    for i,r in enumerate(rows):
        timestamp=dt.datetime.strptime(r['t'],'%Y-%m-%d %H:%M')
        if timestamp!=dt.datetime(2024,9,27)+dt.timedelta(minutes=6*i): raise ValueError('timestamp cadence mismatch')
        if r['q']!='v' or r['f']!='0,0,0,0': raise ValueError('unverified quality flag')
        value=float(r['v'])
        if not (math.isfinite(value) and -20<value<30): raise ValueError('invalid water level')
        values.append(value);timestamps.append(timestamp.isoformat()+'Z')
    return dict(source_id='us.noaa.coops.charleston-8665530.water-level.20240927',provider='NOAA CO-OPS',station=STATION,utc_date='2024-09-27',units='m',vertical_datum='MLLW',time_zone='GMT',crs='EPSG:4326 station point only',rows=len(rows),first_utc=timestamps[0],last_utc=timestamps[-1],min_m=min(values),max_m=max(values),sha256=sha,original_url=URL,model_use='station-point coastal water-level observation; not a surge-only signal or inundation raster',status='original accessed; QC pending independent rerun and legal/Neon gate')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--no-pinned-sha',action='store_true');args=p.parse_args()
    print(json.dumps(validate(pathlib.Path(args.input).read_bytes(),None if args.no_pinned_sha else EXPECTED_SHA),indent=2))
