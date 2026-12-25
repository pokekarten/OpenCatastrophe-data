# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Physical station observation crosscheck only: no grid, damage or loss estimate."""
import csv,io,hashlib,json,zipfile,tomllib,sys
from collections import Counter
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
from pathlib import Path

BASE='https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/historical/'
DESCRIPTION='https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/DESCRIPTION_obsgermany_climate_10min_extreme_wind_en.pdf'
PINS={'00603':'a73b8b24e500bac4f094ff6533c55d59b8e9a11e4f775aa5a2699cc0e978752c','02667':'da9e6dff128a89b05e839269719d30c95ea0c4967db7a42bcbf5827db2579375','15200':'d028715eb8b0136cdcba2e844c4d90ecd398422cad6da29c0674b8acb490b7c3'}
HOURLY_PIN='09d279ce9e8c697e0d3d6dae81fbffea2526c53b7e150c38c57bad8b3a99f356'
HOURLY='research/observations/ciara2020_dwd_original_fx911_three_stations_receipt_20261113.toml'
START=datetime(2020,2,8,tzinfo=timezone.utc); END=datetime(2020,2,12,tzinfo=timezone.utc)
SLOTS={(START+timedelta(minutes=10*i)).strftime('%Y%m%d%H%M') for i in range(1,577)}
HEADER=('STATIONS_ID','MESS_DATUM','QN','FX_10','FNX_10','FMX_10','DX_10','eor')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def measure(rows,station):
    seen={}; missing=0; quality=Counter()
    for row in rows:
        need(len(row)==len(HEADER),'row width')
        ident,t,qn,fx,*_=map(str.strip,row)
        if not ('202002080000'<t<='202002120000'):continue
        need(t in SLOTS and t not in seen,'time grid or duplicate')
        need(ident.isdigit() and ident.zfill(5)==station,'foreign station')
        need(qn.isdigit(),'quality code missing')
        try:v=Decimal(fx)
        except InvalidOperation as exc:raise ValueError('invalid wind')from exc
        need(v.is_finite()and (v==Decimal(-999)or 0<=v<=Decimal(150)),'invalid wind')
        quality[qn]+=1
        if v==Decimal(-999):missing+=1;seen[t]=None
        else:seen[t]=v
    valid={t:v for t,v in seen.items()if v is not None}
    completeness=len(seen)==len(SLOTS) and missing==0
    peak=max(valid.values(),default=None)
    return {'station_id':station,'expected_intervals':len(SLOTS),'observed_intervals':len(seen),'valid_intervals':len(valid),'missing_intervals':len(SLOTS)-len(seen),'missing_sentinel_count':missing,'quality_counts':dict(sorted(quality.items())),'observed_peak_mps':str(peak) if peak is not None else None,'complete_window_peak_mps':str(peak)if completeness else None,'peak_interval_end_utc':[datetime.strptime(t,'%Y%m%d%H%M').replace(tzinfo=timezone.utc).isoformat() for t,v in sorted(valid.items())if v==peak],'complete_window':completeness}

def source(path,station):
    need(station in PINS and path.is_file()and not path.is_symlink()and path.stat().st_size<4_000_000,'archive required')
    raw=path.read_bytes();need(sha(raw)==PINS[station],'pinned source hash')
    product=f'produkt_zehn_min_fx_20200101_20251231_{station}.txt'
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        rows=[i for i in z.infolist()if i.filename==product]
        need(len(rows)==1 and rows[0].file_size<25_000_000 and not rows[0].flag_bits&1,'product envelope')
        with z.open(rows[0])as member:
            reader=csv.reader(io.TextIOWrapper(member,encoding='ascii'),delimiter=';',strict=True)
            need(tuple(map(str.strip,next(reader)))==HEADER,'product header')
            r=measure(reader,station)
    return dict(r,source_url=BASE+f'10minutenwerte_extrema_wind_{station}_20200101_20251231_hist.zip',archive_sha256=sha(raw),archive_bytes=len(raw),parameter='FX_10',units='m/s')

def crosscheck(stations,previous_raw):
    need(sha(previous_raw)==HOURLY_PIN,'prior hourly receipt pin')
    prior=tomllib.loads(previous_raw.decode('utf-8'));old={x['station_id']:x for x in prior['stations']}
    need(set(old)==set(stations)==set(PINS),'station roster mismatch')
    out=[]
    for s in sorted(stations):
        x=stations[s];y=old[s];need(x['station_id']==s and x['archive_sha256']==PINS[s],'station receipt identity')
        v=x['complete_window_peak_mps'];ref=Decimal(str(y['observed_2020_96h_peak_gust_mps']))
        out.append(dict(x,prior_hourly_FX_911_peak_mps=str(ref),prior_hourly_label=y['published_2020_peak_hour_label'],independent_product_peak_equal=None if v is None else Decimal(v)==ref,peak_difference_mps=None if v is None else str(Decimal(v)-ref)))
    return {'schema':'CIARA2020_DWD_10MIN_STATION_PEAK_CROSSCHECK_V0','event_id':'CIARA-2020-02-08-11-NRW','window_start_utc':START.isoformat(),'window_end_utc':END.isoformat(),'interval_convention':'previous ten minutes ending at source UTC timestamp; start exclusive, end inclusive','source_description':DESCRIPTION,'attribution':'Deutscher Wetterdienst (DWD), CDC, 10-minute station observations of extreme wind, historical; CC BY 4.0','prior_hourly_receipt_sha256':HOURLY_PIN,'stations':out,'exact_hourly_interval_alignment_verified':False,'site_instrument_equivalence_verified':False,'grid_footprint':None,'exposure':None,'calibrated_damage':None,'insured_loss':None,'annual_EP':None,'scope':'station-level source corroboration only; no spatial extrapolation or loss calibration'}

def main():
    need(len(sys.argv)==3,'usage: runner ARCHIVE_DIR REPO_ROOT')
    d=Path(sys.argv[1]);w=Path(sys.argv[2]);out=crosscheck({s:source(d/(s+'.zip'),s) for s in PINS},(w/HOURLY).read_bytes())
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':main()
