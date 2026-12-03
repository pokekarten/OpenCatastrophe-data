<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usgs-noto-rupture-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usgs-noto-rupture-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence for two explicitly versioned USGS Noto modeled rupture representations; not observed rupture truth or a ground-motion acceptance receipt.

**Entries:** 1

## USGS Noto 2024 modeled rupture representation pair (finite-fault v2, ShakeMap v10)

**Candidate ID:** `jp.usgs.noto.2024.rupture-representations.us6000m0xl`  
**Provider:** U.S. Geological Survey National Earthquake Information Center  
**Categories:** `japan`, `earthquake`, `finite_rupture`, `hazard`, `event_validation`  
**Spatial scope:** Shallow M7.5 earthquake near the Noto Peninsula; finite-fault centres and a separate ShakeMap rupture outline, not observed surface rupture.  
**Temporal scope:** 2024-01-01T07:10:09Z event. ComCat lists reviewed finite-fault v2 product timestamp 1704922177476 and automatic ShakeMap v10 timestamp 1710009202676. The ShakeMap geometry itself references an earlier rapid finite-fault representation.  
**Resolution / granularity:** FSP ASCII ten-value rows, 35 by 9 subfault centres on one model segment; ShakeMap GeoJSON one XYZ quadrilateral ring, longitude/latitude and depth in km.  
**Potential roles:** `earthquake_rupture_encoding_and_source_pinning_benchmark`, `future_event_specific_rupture_distance_benchmark_input_candidate`  
**Access hint:** `official_usgs_pinned_comcat_product_pair_original_bytes_replayed_no_admission`  
**Authoritative source:** <https://earthquake.usgs.gov/earthquakes/feed/v1.0/detail/us6000m0xl.geojson>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** USGS finite fault documentation https://earthquake.usgs.gov/data/finitefault/ and data credit/third-party carveout https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits apply; the compared model files are NEIC outputs, not the underlying observations or imagery. Exact original FSP 32984 B, SHA-256 ec42d6941c8c134b9f1db8171dfc85dd04c835bf0986a0275c27fc33b7ff553d; exact ShakeMap rupture JSON 759 B, SHA-256 ae6b67d5e758bfd9fab0642b723949a07e3a0a126429f67744a375d824ee2ebb. Replayed 315 unique finite-fault centre rows, nine depths (1.3964–24.3394 km), max modeled slip 6.0299 m. The ShakeMap outline vertices report 0.1 and 17.7 km. In a deliberately horizontal lon/lat comparison, 134 centres lie inside/on the outline and 181 outside, and assigning each subfault moment to its centre places 66.7952% of decoded moment inside. This is not a shared plane, overlap of 3D surfaces, independently observed coverage, or an accuracy metric. Do not mix the products as one geometry or insert one into the other's ground-motion settings. Use research_runners/usgs_noto_rupture_representation_v0.py for exact replay of two local originals. No assets, ground motions, source raw bytes or coordinates copied into the registry; no Rrup/Rjb, calibration, admission, or blind model validation established. Separate outline-distance diagnostic: the finite-fault v2 product's own shakemap_polygon.txt (187 B SHA-256 e67e5d25fa5319e7b95a4362f75ebb95c6aa291705fd715884570c3c4e930299) was compared with the same pinned published ShakeMap v10 rupture JSON. Straight edges in an event-centred WGS84 azimuthal equidistant projection: polygon intersection/union 0.45521172; an eastern synthetic test location is 38.8350 km from the finite-fault v2 outline and inside the published ShakeMap outline (zero projected distance); at a western diagnostic location the corresponding distances are 4.1889 and 10.0184 km. Both cover the projected ComCat epicentre. Test locations are deliberately illustrative, not exposed assets or stations, and are not estimates of maximum discrepancy. The CLI --distance mode requires pyproj and Shapely and measures only distance to horizontally projected outlines, not 3D rupture metrics, ground motion or scientific validation.
