<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-cologne-hazard-exposure-20261114.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-cologne-hazard-exposure-20261114.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-11-14`  
**Purpose:** Non-admission source discovery for Cologne flood, municipal geographies and urban trees; distinguishes official reusable NRW dataset listings from viewing-only StEB 3D maps, with no data/model admission.

**Entries:** 4

## Cologne municipal statistical geography GeoPackage and KGG WFS (2026)

**Candidate ID:** `de.koeln.statistik.rbs-geopackage.2026`  
**Provider:** Stadt Köln, Amt für Stadtentwicklung und Statistik  
**Categories:** `germany`, `cologne`, `administrative_boundaries`, `address_context`, `exposure_geometry`, `wfs`  
**Spatial scope:** Stadt Köln, North Rhine-Westphalia, Germany; municipal statistical geographies, districts and street/block units, not a national building inventory  
**Temporal scope:** Continuously maintained publisher collection; public dataset page updated 2026-09-24; exact ZIP and WFS feature revision not yet captured  
**Resolution / granularity:** Published GeoPackage ZIP plus WFS collection service with city, district, neighbourhood, statistical-quarter, block and other municipal planning divisions; address data provided via separate district-scoped service  
**Potential roles:** `cologne_pilot_spatial_join_key`, `neighbourhood_aggregation_geometry`, `synthetic_exposure_geographical_support`, `regional_hazard_overlay_context`  
**Access hint:** `official_wfs20_zero_2_0_bounded_hits_and_one_feature_geojson_source_bytes_probed_not_persisted_not_admitted`  
**Authoritative source:** <https://www.offenedaten-koeln.de/dataset/geopackage-raumbezugssystem-koeln>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official Stadt Köln dataset updated 2026-09-24 lists ZIP GeoPackage RBS and KGG Sammeldienst WFS/WMS; attributes include municipal geographies and separately described address relations to ALKIS building IDs and building functions. Some address layers are published through another district-scoped service. No ZIP bytes acquired; original WFS responses were inspected ephemerally. Verify exact distribution URLs, per-asset reuse rights and WFS schema, CRS, update timestamp and identifiers before any data/model acquisition. Statistical geography is not owner, insurer, insured address or property TIV. Exact official WFS https://geoportal.stadt-koeln.de/arcgis/services/basiskarten/kgg/MapServer/WFSServer?request=GetCapabilities&amp;service=WFS ; supports WFS 2.0.0, OGC GetFeature, GeoJSON/GeoPackage output and DefaultCRS EPSG:25832. Official layer Basiskarten_kgg:Stadtviertel. WFS AccessConstraints states Datenlizenz Deutschland Zero 2.0; product/asset-specific rights review remains open. A bounded GetFeature resultType=hits COUNT=1 request responded as WFS 2.0 FeatureCollection with numberReturned=0, numberMatched=374, timeStamp 2026-11-14T19:57:30Z. This is a provider-reported count for this one layer/query and NOT a verified count of all geographic levels/addresses or insured property exposures. One original 5650-byte GeoJSON MultiPolygon response with 13 property fields was inspected ephemerally (SHA-256 4c3e48d56fbcdcbc703d142b6caea4cd0546965331fa94ded300279057be44b6), with provider declared EPSG:4326; no bytes were persisted and no scientific or legal admission completed. Reproduce using research_runners/cologne_public_wfs_hits_probe_v0.py. For exact original API request and source-byte receipts, see docs/research/cologne-public-geodata-pilot-20261114.md and research_runners/cologne_public_wfs_feature_probe_v0.py. A one-feature probe is not a complete or licensed model consumer dataset. Follow-up 2026-11-14: exact official service https://geoportal.stadt-koeln.de/arcgis/rest/services/basiskarten/kgg/MapServer?f=pjson identifies MapServer/3 Stadtteil and MapServer/5 Koeln polygon layers. Bounded provider-side WGS84 Point intersects polygon queries with no geometry returned: 5/5 independently transformed tree points each matched one polygon in each layer; 4/4 available Baumkataster Stadtteil name values matched and one source Stadtteil name was missing. Negative Berlin control returned 0 city and 0 Stadtteil polygon results. These are city-based polygon membership checks only; independent survey point accuracy, REST-specific terms, temporal vintage and model admission remain pending.

## Stadt Köln continuously updated managed-tree register, WFS and WMS (2026)

**Candidate ID:** `de.koeln.city-tree-register.2026`  
**Provider:** Stadt Köln, Amt für Landschaftspflege und Grünflächen  
**Categories:** `germany`, `cologne`, `urban_trees`, `windstorm`, `exposure_context`, `wfs`  
**Spatial scope:** Köln municipal street trees and city-managed trees on municipal objects only; not the complete urban tree stock  
**Temporal scope:** Publisher dataset metadata updated 2025-11-27, source describes daily updates; exact live WFS vintage not pinned  
**Resolution / granularity:** Individual managed trees with tree identifier, species, planting year, stem size, height, crown diameter and neighbourhood where recorded; WFS and WMS distributions  
**Potential roles:** `urban_tree_wind_fall_exposure_context`, `cologne_road_and_building_proximity_screening`, `municipal_tree_inventory_validation`  
**Access hint:** `official_wfs20_zero_2_0_bounded_hits_and_one_feature_geojson_source_bytes_probed_not_persisted_crs_ambiguous_not_admitted`  
**Authoritative source:** <https://www.offenedaten-koeln.de/dataset/baumkataster-koeln-fortlaufend-aktualisiert>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The city explicitly limits the register to municipally managed trees and warns that location/crown coordinates are not an official site survey; the data may contain gaps after a system migration. It is not a probability of tree failure or measured wind vulnerability. Verify individual WFS endpoint, licence, exact attributes, absent values and geometry before bounded source receipts. Do not ingest ownership-like fields or infer private-tree presence or insured claims. Official service GetCapabilities https://geoportal.stadt-koeln.de/wss/service/baumkataster_extern_wfs/guest?SERVICE=WFS&amp;REQUEST=GetCapabilities ; official layer ms:baumkataster, DefaultCRS EPSG:25832, WFS 2.0.0, GetFeature and GeoJSON output documented. WFS ServiceIdentification/AccessConstraints says Datenlizenz Deutschland Zero 2.0 (distribution-level rights signal, not yet formal data admission). A public read-only GetFeature request with VERSION=2.0.0, TYPENAMES=ms:baumkataster, RESULTTYPE=hits, COUNT=1 returned WFS FeatureCollection, numberReturned=0 and numberMatched=1 at provider timeStamp 2026-11-14T20:57:33 (provider clock). Since COUNT=1 is applied, numberMatched=1 is NOT an estimate of the total managed-tree inventory. One actual Point feature was inspected as an original 643-byte GeoJSON body, SHA-256 e958485ea97d6aa80e8d19575fc2fa8c472eeedb23abebce1e5c0f2c8f0b34ad, not persisted or approved for modelling; its coordinates were projected metre-like while the GeoJSON omitted CRS, even when requesting SRSNAME=EPSG:4326. WFS default EPSG:25832 must not silently become WGS84. Bounded read-only receipt probe now lives in research_runners/cologne_public_wfs_hits_probe_v0.py. For exact original API request and source-byte receipts, see docs/research/cologne-public-geodata-pilot-20261114.md and research_runners/cologne_public_wfs_feature_probe_v0.py. A one-feature probe is not a complete or licensed model consumer dataset. Follow-up original provider-side spatial challenge 2026-11-14: five SORTBY=Baumnummer/COUNT=1 tree Points transformed under the EPSG:25832 hypothesis to WGS84. Exactly five of five locations intersected one official KGG Cologne-city polygon and one official KGG Stadtteil polygon each. Of five tree rows four had nonblank Stadtteil labels, all four matched KGG names; one tree Stadtteil label was absent. A fixed outside-Cologne negative returned zero matching city and Stadtteil polygons. This supports an EPSG:25832 hypothesis, but it is not measured horizontal accuracy, fully verified CRS semantics, a provider snapshot, complete city exposure, or source admission. Reproducible offline science challenge: research_runners/cologne_tree_polygon_challenge_v0.py. Separate ArcGIS REST endpoint/service policy must be reviewed before reusable production access; original tree location/ID bytes not stored.

## NRW HWRM high-probability flood hazard depths, boundaries and velocities

**Candidate ID:** `de.nrw.lanuk.hwrm-hqhaeufig-flood.2026`  
**Provider:** LANUK Nordrhein-Westfalen / Bezirksregierungen NRW / Open.NRW  
**Categories:** `germany`, `north_rhine_westphalia`, `cologne`, `flood`, `river_flood`, `hazard_depth`, `gis`  
**Spatial scope:** North Rhine-Westphalia, Germany; to be clipped to Cologne only after geospatial and rights review  
**Temporal scope:** Publisher directory observed 2026-12-02: HQ10–50 Shape ZIPs list 2026-10-09 and both depth GeoTIFF ZIPs list 2026-12-01; timestamps are publication metadata, not underlying model vintage or immutable version identity.  
**Resolution / granularity:** EPSG:25832 statewide flood-area depth GeoTIFF ZIP (publisher-listed 1.8 GB), depth in at-risk areas GeoTIFF ZIP (861.6 MB), flood boundaries (142.3 MB) and velocities (5.3 MB) as Shape ZIPs; raster pixel schema and ZIP bytes not verified.  
**Potential roles:** `cologne_fluvial_hazard_overlay_candidate`, `flood_depth_damage_function_research`, `official_flood_extent_validation`  
**Access hint:** `official_nrw_hwrm_archives_datenlizenz_deutschland_zero_2_0_but_live_wms_capabilities_name_attribution_2_0_per_service_original_file_bytes_not_acquired`  
**Authoritative source:** <https://open.nrw/dataset/053549cf-b9c4-4633-80f9-680888ae5a04>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The publisher directory links the specific high-probability depth TIFF ZIP https://www.opengeodata.nrw.de/produkte/umwelt_klima/wasser/hochwasser/hwrm/HQhaeufig-Tiefen-UeberschwemmungsGebiete_EPSG25832_TIFF.zip and WMS https://www.wms.nrw.de/umwelt/wasser/HW_Gefahrenkarte?REQUEST=GetCapabilities&amp;SERVICE=WMS ; catalogue shows Datenlizenz Deutschland Zero 2.0 for named distributions. High probability HQ10-HQ50 is a regulatory scenario grouping, not a stochastic single-event loss frequency or building-level measured water height. Must pin original ZIP bytes, depth units, NoData, flood defence assumptions and version before admitted hazard raster or commercial use. Capabilities probe code is metadata-only. Exact original publisher index: https://www.opengeodata.nrw.de/produkte/umwelt_klima/wasser/hochwasser/hwrm/ ; direct release filenames and sizes were cross-checked there on 2026-11-14. Official WMS GetCapabilities Service/AccessConstraints inspected 2026-11-14 through a third-party public XML view and states Datenlizenz Deutschland Namensnennung 2.0 with required attribution 'Land NRW'; this is different from the official downloadable HWRM archive directory, which displays DL-DE Zero 2.0. These per-distribution terms must not be conflated. The third-party XML-to-Markdown view alone supplied no exact original response identity; a later independent original-byte HTTP GetCapabilities GET with status 200 confirmed WMS 1.3.0, 19 named layers, 112777 bytes, SHA-256 b5d72228b7c3c926c9765e79be3ee516237fa2a31054578e57e4ea2cbb4e095e and original Service/AccessConstraints SHA-256 2b280a54d318695d430248562d1fbc0d074349dd27df444d3e72633e2f978c03. This remains a metadata-service receipt only, not a downloaded/reviewed flood raster asset or model admission. On 2026-11-15 the exact committed source code for research_runners/cologne_hwrm_service_probe_v0.py at commit b4f68daa8a3120ca01f2233fdaf58598d9821d1a (source SHA-256 29df0619690ee49f2a49938c318424c8be60956adc767e1c086b1295afd5b001) was loaded from immutable GitHub raw content and its own probe_live() function executed against the official WMS service. It returned verified_live=true and reviewed_service_terms_match=true for original 112777-byte XML, 19 layers and the reviewed attribution/terms SHA. Access contract access/de.nrw.lanuk.hwrm-hw-gefahrenkarte.wms.2026.json now defines strictly bounded metadata-only access and fails closed on version/terms drift; this is NOT original flood-raster approval, archive ingestion or production NeonDB admission. On 2026-12-02, the publisher directory and the catalogue entry for the specific HQ10–50 flood-area depth distribution showed DL-DE Zero 2.0. The publisher link uses uppercase Gebiete while the catalogue link uses lowercase gebiete; do not assume the URLs are aliases. An anonymous 64-byte Range request from the execution environment timed out for both variants and for HWRM_meta.zip: no HTTP status or original archive bytes were obtained. This does not establish a provider outage, missing asset, integrity or raster admission.

## StEB Köln interactive 3D pluvial and flood hazard viewer (2025)

**Candidate ID:** `de.koeln.steb-3d-pluvial-hazard.2025`  
**Provider:** Stadtentwässerungsbetriebe Köln AöR (StEB Köln)  
**Categories:** `germany`, `cologne`, `pluvial_flood`, `groundwater_flood`, `urban_flood`, `hazard_map`  
**Spatial scope:** Stadt Köln, Germany; public interactive view for heavy rainfall and Rhine/tributary or groundwater flood scenarios  
**Temporal scope:** New 3D heavy-rainfall visualisation published June 2025; future updates and scenario versions need provider confirmation  
**Resolution / granularity:** Interactive scenario visualisation with water levels at buildings, flow indicators and evolving storm snapshots; no confirmed machine download of original numerical model grids  
**Potential roles:** `cologne_flood_visual_plausibility_check`, `municipal_hazard_model_comparison_after_permission`  
**Access hint:** `public_browser_view_only_raw_machine_endpoint_and_reuse_rights_unverified_do_not_scrape`  
**Authoritative source:** <https://steb-koeln.de/service/karten-und-anwendungen/ueberflutungsgefahrenkarten>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** StEB describes its city-wide maps and visual rainfall simulations, but publication of an interactive free viewer is not a data-download or redistribution grant. Treat numerical tiles, depths, temporal sequences and any embedded application calls as unavailable for automated source acquisition unless the provider explicitly documents a machine endpoint and its licensing. Do not reverse-engineer or scrape viewer payloads. A scenario display alone is neither empirical event hazard nor a calibrated stochastic model.
