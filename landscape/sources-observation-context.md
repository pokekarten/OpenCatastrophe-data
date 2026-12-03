<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-observation-context.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-observation-context.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-10-31`  
**Purpose:** Non-admission discovery registry of observation and physical-context sources relevant to catastrophe risk.

**Entries:** 20

## RADKLIM gauge-adjusted one-hour precipitation sums v2017.002

**Candidate ID:** `dwd.radklim.rw.v2017.002`  
**Provider:** Deutscher Wetterdienst  
**Categories:** `precipitation`, `weather_radar`, `extreme_rainfall`, `validation`  
**Spatial scope:** Germany  
**Temporal scope:** 2001-2025 available through the core release and later extensions as of 2026-08  
**Resolution / granularity:** 1 km grid; hourly gauge-adjusted radar precipitation sums  
**Potential roles:** `extreme_precipitation_validation`, `flood_forcing`, `convective_hazard_context`  
**Access hint:** `public_download`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Extensions and supplements sit outside the original DOI core; freeze the exact time span and corrected/supplement files, including the documented 2021 NetCDF correction, before use.

## CatRaRE W3 Eta heavy-rainfall event catalogue v2025.01

**Candidate ID:** `dwd.catrare.w3-eta.v2025.01`  
**Provider:** Deutscher Wetterdienst  
**Categories:** `extreme_rainfall`, `event_catalogue`, `weather_radar`, `validation`  
**Spatial scope:** Germany  
**Temporal scope:** 2001-2024  
**Resolution / granularity:** independent radar-based heavy-rainfall events derived from 1 km RADKLIM-RW across 11 accumulation durations  
**Potential roles:** `pluvial_flood_event_validation`, `extreme_rainfall_catalogue`, `event_severity_benchmark`  
**Access hint:** `public_download`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_CatRaRE_W3_Eta_v2025.01-en.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Event objects are derived using a specific W3 threshold and Eta selection method; preserve catalogue version, event-definition semantics and the distinction from raw precipitation fields.

## CatRaRE W3 Eta heavy-rainfall event catalogue v2026.01

**Candidate ID:** `dwd.catrare.w3-eta.v2026.01`  
**Provider:** Deutscher Wetterdienst  
**Categories:** `extreme_rainfall`, `event_catalogue`, `weather_radar`, `validation`  
**Spatial scope:** Germany  
**Temporal scope:** 2001-01-01 to 2025-12-31, dataset version v2026.01  
**Resolution / granularity:** CSV event identifiers and dates; ESRI File Geodatabase precipitation-maxima points and event-zone polygons, derived from 1 km hourly RADKLIM-RW across 11 durations  
**Potential roles:** `pluvial_flood_event_validation`, `extreme_rainfall_catalogue`, `source_lineage_link_with_radklim`  
**Access hint:** `public_dwd_cdc_cc_by_4_fixed_4096_byte_range_probe_full_csv_not_admitted`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_CatRaRE_W3_Eta_v2026.01-de.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Latest independently observed official v2026.01 product: same RADKLIM-RW V2017.002 parent as earlier v2025.01, extended to 2025. NOT an independent validation of that radar product. Keep W3 selection threshold, version, KEY_FIELD/Event_ID, UTC event times, RADKLIM-native projection, publication corrections and event-zone geometry exact; verify source bytes/SHA256 and terms before admission. Do not add W3 and T5 event counts as distinct weather events. Fixed 2026.01 official CSV at https://opendata.dwd.de/climate_environment/CDC/event_catalogues/germany/precipitation/CatRaRE_v2026.01/data/CatRaRE_2001_2025_W3_Eta_v2026_01.csv (directory size 12,410,601 bytes); 2026.01 DOI landing-page CSV hyperlink incorrectly targets 2025 version and returns 404. Original DWD CDC Terms_of_use.pdf confirms CC BY 4.0 with DWD attribution. A bounded HTTP Range bytes=0-4095 was retrieved live and 67 header fields / first 3 W3_Eta event records verified: prefix SHA-256 a3e02cb676b855390c0a9b69f41352c7c3dff74c7c25e2578727e8397f9d9b12. This is only the prefix digest, NOT a complete 12.4 MB file hash; source remains not admitted until full-file identity, coordinates, time zone, event semantics and dependency consistency are validated.

## CatRaRE T5 Eta five-year-threshold heavy-rainfall catalogue v2026.01

**Candidate ID:** `dwd.catrare.t5-eta.v2026.01`  
**Provider:** Deutscher Wetterdienst  
**Categories:** `extreme_rainfall`, `event_catalogue`, `weather_radar`, `validation`  
**Spatial scope:** Germany  
**Temporal scope:** 2001-01-01 to 2025-12-31, dataset version v2026.01  
**Resolution / granularity:** CSV events and geodatabase point/polygon records derived from 1 km RADKLIM-RW, threshold based on five-year return period, across 11 accumulation durations  
**Potential roles:** `extreme_rainfall_catalogue`, `event_definition_sensitivity_check`, `source_lineage_link_with_radklim`  
**Access hint:** `public_dwd_cdc_cc_by_4_fixed_4096_byte_range_probe_full_csv_not_admitted`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_CatRaRE_T5_Eta_v2026.01-de.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** T5 and W3 are distinct detection thresholds based on the same radar precipitation source, NOT independent event catalogues. Preserve exact threshold and Eta selection, original event ids qualified by catalogue variant/release, UTC time, event-zone polygon and projection. Require source bytes checksum, licences and threshold-specific event alignment before quantitative comparison or flood-model use. Official v2026.01 T5 CSV: https://opendata.dwd.de/climate_environment/CDC/event_catalogues/germany/precipitation/CatRaRE_v2026.01/data/CatRaRE_2001_2025_T5_Eta_v2026_01.csv (17,208,653 bytes in DWD directory). Original DWD CDC Terms_of_use.pdf confirms CC BY 4.0 requiring DWD attribution. One real HTTP Range bytes=0-4095 (4096 bytes, 67 columns, first three T5_Eta records) has SHA-256 5dc4b6f0dac14f0a442103b78c16f647556bd870898aabff6d9f62aa4534f542. This is only a partial-response digest: no full 17.2-MB file hash, event geometry/CRS/time-zone scientific validation or CAT-model admission. T5 and W3 are derived from the SAME RADKLIM parent, and must NOT be added as independent meteorological events.

## HYRAS-DE hydrometeorological gridded data

**Candidate ID:** `dwd.hyras-de`  
**Provider:** Deutscher Wetterdienst  
**Categories:** `hydrometeorology`, `precipitation`, `temperature`, `humidity`, `climate_baseline`  
**Spatial scope:** Germany, with related HYRAS products extending into adjacent river basins  
**Temporal scope:** long-term daily products including 1951-2020 reference data; product-dependent updates  
**Resolution / granularity:** product-dependent daily grids; HYRAS-DE precipitation includes 1 km products and broader HYRAS variables include 5 km grids  
**Potential roles:** `regional_climate_baseline`, `hydrological_forcing`, `bias_adjustment_reference`  
**Access hint:** `public_hyras_de_with_product_specific_scope`  
**Authoritative source:** <https://www.dwd.de/DE/leistungen/hyras/hyras.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Do not treat the HYRAS family as one homogeneous asset: geography, variable, grid, version and access conditions differ between HYRAS-DE and broader project products.

## SMAP L4 Global Surface and Root Zone Soil Moisture Geophysical Data v8

**Candidate ID:** `nasa.smap.spl4smgp.v8`  
**Provider:** NASA NSIDC DAAC  
**Categories:** `soil_moisture`, `hydrology`, `drought`, `landslide_context`  
**Spatial scope:** global land  
**Temporal scope:** 2015-present  
**Resolution / granularity:** 3-hourly 9 km EASE-Grid 2.0 land-surface fields  
**Potential roles:** `antecedent_soil_moisture`, `flood_and_landslide_covariates`, `drought_state_validation`  
**Access hint:** `earthdata_access`  
**Authoritative source:** <https://nsidc.org/data/spl4smgp/versions/8>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** This is a model-and-assimilation Level-4 product rather than direct soil-moisture observations at every grid cell; preserve version, assimilation inputs and quality fields.

## JPL GRACE/GRACE-FO Mascon CRI RL06.3Mv04

**Candidate ID:** `nasa.jpl.grace-gracefo.mascon-cri.rl06.3mv04`  
**Provider:** NASA JPL PO.DAAC  
**Categories:** `terrestrial_water_storage`, `groundwater_context`, `drought`, `hydrology`  
**Spatial scope:** global  
**Temporal scope:** 2002-present  
**Resolution / granularity:** Level-3 monthly gridded global water-storage/equivalent-water-height anomalies relative to a time mean, with Coastal Resolution Improvement filtering  
**Potential roles:** `water_storage_anomaly`, `drought_and_groundwater_context`, `large_scale_hydrology_validation`  
**Access hint:** `earthdata_access`  
**Authoritative source:** <https://podaac.jpl.nasa.gov/dataset/TELLUS_GRAC-GRFO_MASCON_CRI_GRID_RL06.3_V4>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** RL06.3Mv04 is a spatially smoothed GRACE/GRACE-FO mass-change product: the CRI filter is intended to reduce signal leakage across coastlines, but the field remains a large-scale water-storage/equivalent-water-height anomaly rather than a local groundwater measurement or independent in-situ truth. Freeze the exact release, anomaly reference and filtering treatment before validation.

## USGS ShakeMap

**Candidate ID:** `usgs.shakemap`  
**Provider:** U.S. Geological Survey Earthquake Hazards Program  
**Categories:** `earthquake`, `ground_motion`, `event_footprint`, `validation`  
**Spatial scope:** event-dependent global and regional coverage  
**Temporal scope:** historical event products plus near-real-time significant earthquakes  
**Resolution / granularity:** event-specific ground-motion and shaking-intensity maps  
**Potential roles:** `earthquake_footprint_validation`, `ground_motion_benchmark`, `event_impact_context`  
**Access hint:** `public_event_products`  
**Authoritative source:** <https://earthquake.usgs.gov/data/shakemap/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** ShakeMap combines observations and modelling and can be revised after an event; pin the exact event/product revision and distinguish measured from interpolated/modelled fields.

## Global Earthquake-Triggered Ground-Failure Inventory Database

**Candidate ID:** `usgs.earthquake-ground-failure-inventories`  
**Provider:** U.S. Geological Survey Landslide Hazards Program  
**Categories:** `earthquake`, `landslide`, `liquefaction`, `secondary_peril`, `validation`  
**Spatial scope:** global collection of event inventories  
**Temporal scope:** historical earthquake-triggered inventories  
**Resolution / granularity:** original digital landslide/liquefaction inventories when available plus an integrated database with uniform attributes and per-inventory mapping-method/completeness metadata  
**Potential roles:** `secondary_peril_validation`, `landslide_susceptibility_validation`, `liquefaction_validation`  
**Access hint:** `public_sciencebase_repository`  
**Authoritative source:** <https://www.usgs.gov/programs/landslide-hazards/science/global-earthquake-triggered-ground-failure-inventory-database>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** USGS aggregates inventories from USGS and non-USGS authors; mapping method and completeness are inventory-specific and, where recorded, reported by the original authors. Treat each event inventory as a provenance-bound validation case: do not infer uniform negative labels from unmapped areas or pool inventories as equally complete ground truth.

## European Ground Motion Service Basic

**Candidate ID:** `copernicus.clms.egms.basic.v1`  
**Provider:** Copernicus Land Monitoring Service  
**Categories:** `ground_motion`, `insar`, `subsidence`, `landslide_context`, `infrastructure_context`  
**Spatial scope:** Europe  
**Temporal scope:** 2016-present with annual releases  
**Resolution / granularity:** Sentinel-1 InSAR vector measurement points at approximately 5 x 20 m source resolution  
**Potential roles:** `subsidence_monitoring`, `landslide_motion_context`, `infrastructure_ground_motion`  
**Access hint:** `public_explorer_and_api`  
**Authoritative source:** <https://land.copernicus.eu/en/products/european-ground-motion-service/egms-basic>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Basic measurements are satellite line-of-sight displacement products with quality/localisation limitations; Basic, Calibrated and Ortho products must not be conflated.

## CEMS historical fire danger indices

**Candidate ID:** `copernicus.cems.fire-danger-historical.v1`  
**Provider:** Copernicus Emergency Management Service / ECMWF / JRC  
**Categories:** `wildfire`, `fire_weather`, `reanalysis`, `climate`  
**Spatial scope:** global land  
**Temporal scope:** 1940-present  
**Resolution / granularity:** daily fire-danger indices; 0.25 degree reanalysis grid and 0.5 degree ensemble grid  
**Potential roles:** `fire_weather_baseline`, `wildfire_hazard_covariates`, `historical_fire_danger_validation`  
**Access hint:** `registered_public_data_store`  
**Authoritative source:** <https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Indices reconstruct meteorological fire danger from ERA5 forcing and are not burned-area or ignition observations; select the exact fire-danger model and variable before use.

## CAMS global atmospheric-composition reanalysis EAC4

**Candidate ID:** `copernicus.cams.eac4`  
**Provider:** Copernicus Atmosphere Monitoring Service / ECMWF  
**Categories:** `atmospheric_composition`, `smoke`, `dust`, `air_quality`, `reanalysis`  
**Spatial scope:** global  
**Temporal scope:** 2003-2025 in the current reanalysis release  
**Resolution / granularity:** 3-hourly 0.75 degree gridded atmospheric-composition fields  
**Potential roles:** `wildfire_smoke_context`, `dust_hazard_context`, `air_quality_validation`  
**Access hint:** `registered_public_data_store`  
**Authoritative source:** <https://ads.atmosphere.copernicus.eu/datasets/cams-global-reanalysis-eac4>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** EAC4 is an assimilated atmospheric-composition reanalysis, not direct pollutant observations everywhere; exact species, level, units and temporal aggregation must be frozen.

## NOAA CO-OPS water-level observations and derived products

**Candidate ID:** `noaa.coops.water-levels`  
**Provider:** NOAA Center for Operational Oceanographic Products and Services  
**Categories:** `coastal_water_level`, `storm_surge`, `tide_gauges`, `validation`  
**Spatial scope:** United States coasts and Great Lakes station network  
**Temporal scope:** station-dependent historical records through near-real-time observations  
**Resolution / granularity:** station observations including 1-minute, 6-minute, hourly and verified aggregate water-level products  
**Potential roles:** `storm_surge_validation`, `coastal_water_level_validation`, `extreme_water_level_benchmark`  
**Access hint:** `public_api_and_download`  
**Authoritative source:** <https://tidesandcurrents.noaa.gov/products.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Preliminary and verified products differ; freeze station, product, datum and time zone. Beryl event sample: NOAA/NOS/CO-OPS Matagorda Bay Entrance Channel 8773767, MHHW datum, metric metres, GMT, 2024-07-07 18:00 through 2024-07-09 00:00 UTC inclusive. The two fixed Data API products are water_level and predictions at interval 6. Observations: 22652 bytes SHA-256 234fa84f1c08989088d7e939065c93a002e8c0d6a35052f0453f6abc90e94b2c; predictions: 11726 bytes SHA-256 bda889217e56c7a2fd6ed6c8efd59b4a037d82a4762ccf64a93c99cd95e96b05. All 301 six-minute timestamps match; all observations as published q=v and flags 0,0,0,0. At 2024-07-08 07:30 UTC, peak observed storm tide 0.842 m above MHHW and peak observed-minus-astronomical-tide residual 1.187 m, using prediction -0.345 m above MHHW. Observed peak rounds to 2.76 ft above MHHW, matching the same-station NOAA table https://tidesandcurrents.noaa.gov/inundationdb/inundation.html?id=8773767, not independent validation. Landfall 08:40 UTC is bracketed, not sampled exactly. The residual is not measured inundation depth, wave height or independent hydrodynamic validation. Replay with research_runners/noaa_coops_beryl_matagorda_v0.py and --url PRODUCT for exact request. No changes to the separate San Francisco automated connectivity contract. Source NOAA/NOS/CO-OPS, public domain unless noted, https://tidesandcurrents.noaa.gov/disclaimers.html; derived summary, no raw bytes committed or model admission.

## NOAA DART deep-ocean tsunami measurements

**Candidate ID:** `noaa.ndbc.dart`  
**Provider:** NOAA National Data Buoy Center / Tsunami Program  
**Categories:** `tsunami`, `ocean_observations`, `bottom_pressure`, `validation`  
**Spatial scope:** operational deep-ocean DART station network  
**Temporal scope:** station-dependent real-time and historical records  
**Resolution / granularity:** bottom-pressure-derived water-column-height measurements with event-dependent reporting intervals  
**Potential roles:** `tsunami_propagation_validation`, `deep_ocean_event_detection`, `tsunami_model_benchmark`  
**Access hint:** `public_realtime_and_archive`  
**Authoritative source:** <https://www.ndbc.noaa.gov/dart/dart.shtml>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Operational, test and historical station states must be distinguished; pressure-to-height conversion, station relocation and measurement-type cadence are material semantics.

## Integrated Global Radiosonde Archive v2.2

**Candidate ID:** `noaa.ncei.igra.v2.2`  
**Provider:** NOAA National Centers for Environmental Information  
**Categories:** `upper_air`, `weather_observations`, `wind`, `humidity`, `validation`  
**Spatial scope:** global network of more than 2,800 stations  
**Temporal scope:** 1905-present; near-real-time updates from about 800 stations within a network of more than 2,800  
**Resolution / granularity:** quality-controlled radiosonde and pilot-balloon soundings at pressure/height levels, plus separate monthly-mean and sounding-derived-parameter products  
**Potential roles:** `upper_air_validation`, `wind_profile_validation`, `convective_environment_context`  
**Access hint:** `public_https_download`  
**Authoritative source:** <https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** IGRA v2.2, introduced in 2023, added two BUFR input streams to maintain coverage as reporting formats changed. NCEI applies gross-error quality control but does not homogenize jumps from station relocation, instrumentation or observing-practice changes; some records are composited from nearby stations. Freeze station identity/history, source stream, level type and whether raw soundings or derived products are used.

## Randolph Glacier Inventory v7

**Candidate ID:** `nsidc.rgi.v7`  
**Provider:** IACS / GLIMS community via NASA NSIDC DAAC  
**Categories:** `cryosphere`, `glacier_geometry`, `climate_context`, `exposure_context`  
**Spatial scope:** global glaciers outside ice sheets  
**Temporal scope:** inventory snapshot centred approximately on year 2000  
**Resolution / granularity:** glacier outlines, complexes, centerlines, hypsometry and attributes  
**Potential roles:** `glacier_exposure_context`, `glacial_hazard_context`, `cryosphere_baseline`  
**Access hint:** `nsidc_data_access`  
**Authoritative source:** <https://nsidc.org/data/nsidc-0770/versions/7>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** RGI v7 is a glacier-outline inventory snapshot and is explicitly not suitable as a glacier-by-glacier area-change-rate time series.

## ICESat-2 ATL06 Land Ice Height v7

**Candidate ID:** `nasa.icesat2.atl06.v7`  
**Provider:** NASA NSIDC DAAC  
**Categories:** `cryosphere`, `elevation`, `land_ice`, `validation`  
**Spatial scope:** global land-ice observation tracks  
**Temporal scope:** ICESat-2 mission period  
**Resolution / granularity:** geolocated land-ice surface-height estimates with quality and ancillary parameters  
**Potential roles:** `land_ice_elevation_validation`, `glacier_change_context`, `cryosphere_hazard_research`  
**Access hint:** `earthdata_access`  
**Authoritative source:** <https://nsidc.org/data/atl06/versions/7>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** ATL06 heights are referenced to the WGS84 ellipsoid and include quality parameters; track sampling must not be treated as a wall-to-wall gridded elevation surface.

## Copernicus HRL Impervious Built-Up 2024

**Candidate ID:** `copernicus.clms.impervious-built-up.2024`  
**Provider:** Copernicus Land Monitoring Service  
**Categories:** `built_environment`, `imperviousness`, `exposure_context`, `remote_sensing`  
**Spatial scope:** Europe  
**Temporal scope:** 2024 reference year  
**Resolution / granularity:** 10 m binary built-up grid plus 100 m share-of-built-up layer and confidence information  
**Potential roles:** `built_environment_proxy`, `urban_exposure_context`, `runoff_and_pluvial_flood_covariates`  
**Access hint:** `public_download_via_wekeo`  
**Authoritative source:** <https://land.copernicus.eu/en/products/high-resolution-layer-imperviousness/impervious-built-up-2024>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The current 2024 product is marked validation pending; built-up presence and imperviousness are exposure proxies rather than individual insured-building records.

## EUBUCCO v0.2 European building stock database

**Candidate ID:** `eubucco.buildings.v0.2`  
**Provider:** EUBUCCO / Potsdam Institute for Climate Impact Research / Technical University Berlin  
**Categories:** `buildings`, `exposure_context`, `building_attributes`, `vulnerability_context`  
**Spatial scope:** EU-27, United Kingdom, Norway and Switzerland  
**Temporal scope:** v0.2 harmonised release with source-dependent building vintages  
**Resolution / granularity:** individual building footprints and harmonised attributes for more than 322 million buildings  
**Potential roles:** `building_exposure_context`, `vulnerability_covariates`, `high_resolution_exposure_benchmark`  
**Access hint:** `public_download_with_source_specific_licensing`  
**Authoritative source:** <https://docs.eubucco.com/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** EUBUCCO harmonises many government, OSM and Microsoft sources and mixes ground-truth, merged and ML-estimated attributes; downstream use must preserve per-source provenance, uncertainty and licence compatibility.

## NOAA NDBC Standard Meteorological buoy archives

**Candidate ID:** `noaa.ndbc.stdmet`  
**Provider:** NOAA National Data Buoy Center (NDBC)  
**Categories:** `wind`, `ocean_observations`, `validation`  
**Spatial scope:** station-specific marine points; first reviewed sample is NOAA buoy 42019 offshore Freeport, Texas (27.910 N, 95.345 W)  
**Temporal scope:** station- and archive-year dependent; replay 2024-07-07 18:00 to 2024-07-09 00:00 UTC inclusive  
**Resolution / granularity:** sample has 10-minute timestamp grid; averaging and reporting cadence vary by field  
**Potential roles:** `offshore_wind_station_reference`, `sea_level_pressure_context`, `significant_wave_height_context`  
**Access hint:** `public_https_download`  
**Authoritative source:** <https://www.ndbc.noaa.gov/station_history.php?station=42019>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Exact NOAA/NDBC THREDDS 42019h2024.nc tested with research_runners/noaa_ndbc_42019_beryl_stdmet_v0.py; the root review statuses apply to the broader product, not just this NOAA-owned station sample. Beryl window has 181 consecutive UTC records, all populated for wind speed, gust and sea-level pressure; wind 24.3 m/s at 03:00Z, gust 33.3 m/s at 03:10Z, pressure 992.3 hPa at 03:30Z on July 8. Significant wave height 59 values and 122 archive fills (not zeros; cadence differs), maximum 6.83 m. NHC Table 3 gives event anemometer height 3.2 m and same-station 53 kt 1-minute wind (not the archived average) and 65 kt gust; neither is an independent holdout. Timestamp is a report label, not a reconstruction of instantaneous peak or exact integration interval. No 10 m land wind, spatial footprint or loss use.
