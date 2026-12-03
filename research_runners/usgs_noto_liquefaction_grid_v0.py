# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the USGS Noto Zhu (2017) model raster and HDF companion offline."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

ROOT = "https://earthquake.usgs.gov/product/ground-failure/6000m0xl_cloud/us/1710009621480/"
TIF = "zhu_2017_general_model.tif"
HDF = "zhu_2017_general.hdf5"
IDENTITIES = {
    TIF: (179229, "0da2a92b36c209a1225c7f0ef815a24ffecfc3f6dc78bd4bb8646082335c1f4d"),
    HDF: (640891, "777b2f9e33eaf4a1060152cf26c4261306158fa7a045125e79766c7090cd4068"),
}
SHAPE = (1293, 1662)


def bind_array_evidence(model, companion, sigma, x, y, affine):
    """Use TIFF georeferencing; never assign HDF y labels directly to its rows."""
    import numpy as np

    if model.ndim != 2 or model.shape != companion.shape or model.shape != sigma.shape:
        raise ValueError("unmatched raster dimensions")
    if np.isinf(model).any() or np.isinf(companion).any() or np.isinf(sigma).any():
        raise ValueError("nonfinite values other than documented NaN")
    if not np.array_equal(model, companion, equal_nan=True):
        raise ValueError("HDF model values disagree with GeoTIFF in native row order")
    mask = np.isfinite(model)
    if not np.array_equal(mask, np.isfinite(sigma)) or not mask.any():
        raise ValueError("HDF standard-deviation coverage disagrees")
    valid, uncertainty = model[mask], sigma[mask]
    if np.any((valid < 0) | (valid > 1)) or np.any((uncertainty < 0) | (uncertainty > 1)):
        raise ValueError("model fraction or standard deviation outside unit bounds")
    west, dx, sx, north, sy, dy = affine
    if sx or sy or dx <= 0 or dy >= 0:
        raise ValueError("GeoTIFF is not a north-up grid")
    rows, cols = model.shape
    if x.shape != (cols,) or y.shape != (rows,):
        raise ValueError("unmatched HDF coordinate dimensions")
    centers_x = west + (np.arange(cols) + .5) * dx
    centers_y = north + (np.arange(rows) + .5) * dy
    def same(a, b):
        return np.allclose(a, b, atol=1e-10, rtol=0)

    if not same(centers_x, x) or not same(centers_y, y[::-1]) or same(centers_y, y):
        raise ValueError("HDF axes differ from the pinned TIFF/north-up relationship")
    r, c = np.unravel_index(np.nanargmax(model), model.shape)
    return {
        "finite_cells": int(mask.sum()),
        "nan_nodata_cells": int(mask.size - mask.sum()),
        "zero_model_cells": int((valid == 0).sum()),
        "positive_model_cells": int((valid > 0).sum()),
        "max_proportion_affected": float(model[r, c]),
        "max_cell_center_4326": [float(centers_x[c]), float(centers_y[r])],
        "max_standard_deviation_fraction": float(uncertainty.max()),
        "hdf_y_labels_are_reverse_of_tiff_rows": True,
        "position_authority": "GeoTIFF",
        "model_input_approved": False,
    }


def replay(directory):
    for name, (size, digest) in IDENTITIES.items():
        p = directory / name
        with p.open("rb") as f:
            raw = f.read(size + 1)
        if len(raw) != size or sha256(raw).hexdigest() != digest:
            raise ValueError(f"{name}: original identity changed")
    from osgeo import gdal

    gdal.UseExceptions()
    tiff = gdal.Open(str(directory / TIF))
    srs = tiff.GetSpatialRef()
    band = tiff.GetRasterBand(1)
    if ((tiff.RasterYSize, tiff.RasterXSize) != SHAPE or tiff.RasterCount != 1
            or srs is None or srs.GetAuthorityCode(None) != "4326"
            or band.DataType != gdal.GDT_Float64
            or tiff.GetMetadataItem("AREA_OR_POINT") != "Area"
            or str(band.GetNoDataValue()) != "nan"):
        raise ValueError("unexpected GeoTIFF schema")
    hdf_file = str(directory / HDF)
    if '"' in hdf_file:
        raise ValueError("unsupported path")
    metadata = gdal.Open(hdf_file).GetMetadata()
    for key, expected in {
        "metadata_model_description_event_id": "us6000m0xl",
        "metadata_model_description_shakemap": "us6000m0xl_ver10",
        "metadata_model_label": "Liquefaction estimate - Proportion Of Area Affected",
        "metadata_std_label": "Liquefaction estimate - Proportion Of Area Affected (std)",
    }.items():
        if metadata.get(key) != expected:
            raise ValueError("source lineage or quantity changed: " + key)

    def array(name):
        return gdal.Open(f'HDF5:"{hdf_file}"://{name}').ReadAsArray()

    return bind_array_evidence(tiff.ReadAsArray(), array("model"), array("std"),
                               array("x").ravel(), array("y").ravel(),
                               tiff.GetGeoTransform())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.original_dir), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
