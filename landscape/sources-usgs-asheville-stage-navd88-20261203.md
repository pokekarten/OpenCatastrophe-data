<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usgs-asheville-stage-navd88-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usgs-asheville-stage-navd88-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission original-evidence qualification of an approved point water-surface reference.

**Entries:** 1

## USGS French Broad at Asheville: Helene gauge stage and NAVD88 water-surface elevation

**Candidate ID:** `usgs.water-data.asheville-helene-stage-navd88.2024`  
**Provider:** U.S. Geological Survey Water Data APIs  
**Categories:** `flood`, `water_surface_elevation`, `gauge_stage`, `validation`  
**Spatial scope:** French Broad at Asheville gauge USGS-03451500 in Buncombe County, NC; no areal coverage  
**Temporal scope:** Helene window 2024-09-27 18:00 UTC through 2024-09-28 02:00 UTC, inclusive  
**Resolution / granularity:** Exact UTC reports, 33 regular 15-minute timestamps and one off-grid report; feet  
**Potential roles:** `matched_site_water_surface_elevation_benchmark`, `gauge_stage_vertical_datum_regression`, `off_grid_peak_consistency`  
**Access hint:** `public_approved_continuous_stage_and_elevation_originals_replayed`  
**Authoritative source:** <https://waterdata.usgs.gov/monitoring-location/USGS-03451500/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Three USGS originals replayed: 34 Approved paired stage and NAVD88 values, with constant 1949.93 ft offset confirmed by monitoring metadata. Biggest value in window is 24.82 ft stage at 21:38 UTC (1974.75 ft NAVD88) off the 15-minute grid. Gauge reference only, distinct from discharge 00060, no flood depth or operational admission. See docs/research/usgs-asheville-helene-stage-navd88-v0.md.
