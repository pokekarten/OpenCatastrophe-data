<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Lower Vipava observed inundation: pinned original extent audit

The [versioned Zenodo record 22275184](https://zenodo.org/records/22275184) publishes two separate ZIPs under a record-level CC BY 4.0 label. This check is for `Inundation_extent_observed.zip` only. Attribute Rusjan and Donevska and the DOI in downstream work; the underlying observation rights and redistribution scope have not been independently cleared here. The separately published hydrodynamic simulations were not downloaded.

A bounded anonymous read of the official Zenodo file yielded 29,547 original bytes. Publisher MD5 `30747dc256a2395f7a46759ed1b2c6b7` matched, and observed SHA-256 `0412bc030599049ffe4a04fdb0c2dd959633ebc2ca73da3b67bf206b5ca3e990` matched independent replays. All five ZIP members passed CRC (CPG, DBF, PRJ, SHP, SHX). GDAL 3.10.3 read two nonempty, GEOS-valid Polygon features and 18 string fields. Their union is 6,166,115.53 m² in the native projected metre grid, with 0.00 m² positive overlap to two decimals. The PRJ has no declared authority and GDAL IsSame did not establish equivalence to EPSG:3794. Do not assign this EPSG code or overlay with other data based solely on similar projection parameters.

Reproduce with GDAL Python bindings installed and a separately saved, original ZIP (outside Git):

```bash
python -m research_runners.vipava_observed_extent_v0 /private/Inundation_extent_observed.zip
python -m unittest tests.test_vipava_observed_extent_v0
```

The runner limits bytes, verifies full archive identity and CRCs, opens only the pinned shapefile in memory, and outputs no coordinates, feature IDs, or attribute values. No source bytes are committed.

Use this as a reproducible **observed extent geometry baseline**, not a severity/depth raster, flood probability, monetary losses, or a portfolio model input. The [publisher methods §2](https://nhess.copernicus.org/articles/26/5647/2026/#section2) state that the 2010 flood observation was used in calibrating the hydrodynamic model; this footprint is not an independent holdout of that model. An independently documented CRS/crosswalk, source-specific underlying rights, and an independent flood event are separate gates before spatial overlays or validation claims.
