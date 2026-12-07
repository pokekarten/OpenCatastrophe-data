<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usgs-asheville-discharge-20261202.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usgs-asheville-discharge-20261202.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-02`  
**Purpose:** Non-admission: bounded original hydrological observation for research model challenge, not a model admission.

**Entries:** 1

## USGS French Broad at Asheville: Helene continuous and water-year peak discharge

**Candidate ID:** `usgs.water-data.asheville-helene-discharge.2024`  
**Provider:** U.S. Geological Survey  
**Categories:** `flood`, `river_discharge`, `hydrology`, `flood_model_validation`  
**Spatial scope:** One USGS monitoring station 03451500 at Asheville, NC, not reach- or basin-wide discharge  
**Temporal scope:** 2024-09-27 18:00 UTC through 2024-09-28 02:00 UTC inclusive; separate 2024 water-year peak  
**Resolution / granularity:** 33 exact quarter-hour Approved instantaneous discharge records plus one off-grid annual peak; source ft³/s, offline export m³/s  
**Potential roles:** `event_discharge_timing_and_magnitude_benchmark`  
**Access hint:** `two_exact_anonymous_original_usgs_ogc_geojson_responses_with_offline_identity_and_cadence_checks`  
**Authoritative source:** <https://waterdata.usgs.gov/monitoring-location/USGS-03451500/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The original continuous and peaks responses match at the annual peak, 113000 ft³/s at 21:38 UTC, distinct from the 33 complete regular 15-minute observations in the fixed event window. Canonical UTC time and raw integer ft³/s pairs SHA-256 454a0ce97c6aaefee604d1a910d7f5862f3abfcf01bcd4612024c8859dad2889. USGS-produced data policy is U.S. public domain with credit requested; no automated capture or raw publication is activated by this candidate. See docs/research/usgs-asheville-helene-discharge-20261202.md. Not an inundation depth dataset, direct discharge measurement claim, independent calibrated-model validation or insurance loss. Two scope-matched original NOAA NWM v3.0 open-loop objects were replayed at COMID 22162094 with CF/UTC checks and local zero nudge: model discharge is 59.19% and 71.74% above the Approved same-hour gauge values at 21:00 and 22:00 UTC. These are only two hours at one gauge, not a match to the off-grid peak, a general skill result, independent calibration evidence or model admission.
