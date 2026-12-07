# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay pinned public GLO-30 tile and decode actual raster; aggregate receipt only."""
import json
import math
import tempfile
from pathlib import Path
import numpy as np
import rasterio
from rasterio.crs import CRS
from glo30_probe import acquire, BASE, TILE, LIMIT

EXPECTED = "f451e63254b9315e28073f3d62a3f799b0c1d2adad78500e421b41b960b2d80e"
URL = BASE+TILE+"/"+TILE+".tif"

def qc(path):
    with rasterio.open(path) as ds:
        if (ds.width, ds.height, ds.count) != (3600,3600,1):
            raise ValueError("Unexpected raster shape")
        if ds.dtypes != ("float32",):
            raise ValueError("Unexpected raster dtype (requires Float32)")
        if ds.crs is None or ds.crs != CRS.from_epsg(4326):
            raise ValueError("Unexpected CRS (requires EPSG:4326)")
        if ds.transform.b != 0 or ds.transform.d != 0:
            raise ValueError("Rotated raster")
        if ds.transform.a <= 0 or ds.transform.e >= 0:
            raise ValueError("Unexpected raster orientation (requires east-right, north-up)")
        if not (math.isclose(ds.res[0],1/3600,rel_tol=1e-6) and math.isclose(ds.res[1],1/3600,rel_tol=1e-6)):
            raise ValueError("Unexpected native resolution")
        bounds = list(ds.bounds)
        if any(abs(a-b)>1/3600 for a,b in zip(bounds,[11,48,12,49])):
            raise ValueError("Unexpected tile bounds")
        a=ds.read(1,masked=True)
        v=a.compressed()
        if not len(v) or not np.isfinite(v).all():
            raise ValueError("Empty or nonfinite valid pixel data")
        if v.min() < -500 or v.max() > 9000:
            raise ValueError("Implausible DSM height range")
        return {"shape":list(a.shape),"dtype":str(a.dtype),"crs":str(ds.crs),
                "crs_wkt":ds.crs.to_wkt(),"bounds":bounds,"resolution_deg":list(ds.res),
                "nodata":ds.nodata,"valid_count":int(v.size),"masked_count":int(a.size-v.size),
                "minimum":float(v.min()),"maximum":float(v.max()),"mean":float(v.mean(dtype=np.float64)),
                "units_metadata":list(ds.units),"area_or_point":ds.tags().get("AREA_OR_POINT"),
                "vertical_datum":"NOT_INDEPENDENTLY_VERIFIED",
                "rasterio":rasterio.__version__,"gdal":rasterio.__gdal_version__,"numpy":np.__version__}

def main():
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/"original.tif"
        receipt=acquire(URL,path,LIMIT)
        if receipt["sha256"] != EXPECTED:
            raise ValueError("Original source hash changed")
        print(json.dumps({"source_id":"copernicus.dem.glo-30","url":URL,
          "original":receipt,"raster_qc":qc(path),"admission":"NOT_ADMITTED",
          "neon":"NOT_ATTEMPTED"},sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
