<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-kit-ahr-extent-20261202.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-kit-ahr-extent-20261202.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-02`  
**Purpose:** Non-admission evidence for a coverage-limited 2021 Ahr inundation reconstruction and a separate simulated maximum-depth counterpart.

**Entries:** 2

## KIT Ahr July 2021 reconstructed inundation (Zenodo v1)

**Candidate ID:** `de.kit.ahr.july2021.composite-inundation.v1`  
**Provider:** Susanna Mohr, Andreas M. Schäfer and Julian F. D. Quinting / Karlsruhe Institute of Technology  
**Categories:** `germany`, `ahr`, `river_flood`, `observed_extent`, `remote_sensing`, `gis`  
**Spatial scope:** Whole ZIP layer exceeds the published Ahr reach. The study describes Antweiler to Sinzig excluding places without imagery. No exact coverage mask verified.  
**Temporal scope:** July 2021 flood based on Mohr et al. (2023), not 2022 despite literal archive name; mosaic of multiple sources/dates, no feature observation time field.  
**Resolution / granularity:** One WGS84 EPSG:4326 Polygon layer with 132 features; source and area attributes only. A source coverage mask and observation-time flags are not included in the audited shapefile.  
**Potential roles:** `positive_inundation_extent_reference`, `coverage_qualified_hazard_model_footprint_validation_candidate`  
**Access hint:** `official_author_deposit_public_cc_by_4_0_exact_zip_original_decoded_no_model_admission`  
**Authoritative source:** <https://zenodo.org/records/7357466>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Exact Zenodo author release Inundation_Area_July2022_RiverAhr.zip 43721 bytes, original publisher MD5 d503af50a78c4767661df366c930f6dc and checked SHA-256 e485529ab13de82071a987949cbb7dbceefb681e9bdf958601da2f1d7089c659. The separate RADAR4KIT bag DOI 10.35097/1406 advertises CC BY-SA 4.0; this is the independently linked Zenodo v1 CC BY 4.0 distribution (DOI 10.5445/IR/1000152962), not that bag or evidence that their bytes match. Mohr et al. https://doi.org/10.5194/nhess-23-525-2023 Sect. 4.1 and Fig. 10 report about 17 square km for the Ahr reach outside imagery gaps. GDAL 3.10.3 checked original schema/CRS and 132/132 geometries valid and binary distinct. Union area (EPSG:3035) of the entire layer is 49.30668 square km. An explicitly diagnostic longitude/latitude rectangle 6.7,50.35,7.4,50.60 intersects 74 features and has 17.85871 square km union; similarity to the paper amount cannot certify the exact reach, extent or observed coverage. No dry truth outside mapped polygons, common-time peak, depth, discharge, insurance loss, or independent holdout proven. Before model scoring obtain a defined observed-support mask and matching model footprint for the same event/reach; account for shared imagery. Reproduce using research_runners/kit_ahr_2021_extent_scope_v0.py; no original data or source attributes published here.

## GFZ Ahr July 2021 RIM2D forecast and event-informed maximum-depth rasters (v1)

**Candidate ID:** `de.gfz.ahr.rim2d.july2021.forecast-pair.v1`  
**Provider:** Heiko Apel / GFZ Data Services  
**Categories:** `germany`, `ahr`, `river_flood`, `hazard_depth`, `hydrodynamic_model`, `gis`  
**Spatial scope:** Simulation window Altenahr to Sinzig at the Rhine confluence, not all Ahr reaches or mapped observation support.  
**Temporal scope:** July 2021 scenario maximum over time, separate issued-forecast forcing and retrospectively corrected forcing. Not an instantaneous field or two observed snapshots.  
**Resolution / granularity:** Two 2092 by 675 ESRI ASCII Grid maxima, depth metres, 10 m cells, EPSG:4647 as declared by GFZ documentation; no output CRS sidecars on the selected ASC members.  
**Potential roles:** `published_simulated_depth_benchmark`, `future_coverage_masked_ahr_extent_comparison`  
**Access hint:** `gfz_cc_by_4_0_original_two_pinned_asc_members_offline_no_model_admission`  
**Authoritative source:** <https://doi.org/10.5880/GFZ.4.4.2021.005>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Heiko Apel (2021), GFZ Data Services v1, CC BY 4.0. Original distribution 2021-005_Apel_Data_Altenahr-Sinzig.zip fetched once bounded, 6324743 bytes SHA-256 b4c59ee84446ac71b68d96c29e6c87670b783fbb45ccdd29a112a47757dc689b. Only two exact source ASC members replayed by research_runners/gfz_ahr_rim2d_depth_pair_v0.py; same grid and all 1412100 cells numeric, no declared NoData cells encountered, zero depth is a simulated zero and does not establish hydraulic or observed support. Depth &gt;=0.10 m: issued forecast 79337 cells, corrected 95423, intersection 79337. Maximum depth 13.982 m / 15.674 m, respectively. These thresholds describe the model pair only, not observed performance or a calibrated wet threshold. Corrected forcing is post-event, uses reconstructed/scaled Altenahr gauge stage, not a contemporaneous independent forecast. Apel et al. https://doi.org/10.5194/nhess-22-3005-2022 report comparison against LfU extent and resident flood marks; upstream independence from the KIT mosaic not proven. For comparison with KIT, align CRS, scope, event and acquisition semantics and obtain a defensible observation mask; no false-positive score or new holdout claimed.
