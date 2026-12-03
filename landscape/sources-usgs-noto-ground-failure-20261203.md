<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usgs-noto-ground-failure-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usgs-noto-ground-failure-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission: exact USGS Noto liquefaction model-output benchmark; not an observation or admission.

**Entries:** 1

## USGS Noto ground failure v10: Zhu et al. (2017) liquefaction

**Candidate ID:** `usgs.ground-failure.noto.zhu2017.v10`  
**Provider:** U.S. Geological Survey Earthquake Hazards Program  
**Categories:** `earthquake`, `liquefaction`, `secondary_peril`  
**Spatial scope:** Event grid around the Noto Peninsula, Japan; valid cells are sparse within its rectangle  
**Temporal scope:** January 1, 2024 Noto event; ground-failure product 1710009621480 linked to ShakeMap v10  
**Resolution / granularity:** 1662 by 1293 EPSG:4326 cells, 15 arcseconds on both axes  
**Potential roles:** `secondary_peril_model_benchmark`, `derived_liquefaction_context`  
**Access hint:** `public_usgs_comcat_pinned_geotiff_and_hdf5`  
**Authoritative source:** <https://earthquake.usgs.gov/data/ground-failure/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The original GeoTIFF and HDF5 model values agree in native array order, but the HDF y coordinate vector ascends while GeoTIFF rows move south. Use GeoTIFF centers and the proven array binding; never treat NaN cells as dry or the model fraction as observed occurrence. See docs/research/usgs-noto-liquefaction-grid-v0.md.
