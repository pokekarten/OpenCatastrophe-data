<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-noaa-atlas14-pfds-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-noaa-atlas14-pfds-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission original-evidence qualification of one NOAA point rainfall-frequency product.

**Entries:** 1

## NOAA Atlas 14 point precipitation frequency estimates (PFDS)

**Candidate ID:** `noaa.nws.atlas14.pfds`  
**Provider:** NOAA/NWS Hydrometeorological Design Studies Center  
**Categories:** `precipitation`, `rainfall_frequency`, `flood_hazard_drivers`, `validation`  
**Spatial scope:** United States and territories by volume; this receipt is limited to one point near Asheville Regional Airport, North Carolina  
**Temporal scope:** Historical-fit stationary frequency estimates; not a time series or future projection  
**Resolution / granularity:** Exact point coordinate, one named volume/release and AMS; 19 durations from 5 minutes to 60 days and nine annual exceedance probabilities  
**Potential roles:** `stationary_point_precipitation_depth_benchmark`, `matched_duration_aep_rainfall_comparison`  
**Access hint:** `public_ams_metric_csv_and_literal_table_original_replayed`  
**Authoritative source:** <https://hdsc.nws.noaa.gov/pfds/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** NOAA HDSC permits reuse with appropriate reference. For 35.4317 N, 82.5378 W, NOAA Atlas 14 Volume 2 Version 3 metric AMS point-depth central values agree across two provider delivery formats for all 171 nodes. 24-hour depth at 1/100 AEP: 184 mm, 90% confidence bounds 168 to 199 mm. Scoped benchmark without operational admission, see docs/research/noaa-atlas14-asheville-point-ams-v0.md.
