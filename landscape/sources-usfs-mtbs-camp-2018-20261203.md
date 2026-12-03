<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usfs-mtbs-camp-2018-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usfs-mtbs-camp-2018-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission: one original MTBS mapped wildfire boundary and comparison of distinct acreage definitions.

**Entries:** 1

## USGS/USFS MTBS Camp Fire 2018 extended mapped boundary

**Candidate ID:** `us.usfs.mtbs.camp-wildfire.2018.extended.boundary`  
**Provider:** USGS and USDA Forest Service Monitoring Trends in Burn Severity  
**Categories:** `wildfire`, `observed_footprint`  
**Spatial scope:** 2018 Camp Fire, Butte County, California; one mapped event feature  
**Temporal scope:** Ignition date 2018-11-08, Extended assessment, event subset of mutable EDW 2018 layer 71  
**Resolution / granularity:** MultiPolygon of four components, returned as WGS84 GeoJSON; acreage attributes are separate measurements  
**Potential roles:** `wildfire_perimeter_reference`, `acreage_definition_diagnostic`  
**Access hint:** `public_federal_exact_event_query_original_pinned`  
**Authoritative source:** <https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MTBS_01/MapServer/71>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Extended assessment polygon validated. Two geometry-area methods give about 153686.37 acres, distinct from 153619 MTBS attribute acres and 153336 CAL FIRE incident acres. No exposure or burn severity, no frequency inference. See docs/research/usfs-mtbs-camp-2018-boundary-v0.md.
