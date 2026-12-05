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
**Purpose:** Non-admission evidence for the 2021 Ahr inundation reconstruction, simulated depth pair and a separate CEMS observation-support diagnostic.

**Entries:** 4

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

## Copernicus EMS Ahr July 2021 Grading Monitoring 01, AOI15 (r1 RTP01 v3)

**Candidate ID:** `eu.cems.emsr517.ahr.grading-monit01.aoi15.v3`  
**Provider:** Copernicus Emergency Management Service (© 2021 European Union)  
**Categories:** `germany`, `ahr`, `river_flood`, `observed_extent`, `remote_sensing`, `gis`  
**Spatial scope:** Official AOI15 Bad Neuenahr-Ahrweiler grading vector product (including Altenahr). Provisional support is restricted to post-event source ID 6 and clipped to the product AOI.  
**Temporal scope:** Source 6 Pléiades acquired 20 July 2021 at 10:35:35Z; source 7 aerial imagery dated 16 July 2021 is a separate acquisition with no verified time here. Not an event-maximum map.  
**Resolution / granularity:** Shapefile components in longitude/latitude EPSG:4326; EPSG:3035 area diagnostic. Pléiades source 6 has estimated 0.5 m ground sample distance; no raw imagery was fetched.  
**Potential roles:** `acquisition_specific_spatial_support_diagnostic`, `positive_inundation_extent_reference`  
**Access hint:** `cems_public_vector_product_attribution_original_replayed_no_model_admission`  
**Authoritative source:** <https://mapping.emergency.copernicus.eu/activations/EMSR517/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Copernicus Emergency Management Service (© 2021 European Union), [EMSR517] Bad Neuenahr-Ahrweiler (AOI15): Grading Monitoring 01. Exact r1 RTP01 v3 vector archive https://cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/EMSR517/EMSR517_AOI15_GRA_MONIT01_r1_RTP01_v3_vector.zip (5785961 bytes, SHA-256 dc65d1861a850c4bc6fb2985759d45c1f08cb45c8345cbe027eef160de216808). Selected vector/DBF members only, not raw Pléiades or DLR imagery. Per https://mapping.emergency.copernicus.eu/terms-and-conditions/ public mapping data use is subject to attribution and third-party rights; https://mapping.emergency.copernicus.eu/about/citation-guidelines/ applies. GDAL 3.10.3 replay: AOI 120.26876 square km; source-6 intersection 118.31729; its own 117 intersecting Not Analysed geometries remove 33.83703 after union, leaving 84.48026 provisional square km. ObservedEvent has separately attributed source 6 (23 Flooded area and 43 Flood trace) and source 7 (59 and 48). Source-6 mapped flooded area union 1.07075048 square km; 0.00076217 square km lies outside the provisional support, so do not equate the mask with verified classification coverage or treat unmarked areas as dry. The separated source-6 wet polygons are a date-specific positive reference only, not the KIT mosaic coverage, peak flood truth or an independent holdout. Reproduce from the local ZIP with research_runners/cems_ahr_source6_support_v0.py and GDAL Python bindings. No geometry redistributed, no negative labels, false-alarm score or model admission.

## Ahr July 2021 image-interpreted structural building damage ratings (4TU v1)

**Candidate ID:** `de.ahr.structural-damage.4tu.raters123.v1`  
**Provider:** Samprogna Mohor et al. (2025) / 4TU.ResearchData; OpenStreetMap contributors (2022) for geometry  
**Categories:** `germany`, `ahr`, `river_flood`, `building_damage`, `remote_sensing`, `ordinal_ratings`  
**Spatial scope:** One published WGS84 EPSG:4326 shapefile for Ahrweiler district. 19,507 polygon roster records; coverage is not demonstrated for all exposed or affected buildings.  
**Temporal scope:** July 2021 event; imagery 22 and 24–28 July 2021; reference geometry from OSM 2022 and visual rating work June 2022 to April 2023. Not pre-event building inventory.  
**Resolution / granularity:** Building-level visual ratings D0–D6, up to three raters, ungraded blanks, separate later-demolition / not-a-building cases; no severity-to-cost conversion.  
**Potential roles:** `structural_damage_ordinal_reference`, `candidate_for_spatial_damage_hypothesis_falsification`  
**Access hint:** `publisher_open_odbl_1_0_exact_zip_offline_ordinal_counts_only`  
**Authoritative source:** <https://doi.org/10.4121/8f7a21d3-9bb9-4808-ae51-761eb3fba986.v1>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Version 1 public dataset https://data.4tu.nl/datasets/8f7a21d3-9bb9-4808-ae51-761eb3fba986/1 explicitly licensed ODbL 1.0; contains information from Samprogna Mohor et al. (2025), 4TU and OpenStreetMap contributors. The exact ZIP (1543099 bytes, publisher MD5 138e48ba62452f6e7fd5f65255668be2, SHA-256 9acd6cebe4ebdab578cbcb8fde08242f490dfd070db6f322e0713814584663ba) and data description (37263 bytes, SHA-256 96973a748b4bc945777e480a35a8c10272d03f376f31baff6fee9a86553c19db) matched exact publisher metadata. Companion research article DOI 10.1111/jfr3.12983 restricts its underlying study data; this versioned open deposit does not confer access to those other records or the source imagery. Native DBF and GDAL agree: 19507 rows, direct D0–D6 coverage 1 row with no direct rater, 17790 with one, 1068 with two, 648 with three; 612 rows carry the published analysis flag, not the same cohort as three direct grades. Separate one literal not-a-building token, missing and later demolition D5b; do not map any to D0, D5 or D6. Ratings are an ordinal structural reference, not ground-truth repair cost, individual losses or an unbiased population rate. Do not rank model variants against them until reliable overlap, ascertainment and rating uncertainty are handled; no independent holdout proven. Offline runner research_runners/ahr_building_damage_raters_v0.py emits aggregates only; neither geometries nor row-level attributes are committed.
