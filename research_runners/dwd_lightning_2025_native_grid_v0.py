# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""DWD LIclim 2025 monthly grid source replay; not event frequencies or model admission.
Source: DWD CDC / LINET, LIclim-Linet-v1, CC BY 4.0 (edited aggregates).
https://opendata.dwd.de/climate_environment/CDC/grids_europe/monthly/lightning/
"""
from __future__ import annotations
import argparse,gzip,hashlib,io,json,subprocess,tempfile,sys
from pathlib import Path
import numpy as np

def need(ok,msg):
    if not ok:raise ValueError(msg)

def annual_sum(counts,valid):
    """Sum source LInum field only for cells valid in every month; no zero fill."""
    a=np.asarray(counts);v=np.asarray(valid,dtype=bool)
    need(a.shape==v.shape and a.ndim>=2 and a.shape[0]==12,"expected 12 matching month arrays")
    complete=np.all(v,axis=0)
    return np.where(complete,np.where(v,a,0).sum(axis=0),np.nan),complete

def attrs_text(x):
    return x.decode() if isinstance(x,bytes) else str(x)

def reader(path,pin,var,month):
    import h5py
    raw=Path(path).read_bytes();need(hashlib.sha256(raw).hexdigest()==pin["sha256"] and len(raw)==pin["size"],"wrong original source")
    buf=gzip.decompress(raw)
    with h5py.File(io.BytesIO(buf)) as f:
        a=f[var][0];lat=f["lat"][:];lon=f["lon"][:]
        need(a.shape==(201,221) and f[var].shape==(1,201,221),"native grid dimensions")
        need(attrs_text(f.attrs["unique_dataset_id"])=="LIclim-Linet-v1" and "CC BY 4.0" in attrs_text(f.attrs["license"]),"source identity/rights")
        need(attrs_text(f["crs"].attrs["epsg_code"])=="EPSG:4326","source grid CRS")
        need(attrs_text(f["time"].attrs["units"])==f"hours since {str(month)[:4]}-{str(month)[4:]}-01 00:00:00" and f["time"][:].tolist()==[0],"native month")
        need(attrs_text(f[var].attrs["units"])==("1" if var=="LInum" else "kA"),"unit drift")
        fill=float(f[var].attrs["_FillValue"][0]);need(fill==float(f[var].attrs["missing_value"][0]),"fill conflict")
        valid=np.isfinite(a)&(a!=fill)
        need(np.all(a[valid]>=0),"negative valid values")
        creation=attrs_text(f.attrs["creation_date"])
        return a,valid,lat,lon,creation,buf

def verify_gdal(buf,arr,var,gdal_python):
    # Separate installed NetCDF GDAL decoder, north-up vs native south-to-north arrays.
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"src.nc";p.write_bytes(buf);dest=Path(tmp)/"out.npy"
        script="import sys,numpy as n; from osgeo import gdal; d=gdal.Open('NETCDF:'+chr(34)+sys.argv[1]+chr(34)+':'+sys.argv[2]); n.save(sys.argv[3],d.ReadAsArray())"
        subprocess.run([gdal_python,"-c",script,str(p),var,str(dest)],check=True,capture_output=True)
        ar=np.load(dest);need(np.array_equal(ar[::-1],arr),"GDAL independent raw value mismatch")
        return int(arr.size)
def analyze(root,pins,output,gdal_python=sys.executable):
    root=Path(root);output=Path(output);output.mkdir(parents=True,exist_ok=True)
    lookup={(int(p["month"]),p["metric"]):p for p in pins};need(len(lookup)==24,"24 explicit pinned files")
    data=[];mask=[];monthly=[];arrs=[];amps=[];checks=0;lat0=None
    for month in range(202501,202513):
        pp=[lookup[(month,k)] for k in ("density","mean_amperage")]
        x,xv,lat,lon,ct,xb=reader(root/pp[0]["filename"],pp[0],"LInum",month)
        y,yv,lat2,lon2,cy,yb=reader(root/pp[1]["filename"],pp[1],"LIkA",month)
        need(np.array_equal(lat,lat2) and np.array_equal(lon,lon2),"paired coordinates")
        if lat0 is None:lat0=lat;lon0=lon
        need(np.array_equal(lat0,lat) and np.array_equal(lon0,lon),"cross-month grid coordinates")
        need(np.all(x[xv]==np.floor(x[xv])),"integer-valued count field")
        checks+=verify_gdal(xb,x,"LInum",gdal_python)+verify_gdal(yb,y,"LIkA",gdal_python)
        both=xv&yv
        mx=(x==0)&xv;my=(y==0)&yv
        data.append(x);mask.append(xv);arrs.append(np.where(xv,x,np.nan));amps.append(np.where(yv,y,np.nan))
        monthly.append({"month":month,"count_hash":pp[0]["sha256"],"amperage_hash":pp[1]["sha256"],"count_creation":ct,"amperage_creation":cy,"cells":int(x.size),"count_valid":int(xv.sum()),"amperage_valid":int(yv.sum()),"count_zero":int(mx.sum()),"amperage_zero":int(my.sum()),"zero_mask_mismatch":int(np.count_nonzero(mx!=my)),"count_field_sum":int(x[xv].sum()),"count_field_max":int(x[xv].max()) if xv.any() else None,"amperage_max_kA":float(y[yv].max()) if yv.any() else None,"positive_both_cells":int(np.count_nonzero(both&(x>0)&(y>0)))})
    total,complete=annual_sum(data,mask)
    need(float(total[complete].sum())==float(sum(m["count_field_sum"] for m in monthly)) if complete.all() else True,"source field annual closure")
    import pyarrow as pa,pyarrow.parquet as pq
    ygrid,xgrid=np.meshgrid(lat0,lon0,indexing="ij");n=ygrid.size
    monthly_table=pa.table({"month":np.repeat(np.arange(202501,202513,dtype=np.int32),n),"grid_row":np.tile(np.repeat(np.arange(201,dtype=np.int32),221),12),"grid_col":np.tile(np.tile(np.arange(221,dtype=np.int32),201),12),"latitude":np.tile(ygrid.reshape(-1),12),"longitude":np.tile(xgrid.reshape(-1),12),"linum":pa.array(np.asarray(arrs).reshape(-1),from_pandas=True),"lika_kA":pa.array(np.asarray(amps).reshape(-1),from_pandas=True)})
    annual_table=pa.table({"grid_row":np.repeat(np.arange(201,dtype=np.int32),221),"grid_col":np.tile(np.arange(221,dtype=np.int32),201),"latitude":ygrid.reshape(-1),"longitude":xgrid.reshape(-1),"complete_12_months":complete.reshape(-1),"linum_source_field_sum":pa.array(total.reshape(-1),from_pandas=True)})
    for fn,t in [("monthly.parquet",monthly_table),("annual.parquet",annual_table)]:
        pq.write_table(t,output/fn,compression="zstd");need(t.equals(pq.read_table(output/fn)),"Parquet roundtrip")
    receipt={"schema":"oc_dwd_lightning_2025_native_grid_v0","source_credit":"DWD CDC / LINET LIclim-Linet-v1, CC BY 4.0; changed source-field aggregation","monthly":monthly,"monthly_cell_roles":int(n*12),"annual_cell_roles":int(n),"complete_annual_cells":int(complete.sum()),"annual_source_field_sum":int(total[complete].sum()),"gdal_independent_exact_cells":checks,"crs":"EPSG:4326","latitude_range":[float(lat0.min()),float(lat0.max())],"longitude_range":[float(lon0.min()),float(lon0.max())],"scope":"Monthly gridded LInum and LIkA, source-cell values, not strike-event counts or hail frequency. No annual amperage mean derived from monthly means; unknown fill stays null; no claim of detection coverage or model admission."}
    (output/"receipt.json").write_text(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n")
    return receipt
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source_root");p.add_argument("pins");p.add_argument("out");p.add_argument("--gdal-python",default=sys.executable,help="Python interpreter with GDAL bindings for independent decoder");a=p.parse_args();analyze(a.source_root,json.loads(Path(a.pins).read_text()),a.out,a.gdal_python)
