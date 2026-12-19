# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
#!/usr/bin/env python3
"""Ciara conditional expected physical damage bounds from prior source aggregates.
No per-cell gust reconstruction; hypothetical Schwierz response, not insured loss.
"""
import argparse, csv, hashlib, io, json, zipfile
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_FLOOR, ROUND_CEILING, localcontext
from pathlib import Path

MEMBER_SHA = {
    'account.csv':'fe5f7fc20bc2fbd4001c79a169d7cac5a925f71b83059737c29632658c9e20a0',
    'location.csv':'c3ebcba4ab7279e4275cbb867c20271109935d0e8ba1063dbf67231a2547df3c',
    'physical_candidate_evidence.csv':'360ed86bd5ebda1346132951755ba8507c5eac97a7716b8b2e7291f8d41df207',
    'manifest.json':'b4713a9a09a55193d39b64550bc1408ba588303d8a4e658f05536b3dbe14b416',
}
# Prior original-source run 43489088388; source-reported float64 aggregates.
LO=D('30.28105926513672'); HI=D('34.43796157836914'); MEAN=D('31.67299538469392')
# Conservative 1e-10 m/s margin for source aggregate floating arithmetic.
EPS=D('0.0000000001')
TIV=4826029500

def sha(b): return hashlib.sha256(b).hexdigest()

def read_exposure(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>2_000_000: raise ValueError('bounded archive required')
    raw=path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members=z.infolist()
        if len(members)!=4 or {x.filename for x in members}!=set(MEMBER_SHA) or any(x.is_dir() or x.flag_bits&1 or x.file_size>16_000_000 for x in members) or sum(x.file_size for x in members)>32_000_000 or z.testzip() is not None: raise ValueError('archive envelope or CRC mismatch')
        data={n:z.read(n) for n in MEMBER_SHA}
    if any(sha(data[n])!=h for n,h in MEMBER_SHA.items()): raise ValueError('frozen member SHA mismatch')
    m=json.loads(data['manifest.json'])
    if m['source_original_2022_HU_complete_archive_SHA256']!='10e5b9fd1d299ef0efa883bfadce7c4c3fd2ed7b42076557cbdff887a0d277da' or m['model_input_approved'] is not False: raise ValueError('manifest source mismatch')
    def rows(n): return list(csv.DictReader(io.StringIO(data[n].decode()),strict=True))
    loc,acc,phy=map(rows,('location.csv','account.csv','physical_candidate_evidence.csv'))
    ids={r['LocNumber'] for r in loc}
    if len(loc)!=10000 or len(acc)!=10000 or len(phy)!=10000 or len(ids)!=10000 or ids!={r['AccNumber'] for r in acc} or ids!={r['LocNumber'] for r in phy}: raise ValueError('roster mismatch')
    if len({r['SourceOiSHA256'] for r in phy})!=10000 or any(r['SourcePhysicalCandidateNotInsuredSite']!='true' for r in phy): raise ValueError('source provenance mismatch')
    counts=Counter(); values=Counter(); counties=set()
    for r in loc:
        a,b=(D(r[k])*4 for k in ('Latitude','Longitude'))
        if any(x%1==D('.5') for x in (a,b)): raise ValueError('grid midpoint')
        key=tuple(int(x.to_integral_value(rounding=ROUND_HALF_UP)) for x in (a,b))
        if not (201<=key[0]<=210 and 23<=key[1]<=38): raise ValueError('outside source grid')
        counts[key]+=1; values[key]+=int(r['BuildingTIV']); counties.add(r['LocGroup'])
    sig=sha(''.join(f'{a}:{b}:{counts[a,b]}\n' for a,b in sorted(counts)).encode())
    if len(counts)!=93 or len(counties)!=53 or sum(values.values())!=TIV or sig!='de10099a9b79febb1a254bc765dc477a47589cb1f49ba75415bfe6b9723c2ebd': raise ValueError('historical exposure mismatch')
    return raw, counts, values

# Published Schwierz PAA/MDD numerical knots (30 and 35 m/s only),
# attributed to Schwierz et al. (2010), CLIMADA storm impact reference.
# Independently authored exact interpolation, no CLIMADA code imported.
def damage_ratio(v):
    if not D(30)<=v<=D(35): raise ValueError('outside linear-knot interval')
    t=(v-30)/5
    return (D('.00676')+t*(D('.03921')-D('.00676')))*(D('.00177515')+t*(D('.00367253')-D('.00177515')))

def bounds(tiv, lo, hi, mean_lo, mean_hi):
    if (tiv<=0 or not lo<hi or not lo<=mean_lo<=mean_hi<=hi
        or any(not v.is_finite() for v in (lo,hi,mean_lo,mean_hi))):
        raise ValueError('invalid support, mean or total insured value')
    # Product of positive increasing affine functions is increasing convex.
    # Jensen lower bound and secant upper bound for TIV-weighted E[f(V)].
    lower=D(tiv)*damage_ratio(mean_lo)
    t=(mean_hi-lo)/(hi-lo)
    upper=D(tiv)*((1-t)*damage_ratio(lo)+t*damage_ratio(hi))
    return lower,upper

def write_result(path, result):
    """Create a fresh local receipt without following or replacing a target."""
    if path.is_symlink() or path.exists() or not path.parent.is_dir():
        raise ValueError('output must be a fresh path in an existing directory')
    payload=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode('utf-8')
    with path.open('xb') as stream:
        stream.write(payload)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    raw,counts,values=read_exposure(a.archive)
    with localcontext() as c:
        c.prec=45
        lo,hi=bounds(TIV,LO-EPS,HI+EPS,MEAN-EPS,MEAN+EPS)
        money=lambda x, rounding: str(x.quantize(D('.01'),rounding=rounding))
        # If rounding every site to cents, aggregate deviation <= 50 EUR.
        result={'source_derived_archive_sha256':sha(raw),'source_weather_run':43489088388,'source_weather_grid_decoded_sha256':'5fb7c41963a94f88ee3651b51bfa84cc2f4bf379e1ee6f4eb4a4fb597d37f932','building_candidates':sum(counts.values()),'occupied_cells':len(counts),'fictional_tiv_eur':sum(values.values()),'actual_site_gusts_loaded':False,'wind_operator':'Ciara 96-hour maxima of ARCO ERA5 10fg','source_aggregate_min_mps':str(LO),'source_aggregate_max_mps':str(HI),'source_tiv_weighted_mean_mps':str(MEAN),'source_mean_support_margin_mps':str(EPS),'vulnerability':'uncalibrated Schwierz PAA times MDD; 30-35 m/s linear knots','conditional_expected_physical_loss_bounds_eur':{str(k):{'lower':money(lo*k,ROUND_FLOOR),'upper':money(hi*k,ROUND_CEILING),'rounding_margin_if_per_site_eur':'50.00'} for k in (D('.5'),D(1),D(2))},'annual_EP':None,'insured_loss':None,'historical_claims':False}
    write_result(a.output,result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
