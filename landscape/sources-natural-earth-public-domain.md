<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-natural-earth-public-domain.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-natural-earth-public-domain.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-11-01`  
**Purpose:** Non-admission discovery: research permissive global geographic basemap alternative; not geodata admission

**Entries:** 1

## Natural Earth global administrative geography, public-domain vector datasets

**Candidate ID:** `naturalearth.public-domain.admin-geography`  
**Provider:** Natural Earth / NACIS contributors  
**Categories:** `administrative_boundaries`, `global_geography`, `research_baseline`, `country_reporting`  
**Spatial scope:** Global countries, borderlines and major administrative units in generalized map geometries  
**Temporal scope:** Publisher-maintained current datasets; reproducibility requires exact selected release/file and coordinate vintage  
**Resolution / granularity:** 1:10m, 1:50m and 1:110m generalized vector data, not cadastral addresses or event footprints  
**Potential roles:** `country_regional_aggregation`, `global_map_baseline`, `noncommercial_gisco_alternative_research`, `synthetic_portfolio_reporting`  
**Access hint:** `Publisher states public-domain, including commercial use; verify selected exact release and file`  
**Authoritative source:** <https://www.naturalearthdata.com/downloads/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publisher terms https://www.naturalearthdata.com/about/terms-of-use/ say public domain. The geometry is cartographically generalized, not the Eurostat 2024 NUTS code system, an exact historical municipal boundary, a building footprint, flood polygon, insured sum or geocoded claim. Use versioned files and explicit country/disputed-border policies; do not mis-join HANZE NUTS-like codes to Natural Earth administrative names by text alone. Exact public Git source https://github.com/nvkelso/natural-earth-vector/blob/ca96624a56bd078437bca8184e78163e5039ad19/geojson/ne_110m_admin_0_countries.geojson ; 838,726 bytes SHA-256 6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f, 177 source features. Coarse present cartographic context only; USA MultiPolygon component 9 has an invalid self-intersection. Hold any source point in invalid component bounding box rather than silently repair or infer historical legal territory.
