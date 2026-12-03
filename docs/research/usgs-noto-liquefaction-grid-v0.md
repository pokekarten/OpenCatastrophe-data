<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Noto liquefaction: use the GeoTIFF to place model values

This is a fixed reference for checking **model-output georeferencing and
liquefaction units**, not an observed ground-failure inventory. The USGS
2024-01-01 Noto event `us6000m0xl` Ground Failure v10 product
`1710009621480` is driven by the event's ShakeMap v10. This dependency
also means these grids cannot independently validate that ShakeMap.

- [2024 Noto event-product metadata](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us6000m0xl)
- [Pinned GeoTIFF, 179229 bytes](https://earthquake.usgs.gov/product/ground-failure/6000m0xl_cloud/us/1710009621480/zhu_2017_general_model.tif)
- [Pinned HDF5, 640891 bytes](https://earthquake.usgs.gov/product/ground-failure/6000m0xl_cloud/us/1710009621480/zhu_2017_general.hdf5)
- [USGS method and models](https://earthquake.usgs.gov/data/ground-failure/background.php).
  The public-domain [USGS data policy](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted)
  covers USGS-produced data, with a separate caveat for third-party materials.
  Credit USGS and the Zhu et al. (2017) model; do not infer rights for its
  model inputs. No original bytes are committed or redistributable here.

The originals were acquired anonymously on 2026-12-03. Both SHA-256 values
and expected lengths are bound in the offline replay. Run with GDAL Python
bindings and NumPy (including the GDAL HDF5 driver):

```sh
/usr/bin/python3 -m research_runners.usgs_noto_liquefaction_grid_v0 /path/to/originals
/usr/bin/python3 -m unittest discover -s tests -p test_usgs_noto_liquefaction_grid_v0.py
```

The 1662 × 1293 GeoTIFF is EPSG:4326, area pixels, 15 arcseconds on both
axes, Float64. Its HDF5 `model` counterpart is array-equal without a row
flip, including the 2,097,334 NaN cells. Of 51,632 finite cells, 18,138 are
model zeros and 33,494 positive. Neither class is an observed absence or
presence. The companion `std` grid shares the finite mask and has a
maximum standard deviation of 0.064169 as a fraction.

The HDF metadata explicitly labels the model **proportion of area affected**.
Its maximum is 0.4681 (46.81% modelled, not a 46.81% chance of occurrence
for an individual site). The GeoTIFF places that cell at 136.93125° E,
37.2020833333° N. HDF `x` matches the TIFF's cell centres, but the
HDF `y` is ascending while the grid value rows are stored north-first.
Reading raw HDF with h5py independently confirmed that assigning
`y[703]` to the maximum at array row 703 puts it at 37.6770833333° N,
0.475° too far north. Raw HDF `model` dimensions have no attached dimension
scale. The replay deliberately takes positions only from the GeoTIFF;
it does not repair or rewrite provider data.

The next independent science check needs a licensed, versioned **observed**
Noto liquefaction inventory with a mapped support area and positive labels,
and justified handling of unmapped/uncertain negatives. No local building
damage, insured loss, annual occurrence probability or model approval
follows from this raster.

## Separately observed positive lines: GSI Noto v1.0

The [GSI first-party product](https://gisstar.gsi.go.jp/2024notolandslide/),
Yoshida (2025), DOI 10.57499/RESEARCH_2025_082, supplies a separate
[872448-byte scarp GeoPackage](https://gisstar.gsi.go.jp/2024notolandslide/20240101noto_scarpline.gpkg)
from post-event airborne DEM interpretation. Attribute GSI/Yoshida, and see
[GSI product terms](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html);
no redistribution, underlying survey data or operational rights are assumed.

```sh
/usr/bin/python3 -m research_runners.gsi_noto_scarp_overlay_v0 <scarpline.gpkg> <USGS.tif>
```

Only code 3 (mapped lowland liquefaction scarps) is a positive label in this
comparison. Of 1,651 valid features, 1,101 have code 3. Their projected,
undissolved lengths sum to 55,440.773 m. Take one midpoint per feature, on its
longest component; transform EPSG:6675 to EPSG:4326 before indexing the pinned
GeoTIFF. Of these representatives, 821 hit positive model fractions, 273 model
zeros, and 7 NoData. In total they touch 224 distinct cells, of which 220 are
finite. Features are not independent samples. Lines are not area fractions,
model zeros are not observed negatives and NoData is not zero. Without an
observation support mask and compatible observations, these are placement
counts, not recall, a miss rate, certification or model admission.
