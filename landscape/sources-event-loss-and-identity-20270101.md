<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-event-loss-and-identity-20270101.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-event-loss-and-identity-20270101.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2027-01-01`  
**Purpose:** Non-admission discovery of public 2025–2026 disaster context, scope-aware loss estimates and insurer register observations. Reuse canonical source identities across risk-world consumers.

**Entries:** 177

## World Bank GRADE Myanmar Earthquake 28 March 2025

**Candidate ID:** `worldbank.myanmar.earthquake2025.grade`  
**Provider:** World Bank  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Myanmar 15 admin divisions exposure, 11 reported numeric damage rows, 4 omitted unknown; Bangkok impact context separate  
**Temporal scope:** 2025-03-28 event, assessment as of 2025-04-18  
**Resolution / granularity:** Published region/sector modelled exposure and direct economic damage table; preserve omitted cells as unknown.  
**Potential roles:** `reported_modelled_exposure_by_region_sector`, `reported_modelled_direct_economic_damage`, `post_event_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://documents1.worldbank.org/curated/en/099050525010539325/pdf/P507337-f483c42a-89b3-42c3-939e-d7e93126d55b.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Explicit USGS us7000pn9s reference to existing v23 sample; GRADE cites v20; no same intensity model, actual ground-up loss, insured loss or Thai Re allocation. No raw data, commercial use or model admission is inferred.

## Munich Re NatCatSERVICE 2025 full-year factsheet

**Candidate ID:** `munichre.natcatservice.2025.full-year-factsheet`  
**Provider:** Munich Re  
**Categories:** `event`, `economic`, `insurance`  
**Spatial scope:** Global annual and US storm cluster estimates, scope separately recorded  
**Temporal scope:** 2025 report, January 2026 edition  
**Resolution / granularity:** Published market economic and insured loss estimates by date/peril cluster; not issuer or payment observations.  
**Potential roles:** `industry_event_economic_loss_estimate`, `industry_event_insured_loss_estimate`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.munichre.com/content/dam/munichre/mrwebsiteslaunches/natcat-2026/MunichRe-NatCAT-Stats2025-Full-Year-Factsheet.pdf/_jcr_content/renditions/original./MunichRe-NatCAT-Stats2025-Full-Year-Factsheet.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Date/peril scope compared with CINF declared loss groups and NOAA reports; no exact event alias or insured market share. No raw data, commercial use or model admission is inferred.

## NWS Norman April 23 2026 severe storms

**Candidate ID:** `us.noaa.nws.oun.scs-20260423`  
**Provider:** NOAA NWS Norman  
**Categories:** `physical`, `event`  
**Spatial scope:** NWS Norman forecast region  
**Temporal scope:** 2026-04-23  
**Resolution / granularity:** Local official storm summary narrative and survey context; date/peril only.  
**Potential roles:** `event_scope_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/oun/events-20260423>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Local date/peril context, no Aon event equivalence. No raw data, commercial use or model admission is inferred.

## NWS Fort Worth April 24–29 2026 severe storms

**Candidate ID:** `us.noaa.nws.fwd.scs-20260424-29`  
**Provider:** NOAA NWS Fort Worth  
**Categories:** `physical`, `event`  
**Spatial scope:** NWS Fort Worth forecast region  
**Temporal scope:** 2026-04-24/29  
**Resolution / granularity:** Local official storm summary narrative and survey context; date/peril only.  
**Potential roles:** `event_scope_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/fwd/april2026svrwx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Local date/peril context, no Aon event equivalence. No raw data, commercial use or model admission is inferred.

## Aon Global Catastrophe Report H1 2026

**Candidate ID:** `insurance.aon.global-catastrophe-report.2026-h1`  
**Provider:** Aon  
**Categories:** `event`, `economic`, `insurance`  
**Spatial scope:** US Midwest/Southwest/Southeast, broader global report  
**Temporal scope:** 2026 H1; April 23–29 US SCS estimate  
**Resolution / granularity:** Published catastrophe estimate by report vintage and scope; not observed insurer cash.  
**Potential roles:** `industry_event_estimate_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.aon.com/getmedia/87b942cd-2658-456c-9269-f441b5ed4ddd/Global-Catastrophe-Report-2026_H1.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Published estimate scopes only; no physical ID or carrier allocation. No raw data, commercial use or model admission is inferred.

## Japan FSA Japanese non-life licence register, December 17 2026

**Candidate ID:** `jp.fsa.nonlife.20261217`  
**Provider:** Japan Financial Services Agency  
**Categories:** `insurance`, `reinsurance`, `legal_entity_identity`  
**Spatial scope:** Japan regulatory role; foreign presences do not determine home legal entity  
**Temporal scope:** 2026-12-17 dated observation; publication and effective date unknown  
**Resolution / granularity:** Dated legal name, corporate number and register-role observations; not ownership or active authorization history.  
**Potential roles:** `dated_regulatory_licence_list_observation`, `corporate_number_name_join`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.fsa.go.jp/menkyo/menkyoj/songai.xlsx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Exact Japanese corporate number and observed name; 4 prior GLEIF candidate links by registration, no legal owner inference. No raw data, commercial use or model admission is inferred.

## State Farm Missouri May 2025 claims update

**Candidate ID:** `us.statefarm.mo.stl-may2025-claims.20260417`  
**Provider:** State Farm  
**Categories:** `insurance`, `convective_storm`, `united_states`, `reported_claims`  
**Spatial scope:** St Louis metro area weather and Missouri reported payments  
**Temporal scope:** May 2025 broader weather; issuer update 2026-04-17  
**Resolution / granularity:** Company public aggregate claims handled (approximate) and payments (lower bound); no individual policy or precise tornado day  
**Potential roles:** `carrier_event_context`, `reported_claims_scope`, `historical_portfolio_constraint`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://www.statefarm.com/newsroom/for-the-record/there-for-our-missouri-customers>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Broad May wind/hail/tornado statement, not exclusively May 16 tornado or bank-confirmed cash. Absence of precise event, entity, contract or RI counterpart means unknown; no source rows or amount reproduced.

## American Family May 2025 St Louis claims response

**Candidate ID:** `us.amfam.mo.stl-may16-2025-response.20250517`  
**Provider:** American Family Insurance  
**Categories:** `insurance`, `convective_storm`, `united_states`, `carrier_response`  
**Spatial scope:** Multi-state response; explicit May 16 Missouri / St Louis area role  
**Temporal scope:** Report 2025-05-17, Missouri event 2025-05-16  
**Resolution / granularity:** Public insurer operational response context, no claim count or amount in the statement  
**Potential roles:** `carrier_event_context`, `claims_response_observation`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://newsroom.amfam.com/american-family-insurance-claims-teams-support-customers-impacted-by-severe-weather-across-several-states/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** A claims response site confirms response participation, not actual paid loss or policy coverage. Do not infer exact event alias, actual risk transfer or aggregate insurer share.

## Missouri DCI 2025 severe weather and St Louis tornado claims update

**Candidate ID:** `us.mo.dci.stl-tornado-claims.20260604`  
**Provider:** Missouri Department of Commerce and Insurance  
**Categories:** `insurance`, `event`, `convective_storm`, `reported_claims`  
**Spatial scope:** Missouri statewide annual weather and St Louis May 16 tornado subset  
**Temporal scope:** 2025 losses; reported status May 25 2026; update June 4 2026  
**Resolution / granularity:** Reported aggregate claim counts and paid amounts; statewide total and event subset; residential share qualifier  
**Potential roles:** `market_reported_claims_context`, `event_loss_observation`, `historical_portfolio_constraint`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://dci.mo.gov/node/2596>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Distinguish annual statewide from single tornado subset; never add them. Reported payments are not bank-confirmed cash. No carrier allocation, exact policy or reinsurance terms, individual asset identity or canonical event join is inferred. No raw source rows or amounts reproduced.

## NWS St Louis May 16 2025 tornado revised damage survey

**Candidate ID:** `us.noaa.nws.lsx.stl-tornado-revised-survey.20250516`  
**Provider:** NOAA National Weather Service St Louis  
**Categories:** `physical`, `event`, `convective_storm`, `tornado`  
**Spatial scope:** St Louis metropolitan area, Missouri and Illinois  
**Temporal scope:** 2025-05-16 event; revised survey webpage, revision publication date unknown  
**Resolution / granularity:** Separate reported EF-rated survey paths, widths and mapped damage point context; not insured claims or unique assets  
**Potential roles:** `event_scope_context`, `hazard_intensity_context`, `damage_survey_context`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://www.weather.gov/lsx/STLTornado>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Two reported tornado survey roles are not automatically one or two canonical events. Width and damage-point observations do not establish destroyed-building count, loss, policy or claims identity. Keep revision and event dates separate. No raw source rows or amounts reproduced.

## NWS Jacksonville Hurricane Nicole updated post-storm report

**Candidate ID:** `us.noaa.nws.jax.psh-nicole.20221201`  
**Provider:** NOAA National Weather Service Jacksonville  
**Categories:** `physical`, `event`, `coastal_water_level`, `tropical_cyclone`, `reported_damage`  
**Spatial scope:** Northeast Florida and southeast Georgia, NWS Jacksonville forecast area  
**Temporal scope:** November 2022 event; updated preliminary post-storm report dated 2022-12-01  
**Resolution / granularity:** Local station water levels and local datum, provider display-time label, county impact summaries; station and county roles remain distinct  
**Potential roles:** `local_water_level_validation`, `event_scope_context`, `reported_damage_context`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://www.weather.gov/media/jax/TropicalEventSummary/PSH_Nicole%20Issued%20by%20JAX.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Distinguish source-local MHHW table observations from narrative values, surge residuals and building water depth. Preliminary county damage estimates are not insured claims. No source-wide reuse, model or canonical event/asset identity admission; no raw values reproduced.

## NWS Wilmington October 10–13, 2025 coastal storm summary

**Candidate ID:** `us.noaa.nws.ilm.coastal-storm.20251010`  
**Provider:** NOAA National Weather Service Wilmington  
**Categories:** `physical`, `event`, `coastal_water_level`, `reported_damage`  
**Spatial scope:** Southeast North Carolina and northeast South Carolina  
**Temporal scope:** October 10–13, 2025 regional report, revision time may differ  
**Resolution / granularity:** Local station peak water levels in MLLW and MHHW, regional rainfall and qualitative road/property impact reports  
**Potential roles:** `local_water_level_validation`, `event_impact_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/ilm/Oct2025CoastalStorm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Compare source-specific station labels, dates, vertical references and displayed precision. Regional county flood reports do not establish affected building count, insured loss or payments. No third-party images redistributed.

## NWS Wakefield October 12, 2025 coastal flooding summary

**Candidate ID:** `us.noaa.nws.akq.coastal-flooding.20251012`  
**Provider:** NOAA National Weather Service Wakefield  
**Categories:** `physical`, `event`, `coastal_water_level`, `reported_damage`  
**Spatial scope:** Lower Chesapeake Bay and Virginia/North Carolina coastal region  
**Temporal scope:** October 12, 2025 regional report, revision time may differ  
**Resolution / granularity:** Local coastal flooding narrative, wind observations and provisional water-level context  
**Potential roles:** `event_impact_context`, `local_water_level_validation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/akq/Oct122025_CoastalFlooding>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Unofficial crest without an explicit vertical datum must be retained as a separate reported role, not compared as common-datum height. Adjacent regional reports are not independent event counts or insured losses. No third-party images redistributed.

## US Census PEP CO-EST2024-HU county housing unit estimates

**Candidate ID:** `us.census.pep.co-est2024-hu`  
**Provider:** US Census Bureau  
**Categories:** `exposure`, `housing`, `building_stock`, `united_states`  
**Spatial scope:** US national county-equivalent reporting areas  
**Temporal scope:** April 2020 base and annual July 1 estimates through 2024; release May 2025  
**Resolution / granularity:** Annual estimated housing units by exact source county name; matching edition Gazetteer links geographic identifiers  
**Potential roles:** `county_housing_stock_context`, `temporal_exposure_validation`, `portfolio_constraint`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www2.census.gov/programs-surveys/popest/tables/2020-2024/housing/totals/CO-EST2024-HU.xlsx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Use the matching official Gazetteer county and state roles. Revision across editions is not annual change; county stock is not affected buildings, policy count or insured TIV. No raw data or model admission.

## US Census PEP CO-EST2025-HU county housing unit estimates

**Candidate ID:** `us.census.pep.co-est2025-hu`  
**Provider:** US Census Bureau  
**Categories:** `exposure`, `housing`, `building_stock`, `united_states`  
**Spatial scope:** US national county-equivalent reporting areas  
**Temporal scope:** April 2020 base and annual July 1 estimates through 2025; release May 2026  
**Resolution / granularity:** Annual estimated housing units by exact source county name; matching edition Gazetteer links geographic identifiers  
**Potential roles:** `county_housing_stock_context`, `temporal_exposure_validation`, `portfolio_constraint`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www2.census.gov/programs-surveys/popest/tables/2020-2025/housing/totals/CO-EST2025-HU.xlsx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Use the matching official Gazetteer county and state roles. Revision across editions is not annual change; county stock is not affected buildings, policy count or insured TIV. No raw data or model admission.

## Key Insurance Company Limited audited 2025 financial statements

**Candidate ID:** `jm.key-insurance.audited-financial-statements.2025`  
**Provider:** Key Insurance Company Limited  
**Categories:** `insurance`, `reinsurance`, `claims`, `financial`, `jamaica`  
**Spatial scope:** Issuer reporting operations in Jamaica; not policy-level geography  
**Temporal scope:** FY ended 31 December 2025, 2024 comparative; Hurricane Melissa disclosure at FY2025 close  
**Resolution / granularity:** Published per-risk class policy limits and maximum net retentions, separate one-loss net exposure figures, named significant reinsurers and ratings, annual line recoveries and IFRS 17 segment values  
**Potential roles:** `reported_issuer_event_liability`, `portfolio_retention_constraint`, `significant_reinsurer_role_discovery`, `annual_financial_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://keyinsurancejm.com/financial_report/Key_Insurance_Company_Limited_2025_Financial_Statements_Final.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The event-specific liability estimate includes IBNR; annual reinsurance recoveries and named significant reinsurers are not event-level ceded allocation or actual payments. Per-risk retention and net exposure per loss are not catastrophe treaty attachment. Rights and reuse review remain source-scoped; no raw report or model admission.

## Planning Institute of Jamaica assessment of Hurricane Melissa effects and impacts

**Candidate ID:** `pioj.jamaica.melissa.dala`  
**Provider:** Planning Institute of Jamaica  
**Categories:** `event`, `economic`, `damage`, `jamaica`  
**Spatial scope:** Jamaica national and reported sector/parish assessment contexts  
**Temporal scope:** Hurricane Melissa October 2025; preserve publication and assessment dates separately  
**Resolution / granularity:** Published sector damage, economic losses and additional costs; ownership and sector tables, separate modeled and financing context  
**Potential roles:** `reported_economic_damage_estimate`, `sector_and_ownership_context`, `post_event_assessment`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.pioj.gov.jm/product/assessment-of-the-effects-and-impacts-of-hurricane-melissa-in-jamaica/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Sector and ownership tables may describe the same aggregate from different perspectives. Do not sum repeated roles, mix direct damage and interruption measures, treat reported commitments as cash or infer an insurer-specific loss denominator. No raw document or model admission.

## Public Safety Canada wildfire season updates, 2025 and 2026

**Candidate ID:** `ca.public-safety.wildfire-season-updates.2025-2026`  
**Provider:** Public Safety Canada, Government of Canada  
**Categories:** `physical`, `event`, `wildfire`, `canada`  
**Spatial scope:** Canada national seasonal reporting; selected reported regional context  
**Temporal scope:** 2025-10-30 and 2026-06-11, 2026-07-09, 2026-08-18, 2026-10-15 dated releases; June observation day differs from publication  
**Resolution / granularity:** Dated cumulative report snapshots of fire counts, area burned, active status, evacuation and separately reported prior-year comparatives; exact, rounded and lower-bound values distinct  
**Potential roles:** `wildfire_season_report_context`, `source_vintage_comparison`, `historical_coverage_diagnostic`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.canada.ca/en/public-safety-canada/news/2026/10/government-of-canada-provides-an-update-the-2026-wildfire-season--october-update.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Companion originals: https://www.canada.ca/en/public-safety-canada/news/2025/10/government-of-canada-provides-update-on-2025-wildfires-as-support-continues.html ; https://www.canada.ca/en/public-safety-canada/news/2026/06/the-government-of-canada-provides-an-update-regarding-the-2026-wildfire-season--june-update.html ; https://www.canada.ca/en/public-safety-canada/news/2026/07/the-government-of-canada-provides-an-update-regarding-the-2026-wildfire-season--july-update.html ; https://www.canada.ca/en/public-safety-canada/news/2026/08/the-government-of-canada-provides-an-update-regarding-the-2026-wildfire-season--august-update.html . Do not add cumulative vintages or treat seasonal totals as unique fire IDs, event damages, or final annual values. Canada.ca terms permit qualified noncommercial use with attribution, not blanket commercial redistribution: https://www.canada.ca/en/transparency/terms.html . No raw data or model admission.

## Sagicor Group Jamaica FY2025 audited financial statements

**Candidate ID:** `jm.sagicor-group-jamaica.audited-financial-statements.2025`  
**Provider:** Sagicor Group Jamaica Limited  
**Categories:** `insurance`, `reinsurance`, `financial`, `jamaica`  
**Spatial scope:** Jamaica group reporting, not risk location  
**Temporal scope:** FY2025 and FY2024 comparatives  
**Resolution / granularity:** Statement reserve and reinsurance estimate for named Melissa; annual property and casualty insurance service roles  
**Potential roles:** `reported_event_claim_reserve`, `reported_reinsurance_recovery_estimate`, `annual_portfolio_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sagicor.com/en-jm/about-sagicor-new/investor-relations/financials>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public original PDF viewer https://cdn.financialreports.eu/financialreports/media/filings/135949/2026/RNS/135949_rns_2026-03-03_dbc4df54-8d87-43e1-ac64-392db90f8d09.pdf ; direct issuer bytes not verified. Difference between reserves and recoveries is not actual paid cash or treaty allocation. No raw data, broad commercial rights or model admission.

## Sagicor Group Jamaica 9M2026 unaudited report

**Candidate ID:** `jm.sagicor-group-jamaica.unaudited-report.2026-q3`  
**Provider:** Sagicor Group Jamaica Limited  
**Categories:** `insurance`, `reinsurance`, `financial`, `jamaica`  
**Spatial scope:** Jamaica group short-term insurance reporting  
**Temporal scope:** Nine months ended 30 September 2026 and 2025 comparative  
**Resolution / granularity:** Continuing named claim context, short-term insurance service and net expense roles  
**Potential roles:** `event_development_context`, `interim_portfolio_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://cdn.jamstockex.com/pd/2026/11/Sagicor-Group-Jamaica-Limited-SJ-Unaudited-Report-to-Stockholders-for-the-Third-Quarter-Ended-September-30-2026.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** All-business interim expense change is not a quantified event revision; annual and interim periods are not additive. No raw data, broad commercial rights or model admission.

## GraceKennedy Financial Group FY2025 audited financial statements

**Candidate ID:** `jm.gracekennedy-financial-group.audited-financial-statements.2025`  
**Provider:** GraceKennedy Financial Group Limited  
**Categories:** `insurance`, `reinsurance`, `financial`, `ownership`, `jamaica`  
**Spatial scope:** Consolidated group with regional subsidiaries  
**Temporal scope:** FY2025; FY2024 comparatives; accident-year roles 2016 and prior through 2025  
**Resolution / granularity:** Reported subsidiary ownership, per-policy retention range, annual recovery by line, net accident-year claim development, capital ratio  
**Potential roles:** `consolidation_nonadditivity`, `annual_recognised_recoveries`, `claims_development`, `capital_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://gracekennedyfinancialgroup.com/wp-content/uploads/2026/04/GKFG-Financial-Statements_Final_2025.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Consolidated and solo carrier reports must not be summed; source arithmetic discrepancies and dashes preserved, annual recoveries not event-level cash. No raw data, broad commercial rights or model admission.

## Guardian Holdings FY2025 summary consolidated financial statements

**Candidate ID:** `tt.guardian-holdings.fy2025.summary-consolidated-financial-statements`  
**Provider:** Guardian Holdings Limited  
**Categories:** `insurance`, `reinsurance`, `financial`, `event`  
**Spatial scope:** Consolidated Caribbean insurance group  
**Temporal scope:** FY2025 summary published February 2026  
**Resolution / granularity:** Chairman reported named-event gross claims, recovery and reinstatement context; fiscal-year change  
**Potential roles:** `reported_event_gross_claims`, `reported_reinsurance_recovery`, `reported_reinstatement`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://cdn.financialreports.eu/financialreports/media/filings/135890/2026/RNS/135890_rns_2026-02-27_9c326f62-c3e6-45f6-93ba-3551ecec6bed.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public viewer copy, issuer byte equality not established; scanned chairman page requires OCR, report recovery is not bank-verified cash or specific layers. No raw data, broad commercial rights or model admission.

## Guardian Holdings FY2025 audited consolidated financial statements

**Candidate ID:** `tt.guardian-holdings.fy2025.audited-consolidated-financial-statements`  
**Provider:** Guardian Holdings Limited  
**Categories:** `insurance`, `reinsurance`, `financial`  
**Spatial scope:** Consolidated group and reported Caribbean geographical liability roles  
**Temporal scope:** FY2025 and FY2024  
**Resolution / granularity:** Net property insurance contract liability split by geography and business/residential; original accounting figures  
**Potential roles:** `reported_net_property_liabilities`, `original_financial_reporting_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://cdn.financialreports.eu/financialreports/media/filings/135890/2026/RNS/135890_rns_2026-05-07_52e3bb47-f183-4333-9bd2-6768a9e18f48.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public viewer copy, issuer byte equality not established. Net contract liabilities are not insured exposure or event-specific losses. No raw data, broad commercial rights or model admission.

## Guardian Holdings audited nine-month September 2026 financial statements

**Candidate ID:** `tt.guardian-holdings.fy2026-09-30.audited-consolidated-financial-statements`  
**Provider:** Guardian Holdings Limited  
**Categories:** `insurance`, `reinsurance`, `financial`  
**Spatial scope:** Consolidated group and reported Caribbean geographical liability roles  
**Temporal scope:** Nine months ended 30 September 2026; restated prior year  
**Resolution / granularity:** Audited net property liability geography; separate accounting restatement reasons and comparative amounts  
**Potential roles:** `reported_net_property_liabilities`, `restatement_context`, `fiscal_close`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://cdn.jamstockex.com/pd/2026/11/GHL-Audited-Consolidated-Financial-Statements-30-September-2026.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** September is changed fiscal year-end, not December calendar close. Life and health accounting corrections are not event-specific loss revisions. No raw data, broad commercial rights or model admission.

## North Carolina Coastal Property Insurance Pool named storm loss statements

**Candidate ID:** `us.nc.nciua.cpip.named-storm-losses.2025`  
**Provider:** North Carolina Insurance Underwriting Association  
**Categories:** `insurance`, `event`, `claims`, `financial`  
**Spatial scope:** North Carolina Coastal Property Insurance Pool issuer scope  
**Temporal scope:** September and December 2025 reporting dates; named storm CAT2568 Erin  
**Resolution / granularity:** Exhibit 6 policy-year, business and coverage-group loss paid/outstanding and allocated expense roles  
**Potential roles:** `named_pool_loss_vintage`, `reported_cumulative_claims_paid`, `reported_claim_expenses`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://portal.ncjua-nciua.org/ResourceLibrary/Download/997>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** September edition https://specialportal.ncjua-nciua.org/ResourceLibrary/Download/990 ; paid reporting is not bank settlement, market-wide loss or ceded allocation. No raw data, broad commercial rights or model admission.

## NWS Newport/Morehead City Hurricane Erin post-tropical report

**Candidate ID:** `us.noaa.nws.mhx.hurricane-erin.post-tropical-report.2025`  
**Provider:** NOAA National Weather Service  
**Categories:** `physical`, `event`, `storm_surge`  
**Spatial scope:** Newport/Morehead City North Carolina reporting region  
**Temporal scope:** August 18–22 2025 reported local event window  
**Resolution / granularity:** Named point tide-gage observations in feet above MHHW; wind, gust and narrative context  
**Potential roles:** `local_gage_context`, `named_event_window`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/media/mhx/TropicalEventSummary/PSHMHX_2025AL05_Erin_Summary.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Point observations may not sample the peak. Named station and datum alone do not verify site identity, same observation time or inundation depth. No raw data, broad commercial rights or model admission.

## ECCC regional annual forest fire indicators 1990–2025

**Candidate ID:** `ca.eccc.forest-disturbances.regional-fire-indicators.1990-2025`  
**Provider:** Environment and Climate Change Canada / Natural Resources Canada  
**Categories:** `physical`, `event`, `wildfire`, `canada`  
**Spatial scope:** Six source-defined Canadian regions plus national total; Nunavut excluded  
**Temporal scope:** 1990–2025, 2026 indicator edition  
**Resolution / granularity:** Annual geographic count and square-kilometre area measures with separate reported totals  
**Potential roles:** `annual_forest_fire_count`, `annual_burned_area`, `historical_region_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.canada.ca/en/environment-climate-change/services/environmental-indicators/forest-management-disturbances.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Linked CSV count https://www.canada.ca/content/dam/eccc/documents/csv/cesindicators/sustainability-timber-harvest/2026/2-number-forest-fires.csv ; area https://www.canada.ca/content/dam/eccc/documents/csv/cesindicators/sustainability-timber-harvest/2026/3-area-burned.csv . Seasonal response snapshot is different scope/vintage; no event identity or final 2026 data. No raw data, broad commercial rights or model admission.

## North Carolina Executive Order 41 and 2026 coastal storm context

**Candidate ID:** `us.nc.governor.coastal-storm-emergency-order41.2026`  
**Provider:** North Carolina Office of the Governor  
**Categories:** `physical`, `event`, `economic`, `exposure`  
**Spatial scope:** Dare and Hyde administrative emergency area; specific highway damage locations  
**Temporal scope:** September 24 and October 16 2026; October22 order  
**Resolution / granularity:** Separate storm damage descriptions, highway and ferry disruption, emergency area and aid request  
**Potential roles:** `named_county_event_context`, `infrastructure_damage_context`, `public_aid_request`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://governor.nc.gov/executive-order-no-41-declaration-state-emergency>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Companion report https://governor.nc.gov/news/press-releases/2026/10/22/governor-stein-issues-state-emergency-nc-12-following-back-back-coastal-storms ; emergency area not damage footprint, aid requested not awarded or paid. No raw data, broad commercial rights or model admission.

## US Census Building Permits Survey county data

**Candidate ID:** `us.census.bps.county`  
**Provider:** US Census Bureau  
**Categories:** `economic`, `exposure`, `building_permits`, `construction`  
**Spatial scope:** US county reporting geography; monthly and annual geographic reporting universes differ  
**Temporal scope:** Historical monthly, year-to-date and annual source editions; 2025 annual and 2026 November released  
**Resolution / granularity:** County FIPS, structure type, buildings, dwelling units and permit valuation; estimated and reported-only separate  
**Potential roles:** `permit_authorization_flow`, `source_vintage_revisions`, `county_exposure_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.census.gov/construction/bps/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official download directory https://www2.census.gov/econ/bps/County/ and documentation https://www2.census.gov/econ/bps/Documentation/cntyasc.pdf . Permit issuance is not completion, replacement value, insured value or actual event damage. YTD vintages may include earlier period revisions. No raw data or model admission.

## CCRIF Panama 2026 final earthquake briefings and policy trigger outcomes

**Candidate ID:** `ccrif.panama.earthquake-final-briefings.2026-nontrigger`  
**Provider:** CCRIF SPC  
**Categories:** `physical`, `event`, `insurance`, `earthquake`, `parametric`  
**Spatial scope:** Panama source-defined government risk outcomes; not all insurers or economic exposure  
**Temporal scope:** 27 and 31 October, 2 and 3 December 2026 final briefings  
**Resolution / granularity:** Event-specific modeled PGA, source USGS event reference, reported primary and ADC outcomes; explicit unknown retained  
**Potential roles:** `explicit_no_payout_due`, `modeled_loss_attachment_context`, `event_reference_revision`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/publications/hazardeventreports>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Final event reports: https://www.ccrif.org/publications/hazard-event-report/final-event-briefing-earthquake-panama-october-27-2026 ; https://www.ccrif.org/publications/hazard-event-report/final-event-briefing-earthquake-panama-october-31-2026 ; https://www.ccrif.org/publications/hazard-event-report/final-event-briefing-earthquake-panama-december-2-2026 ; https://www.ccrif.org/publications/hazard-event-report/final-event-briefing-earthquake-panama-december-3-2026 . Source-reported no-payout is not actual zero economic loss or proof of cash transfer. No raw data, broad rights or model admission.

## CA Seguros 2026 Portugal storm claims response

**Candidate ID:** `pt.ca-seguros.kristin.claim-response.2026`  
**Provider:** CA Seguros  
**Categories:** `event`, `insurance`, `claims`, `windstorm`  
**Spatial scope:** Portuguese carrier reporting scope; housing, commercial and motor response  
**Temporal scope:** January 2026 storm cluster response and separate Kristin-specific update; publication date not explicit on the latter original  
**Resolution / granularity:** Reported claims-handling status and closure share by product; denominators and amounts not disclosed in the cited update  
**Potential roles:** `carrier_claim_response_context`, `product_specific_claim_closure_share`, `reported_storm_cluster_scope`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ca-seguros.pt/imprensa/comunicados-de-imprensa/press-ca-seguros-ja-regularizou-67-dos-sinistros-causados-pela-tempestade-kristin-e-reforca-resposta-de-proximidade-aos-clientes/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Companion 29 January source: https://www.ca-seguros.pt/imprensa/comunicados-de-imprensa/press-ca-seguros-ativa-plano-especial-de-resposta-apos-passagem-das-tempestades-ingrid-joseph-e-kristin/ . Distinguish named Kristin from the broader storm cluster. Closure share is neither event loss nor actual cash. No original redistribution or model admission.

## MAPFRE Portugal Kristin exceptional motor glass coverage and home support

**Candidate ID:** `pt.mapfre.kristin.motor-exception.2026`  
**Provider:** MAPFRE Portugal  
**Categories:** `event`, `insurance`, `contract`, `windstorm`  
**Spatial scope:** Portugal report and named districts for home assistance  
**Temporal scope:** 28–29 January 2026 claims dates; 10 February carrier update  
**Resolution / granularity:** Insurer-reported exceptional product coverage scope; no per-policy contract or settlement evidence  
**Potential roles:** `reported_product_exception`, `event_claim_response_context`, `geographic_support_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.mapfre.pt/particulares/noticias/atualidade/ceo-da-mapfre-portugal-ao-lado-dos-clientes-em-leiria/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Named storm context; exceptional isolated motor glass response and home support are different product roles. Group financial releases are period-wide, not individual event loss. No original redistribution, contract admission or model admission.

## CCRIF 2026 excess rainfall CARE final event briefings

**Candidate ID:** `ccrif.xsr.care.final-briefings.2026`  
**Provider:** CCRIF SPC  
**Categories:** `physical`, `event`, `insurance`, `flood`, `parametric`  
**Spatial scope:** Guatemala, Turks and Caicos, Jamaica and The Bahamas; source-defined policy geography  
**Temporal scope:** September–November 2026 event windows; October–December final reports  
**Resolution / granularity:** CARE event reference, rainfall-model input membership and separately reported main and endorsement outcomes  
**Potential roles:** `rainfall_model_context`, `primary_trigger_outcome`, `wet_season_endorsement_outcome`, `local_event_endorsement_outcome`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/publications/hazardeventreports>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official PDF directory https://www.ccrif.org/sites/default/files/publications/eventreports/ ; separate report dates and filename dates. The primary policy and endorsements are different source roles. A due amount is not actual received cash, and an omitted endorsement outcome is unknown. No original redistribution or model admission. Guatemala September 24–26 and October 4–7 reports: https://www.ccrif.org/sites/default/files/publications/eventreports/20261005_CCRIF_XSR_EventBriefing_GTM_CARE_24-26Sep_Final.pdf ; https://www.ccrif.org/sites/default/files/publications/eventreports/20261016_CCRIF_XSR_EventBriefing_GTM_CARE_4-7Oct_Final.pdf . Cited authority reports are separate from modeled trigger outcomes.

## CCRIF CWUIC final utility rainfall briefings 2025–26

**Candidate ID:** `ccrif.cwuic.xsr.final-briefings.2025-2026`  
**Provider:** CCRIF SPC  
**Categories:** `excess_rainfall`, `parametric_insurance`, `water_utility`, `infrastructure`, `event`  
**Spatial scope:** Jamaica, St Kitts and Nevis, Montserrat, St Vincent and the Grenadines; distinct utility beneficiaries  
**Temporal scope:** October 2025 and October–November 2026 events; source report dates retained  
**Resolution / granularity:** Utility CARE reference, modeled attachment, separate due and reported operational roles  
**Potential roles:** `utility_risk_transfer_due`, `model_ril_input_membership`, `reported_water_service_impacts`, `catalogue_scope_gap`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/publications/hazardeventreports>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Final event report family, e.g. https://www.ccrif.org/publications/hazard-event-report/final-event-briefing-excess-rainfall-cwuic-xsr-component-saint . Separate utility policy scope from sovereign policy and reported payment catalogue; due is not cash or actual economic loss. No raw redistribution or model admission.

## PAHO/WHO VCT October 2026 health impact situation reports

**Candidate ID:** `paho.who.elnino.sitrep.vct.2026`  
**Provider:** PAHO/WHO  
**Categories:** `excess_rainfall`, `flood`, `health_facilities`, `infrastructure`  
**Spatial scope:** Saint Vincent and the Grenadines; reported affected health facilities  
**Temporal scope:** October 2026 tropical wave, October and November information cuts  
**Resolution / granularity:** National report, named health facilities, cited primary or secondary reports  
**Potential roles:** `reported_health_facility_impacts`, `source_dependent_revisions`, `utility_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.paho.org/sites/default/files/2026/12/report-2-monitoring-elnino-16oct2026.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Later situation report https://www.paho.org/sites/default/files/2026/12/report-3-monitoring-elnino-18nov2026.pdf cites the earlier edition; repeated reports not independent or additive. No facility-value or claims inference.

## Guatemala CONRED rainfall saturation and incident bulletin 326-2026

**Candidate ID:** `gt.conred.rainfall.bulletins.2026`  
**Provider:** CONRED / INSIVUMEH  
**Categories:** `rainfall`, `flood`, `disaster_incidents`, `infrastructure`  
**Spatial scope:** Guatemala national and department sectors  
**Temporal scope:** October 6 2026 national current cumulative; start unspecified  
**Resolution / granularity:** Published aggregate incident counts and sector soil-saturation context  
**Potential roles:** `reported_disaster_impacts`, `rainfall_context`, `event_source_corroboration`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://conred.gob.gt/lluvias-generan-saturacion-de-suelo-en-varios-departamentos/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official bulletin cited by the CCRIF October 2026 Guatemala CARE briefing; current national cumulative totals are not local event-specific loss or insured counts. No source reuse or model admission asserted.

## Guatemala AGN CONRED rainfall 24h and rainy-season report October 2026

**Candidate ID:** `gt.agn.conred.rainy-season.2026`  
**Provider:** Agencia Guatemalteca de Noticias / CONRED  
**Categories:** `rainfall`, `flood`, `disaster_incidents`, `infrastructure`  
**Spatial scope:** Guatemala national and department roles  
**Temporal scope:** October 4 2026 preceding 24 hours and April 19–October 4 season  
**Resolution / granularity:** Published aggregate incident categories, impact counts and reported geography  
**Potential roles:** `reported_disaster_impacts`, `rainfall_context`, `event_source_corroboration`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://agn.gt/sistema-conred-mantiene-atencion-ante-emergencias-por-lluvias/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official government news agency cites CONRED and is itself cited by CCRIF October Guatemala briefing. Keep period and reporting scope, do not interpret as independent event count or aggregate money loss.

## CCRIF Tropical Cyclone Cristina final briefing 2026

**Candidate ID:** `ccrif.tc.cristina.2026.final-briefing`  
**Provider:** CCRIF SPC  
**Categories:** `tropical_cyclone`, `parametric_insurance`, `modeled_loss`, `risk_transfer`  
**Spatial scope:** Nicaragua and Honduras policy contexts  
**Temporal scope:** June 2026 final event briefing  
**Resolution / granularity:** Modeled loss/attachment context, main and endorsement trigger roles  
**Potential roles:** `parametric_trigger_context`, `named_storm_source_reference`, `payout_due_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/sites/default/files/publications/eventreports/20260611_CCRIF_FinalEventBriefing_TC-Cristina_HND-NIC-Final.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Distinct policy-country and endorsement roles; modeled loss below attachment can coexist with real damage. Source storm identifier can support context to best-track reports without treating coordinate/time offsets as exact matches. No actual cash, contract allocation or model admission.

## CCRIF Tropical Cyclone Imelda Bahamas final briefing 2025

**Candidate ID:** `ccrif.tc.imelda.2025.final-briefing`  
**Provider:** CCRIF SPC  
**Categories:** `tropical_cyclone`, `parametric_insurance`, `modeled_loss`, `risk_transfer`  
**Spatial scope:** Bahamas Northwest, Central and South East policy regions  
**Temporal scope:** September 2025 event, November 11 2025 printed final briefing  
**Resolution / granularity:** Three named policy-region loss and triggering roles; main payout due and separately reported endorsement scope  
**Potential roles:** `parametric_trigger_context`, `reported_payout_context`, `explicit_track_reference`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/sites/default/files/publications/eventreports/20251111_CCRIF_FinalEventBriefing_TC-Imelda_BHS-Final.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public final report with explicit tropical cyclone track reference. Compare separate regional due amounts to subsequent public payout catalogue rows without adding repeated figures or treating them as bank settlement records. Missing endorsement/other policy quantities remain unknown.

## CCRIF Belize Water Services final event briefings 2024–26

**Candidate ID:** `ccrif.cwuic.belize.final-briefings.2024-2026`  
**Provider:** CCRIF SPC  
**Categories:** `excess_rainfall`, `parametric_insurance`, `water_utility`, `event`  
**Spatial scope:** Belize utility service scope  
**Temporal scope:** October and November 2024 and June 2026; 2025 unverified  
**Resolution / granularity:** Distinct CARE source roles, XSR model version, rainfall model input membership, component trigger and reported operational impacts  
**Potential roles:** `utility_risk_transfer_due`, `model_ril_input_membership`, `source_conflict`, `reported_impacts`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ccrif.org/publications/hazardeventreports>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Compare CCRIF official final reports for Nadine, Sara, June 2026 Belize Water Services. Source model versions and distinct CARE windows must be preserved. Reported utility impacts do not establish loss amount, actual cash or contract continuity.

## UNOSAT Sagaing earthquake comprehensive preliminary satellite damage assessment 2025

**Candidate ID:** `unosat.myanmar.sagaing-earthquake.2025.comprehensive-damage.4141`  
**Provider:** UNITAR UNOSAT  
**Categories:** `earthquake`, `damage`, `remote_sensing`, `physical`  
**Spatial scope:** Seven selected Myanmar regions and assessed districts  
**Temporal scope:** March–April 2025 imagery; comprehensive report published June 13 2025  
**Resolution / granularity:** Source region and district hierarchy, potential vs damaged/destroyed structures, transport roles and assessed area  
**Potential roles:** `satellite_damage_count`, `damage_category_and_scope`, `assessment_area`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://unosat.org/products/4141>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Preliminary satellite photo-interpretation jointly using UNOSAT, Copernicus EMS and SERTIT. Distinguish assessed districts from whole regions, and potential damage from observed categories. Numeric transport totals may not partition; not field-validated monetary loss or stock denominator.

## UNOSAT Mandalay and Sagaing districts April 3 2025 satellite damage map

**Candidate ID:** `unosat.myanmar.mandalay-sagaing.damage.4098`  
**Provider:** UNITAR UNOSAT  
**Categories:** `earthquake`, `damage`, `remote_sensing`, `physical`  
**Spatial scope:** Mandalay and Sagaing district map extent; nested city extent  
**Temporal scope:** Imagery through April 3 2025, published April 10  
**Resolution / granularity:** Preliminary aggregated counts of damaged/destroyed and potentially damaged structures in distinct extents  
**Potential roles:** `satellite_damage_count`, `damage_category_and_scope`, `assessment_area`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://unosat.org/products/4098>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Source referenced by later comprehensive assessment product 4141. Map area and later district boundaries are distinct; never sum repeated roles or interpret changes as physical event increments. Original imagery and redistribution rights need separate review.

## Bank of Jamaica Financial Stability Report FY2025

**Candidate ID:** `jm.boj.financial-stability-report.2025`  
**Provider:** Bank of Jamaica  
**Categories:** `insurance`, `reinsurance`, `financial`, `event_loss`  
**Spatial scope:** Jamaican general-insurance sector  
**Temporal scope:** 2025 financial stability report, year-end claims settlement context  
**Resolution / granularity:** Preliminary market expected insurable loss and expected reinsurance recovery, reported payment/inflow scope and insurer concentration  
**Potential roles:** `reported_claim_payments`, `reinsurance_inflow`, `expected_loss_and_recovery`, `market_concentration`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://boj.org.jm/wp-content/uploads/2026/03/Financial-Stability-Report-2025.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official report cites FSC preliminary Hurricane Melissa assessment and PIOJ physical damage estimate. Expected insurer losses and recoveries differ from reported payments and inflows. No individual insurer membership, bank cash or contract identities inferred.

## Jamaica FSC general-insurance quarterly reviews December 2025 and June 2026

**Candidate ID:** `jm.fsc.general-insurance-quarterly-review.2025-2026`  
**Provider:** Financial Services Commission Jamaica  
**Categories:** `insurance`, `reinsurance`, `financial`, `event_loss`  
**Spatial scope:** Jamaican general insurance market aggregate  
**Temporal scope:** December 2025 and June 2026 reporting editions with overlapping quarterly observations  
**Resolution / granularity:** Sector aggregate balance-sheet stock and YTD income measures, reinsurance held asset context, comparative revisions  
**Potential roles:** `market_balance_stock`, `ytd_income_flow`, `reporting_edition_difference`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.fscjamaica.org/category/industry-data/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Published FSC quarterly review PDFs, December 2025 https://www.fscjamaica.org/wp-content/uploads/2026/03/Insurance-Sector-Review-December-2025.pdf and June 2026 https://www.fscjamaica.org/wp-content/uploads/2026/09/Insurance-Sector-Review-June-2026-Final.pdf . Retain separate edition, period and accounting basis; balance revisions or held-asset increases are not actual event cash.

## Copernicus EMS Rapid Mapping EMSR798 Myanmar earthquake 2025

**Candidate ID:** `ec.jrc.cems.emsr798.myanmar.2025`  
**Provider:** European Commission Copernicus EMS  
**Categories:** `earthquake`, `event`, `remote_sensing`, `damage`  
**Spatial scope:** Myanmar selected areas of interest  
**Temporal scope:** March 2025 activation, product-specific assessment and revision dates  
**Resolution / granularity:** Activation metadata, AOI/product statistics and linked category-specific point-vector products  
**Potential roles:** `event_scope_context`, `satellite_damage_count`, `assessment_area`, `spatial_damage_observation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR798>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Activation timestamps are not canonical earthquake origin times. Product and AOI revisions, observation dates and selected mapped points are distinct. Ground survey, building denominator, damage rate and money are not implied.

## Copernicus EMS Rapid Mapping EMSR847 Hurricane Melissa 2025

**Candidate ID:** `ec.jrc.cems.emsr847.melissa.2025`  
**Provider:** European Commission Copernicus EMS  
**Categories:** `tropical_cyclone`, `event`, `remote_sensing`, `damage`  
**Spatial scope:** Selected Caribbean areas of interest, including Jamaica  
**Temporal scope:** October 2025 activation and later initial/monitoring product revisions  
**Resolution / granularity:** Activation metadata, AOI/product statistics and linked category-specific point-vector products  
**Potential roles:** `event_scope_context`, `satellite_damage_count`, `assessment_area`, `spatial_damage_observation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR847>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Initial, corrected and monitoring products may have different acquisition and delivery dates. Coordinates and categories are source observations, not identified assets or increments in physical damage. No economic, insured loss or payment inference.

## General Accident Insurance Company Jamaica FY2025 audited financial statements

**Candidate ID:** `jm.genac.audited-financial-statements.2025`  
**Provider:** General Accident Insurance Company Jamaica Limited  
**Categories:** `insurance`, `reinsurance`, `financial`, `portfolio`  
**Spatial scope:** Jamaica, Trinidad and Tobago, Barbados; company and group scopes separate  
**Temporal scope:** FY2025 and comparative FY2024  
**Resolution / granularity:** Published per-risk maximum limits and retentions by market and currency; LIC stock by class; reported underwriting sensitivities  
**Potential roles:** `per_risk_policy_limits`, `maximum_net_retention`, `lic_by_class`, `signed_sensitivity`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.genac.com/financial-annual-report/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Issuer document via public FinancialFilings viewer https://financialfilings.com/filings/general-accident-insurance-company-ja-limited/annual-report/2026/65051133/ . Document-mirror PDF checked; no byte equality assertion with direct issuer hosting. Published per-risk maxima are not catastrophe-event retention or treaty identities. Group and company nonadditive; no event-loss attribution or actual payments.

## Cincinnati Financial SEC Form 10-Q Q2 and H1 2025 catastrophe groups

**Candidate ID:** `cincinnati.sec.q22025.cat`  
**Provider:** Cincinnati Financial Corporation / SEC EDGAR  
**Categories:** `event`, `insurance`, `financial`  
**Spatial scope:** United States; insurer-defined multiregion clusters, not individual asset locations  
**Temporal scope:** Reporting period ended 2025-06-30; source-specific event date windows and filing date  
**Resolution / granularity:** Issuer-reported net incurred catastrophe groups and business-line breakdown; quarter and year-to-date presentations  
**Potential roles:** `issuer_reported_catastrophe_group`, `net_incurred_loss_by_business_line`, `reporting_vintage_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sec.gov/Archives/edgar/data/20286/000002028625000045/cinf-20250630.htm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Reporting-group dates and regions need not match a market catastrophe catalog. Later estimates can revise earlier period-group disclosures. Neither insurer loss share nor cession, contract, asset, bank-payment or canonical event identity follows from these tables. Original rights, redistribution and model admission separately reviewed.

## Cincinnati Financial SEC Form 10-Q Q3 and YTD 2025 catastrophe groups

**Candidate ID:** `cincinnati.sec.q32025.cat`  
**Provider:** Cincinnati Financial Corporation / SEC EDGAR  
**Categories:** `event`, `insurance`, `financial`  
**Spatial scope:** United States; insurer-defined multiregion clusters, not individual asset locations  
**Temporal scope:** Reporting period ended 2025-09-30; source-specific event date windows and filing date  
**Resolution / granularity:** Issuer-reported net incurred catastrophe groups and business-line breakdown; quarter and year-to-date presentations  
**Potential roles:** `issuer_reported_catastrophe_group`, `net_incurred_loss_by_business_line`, `reporting_vintage_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sec.gov/Archives/edgar/data/20286/000002028625000062/cinf-20250930.htm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Reporting-group dates and regions need not match a market catastrophe catalog. Later estimates can revise earlier period-group disclosures. Neither insurer loss share nor cession, contract, asset, bank-payment or canonical event identity follows from these tables. Original rights, redistribution and model admission separately reviewed.

## Cincinnati Financial SEC Form 10-Q Q3 and YTD 2026 catastrophe groups

**Candidate ID:** `cincinnati.sec.q32026.cat`  
**Provider:** Cincinnati Financial Corporation / SEC EDGAR  
**Categories:** `event`, `insurance`, `financial`  
**Spatial scope:** United States; insurer-defined multiregion clusters, not individual asset locations  
**Temporal scope:** Reporting period ended 2026-09-30; source-specific event date windows and filing date  
**Resolution / granularity:** Issuer-reported net incurred catastrophe groups and business-line breakdown; quarter and year-to-date presentations  
**Potential roles:** `issuer_reported_catastrophe_group`, `net_incurred_loss_by_business_line`, `reporting_vintage_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sec.gov/Archives/edgar/data/20286/000002028626000060/cinf-20260930.htm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Reporting-group dates and regions need not match a market catastrophe catalog. Later estimates can revise earlier period-group disclosures. Neither insurer loss share nor cession, contract, asset, bank-payment or canonical event identity follows from these tables. Original rights, redistribution and model admission separately reviewed.

## Aon Climate and Catastrophe Insight 2025 full-year event appendix

**Candidate ID:** `insurance.aon.climate-catastrophe-insight.2025`  
**Provider:** Aon  
**Categories:** `event`, `economic`, `insurance`  
**Spatial scope:** Worldwide, provider-defined regional event groups  
**Temporal scope:** Calendar 2025, published 2026 annual report vintage  
**Resolution / granularity:** Provider-defined regional catastrophe event estimates; date intervals, peril and geographic labels, CPI-adjusted economic amounts  
**Potential roles:** `industry_event_estimate_context`, `economic_loss_estimate`, `historical_event_catalog_comparison`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.aon.com/getmedia/3fd8e3d3-1e2f-4df8-89a8-d376b753b3a0/20260120-cci-2026.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Market-group economic estimates are not unique events or insured losses. Preserve the reported price basis, date interval, region, unknown fields and edition. No raw table republication, carrier allocation or inferred commercial rights.

## Aon Global Catastrophe Report Q3 2026

**Candidate ID:** `insurance.aon.global-catastrophe-report.2026-q3`  
**Provider:** Aon  
**Categories:** `event`, `economic`, `insurance`  
**Spatial scope:** Worldwide, provider-defined regional event groups  
**Temporal scope:** 2026 through Q3; interim report vintage  
**Resolution / granularity:** Published catastrophe estimates, date and geographic groups, economic loss and distinct insured fields where expressly shown  
**Potential roles:** `industry_event_estimate_context`, `economic_loss_estimate`, `historical_estimate_revision_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.aon.com/getmedia/70ceeed5-bcec-48af-ad4e-e5cc121e028e/20261026-q3-cat-report.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** H1 and Q3 estimates may describe overlapping or differently scoped groups; never sum as distinct losses. A missing insured amount is unknown. No individual insurer participation, actual payment, raw table redistribution or model admission inferred.

## World Bank Mexico 2024 catastrophe bond case study

**Candidate ID:** `worldbank.mexico.catbond.case-study.20250227`  
**Provider:** World Bank  
**Categories:** `ils`, `reinsurance`, `earthquake`, `tropical_cyclone`  
**Spatial scope:** Mexico; earthquake and Atlantic/Pacific hurricane classes  
**Temporal scope:** 2020 prior programme, 2024 issuance, report 2025-02-27  
**Resolution / granularity:** Class-level original principal and annual expected loss, attachment, exhaustion and margin statistics  
**Potential roles:** `cat_bond_class_terms`, `modeled_annual_principal_loss`, `reported_intermediary_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://thedocs.worldbank.org/en/doc/8f7222d60ec54d0b6571131b754319c1-0340012025/original/Case-Study-Mexico-2024-Cat-Bond.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Published narrative and tabular maximum attachment probabilities differ. Retain both. Original principal and expected loss rates do not establish current capacity, observed cash, aggregate trigger probabilities or legal counterparties. Prior programme payout is not the 2024 issue.

## World Bank Mexico earthquake and Atlantic hurricane CAT bond issuance release

**Candidate ID:** `worldbank.mexico.catbond.issuance.20240417`  
**Provider:** World Bank  
**Categories:** `ils`, `reinsurance`, `earthquake`, `tropical_cyclone`  
**Spatial scope:** Mexico; earthquake and Atlantic coast  
**Temporal scope:** 2024-04-17 URL/body, conflicting embedded year excerpt and later website metadata  
**Resolution / granularity:** Published issuance tranche principal, parametric peril context  
**Potential roles:** `cat_bond_issuance_principal`, `reported_intermediary_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.worldbank.org/en/news/press-release/2024/04/17/world-bank-issues-420-million-in-catastrophe-bonds-for-renewed-disaster-risk-protection-for-mexico>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Retain the inconsistent date excerpt separately from the release body and URL. Issued principal is not remaining capacity or paid cash.

## World Bank Mexico Pacific hurricane CAT bond issuance release

**Candidate ID:** `worldbank.mexico.catbond.issuance.20240515`  
**Provider:** World Bank  
**Categories:** `ils`, `reinsurance`, `tropical_cyclone`  
**Spatial scope:** Mexico; Pacific coast and cumulative programme  
**Temporal scope:** 2024-05-15 issuance release  
**Resolution / granularity:** Fourth tranche and reported cumulative programme principal and intermediary roles  
**Potential roles:** `cat_bond_issuance_principal`, `nonadditive_programme_total`, `reported_intermediary_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.worldbank.org/en/news/press-release/2024/05/15/world-bank-issues-175-million-in-catastrophe-bond-for-mexico-s-pacific-hurricane-risk>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** New Pacific tranche is included in cumulative programme principal, not additional to it. Prior Otis payout is a separate historical programme role; no individual payment or current contract authority inferred.

## World Bank GRADE Sri Lanka Cyclone Ditwah 2025

**Candidate ID:** `lk.worldbank.grade.ditwah.2025`  
**Provider:** World Bank  
**Categories:** `physical`, `event`, `exposure`, `economic`  
**Spatial scope:** Sri Lanka 25 districts; not India  
**Temporal scope:** November 2025 cyclone and modeled 2025 exposure vintage, December 2025 report  
**Resolution / granularity:** District and sector modeled replacement exposure and direct physical damage estimates  
**Potential roles:** `district_exposure`, `modeled_direct_physical_damage`, `historical_event_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://documents1.worldbank.org/curated/en/099122225074016363/pdf/P176456-152b9517-5be7-4181-9f74-687a649dd1fc.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Agricultural exposure not estimated, one printed damage cell absent and inconsistent district-name spelling preserved. Remote model-based estimates, not observed claims or asset-level loss. Sri Lanka-only report differs from multicountry estimates.

## Ceylinco Holdings FY2025 annual report: Cyclone Ditwah insurance context

**Candidate ID:** `lk.ceylinco-holdings.annual-report.2025`  
**Provider:** Ceylinco Holdings PLC  
**Categories:** `insurance`, `reinsurance`, `event`, `financial`  
**Spatial scope:** Sri Lanka; reported group and general-insurance segment roles  
**Temporal scope:** FY2025 and reporting-edition event context  
**Resolution / granularity:** Initial gross claim estimates, net profit-and-loss impact, reported premium adjustment and year-end reinsurance receivables  
**Potential roles:** `issuer_initial_gross_claim_estimate`, `issuer_net_pnl_event_context`, `reinsurance_receivable_stock`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://ceylincoholdings.com/pdf/Ceylinco-Holdings-PLC-AR-2025-Web.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** The initial claim estimates, net P&amp;L, accounting receivables and service fulfillment statements are separate measures; no actual event-specific transfer or bank cash inferred. Distinct currencies and physical versus insured loss bases must not be divided as market share.

## Co-operative Insurance Sri Lanka FY2025 annual report and Ditwah claim context

**Candidate ID:** `lk.cooperative-insurance.annual-report.2025`  
**Provider:** Co-operative Insurance Company PLC  
**Categories:** `insurance`, `reinsurance`, `event`, `financial`  
**Spatial scope:** Sri Lanka; issuer group and company financial reporting  
**Temporal scope:** FY2024–2025 comparatives; reported 2026 post-event update  
**Resolution / granularity:** Issuer financial-statement premium and cession line roles, event claim status by motor/non-motor  
**Potential roles:** `issuer_line_premium_context`, `issuer_cession_value_context`, `issuer_event_claim_status`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ci.lk/AnnualReport2025.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Event status counts, cession accounting and financial reporting have different scopes; no actual event-specific recovery or cash inferred.

## Colombia SFC earthquake 2026 primary exposure and claims report

**Candidate ID:** `co.sfc.earthquake.20260810.exposure-and-claims`  
**Provider:** Superintendencia Financiera de Colombia  
**Categories:** `event`, `exposure`, `insurance`, `reinsurance`, `financial`  
**Spatial scope:** Colombia; potentially affected areas and source-reported geographic roles  
**Temporal scope:** 10 August 2026 exposure and 21 August 2026 early claims, 4 September report  
**Resolution / granularity:** Regulator exposure and early claims aggregates  
**Potential roles:** `insured_exposure_context`, `early_claims_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.camara.gov.co/wp-content/uploads/2026/09/control_politico/respuestas/8049/Respuesta-Superfinanciera-Prop-No.-05-sep.-04-26.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public parliamentary report; distinguish exposure and claims scope, report date and event date.

## Colombia SFC earthquake exposure by geography and insurance line, annex 2

**Candidate ID:** `co.sfc.earthquake.20260810.exposure-annex`  
**Provider:** Superintendencia Financiera de Colombia  
**Categories:** `event`, `exposure`, `insurance`, `reinsurance`, `financial`  
**Spatial scope:** Colombia; potentially affected areas and source-reported geographic roles  
**Temporal scope:** 10 August 2026 exposure  
**Resolution / granularity:** Municipal and line exposure marginals, proportional ceded value  
**Potential roles:** `insured_risk_count`, `insured_value_context`, `proportional_ceded_value_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.camara.gov.co/wp-content/uploads/2026/09/control_politico/respuestas/8049/Anexo-2.-Respuesta-Superfinanciera-Prop-No.-05.xlsx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Separate geographic and line marginals cannot be added; no actual treaty retention, recovery or policy identity.

## Colombia SFC earthquake early reported claims by geography, annex 3

**Candidate ID:** `co.sfc.earthquake.20260821.claims-annex`  
**Provider:** Superintendencia Financiera de Colombia  
**Categories:** `event`, `exposure`, `insurance`, `reinsurance`, `financial`  
**Spatial scope:** Colombia; potentially affected areas and source-reported geographic roles  
**Temporal scope:** 21 August 2026 early claims  
**Resolution / granularity:** Reported claims count, case reserves, paid and objected amounts; missing fields retained  
**Potential roles:** `early_claims_context`, `reported_case_reserve_context`, `reported_known_paid_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.camara.gov.co/wp-content/uploads/2026/09/control_politico/respuestas/8049/Anexo-3.-Respuesta-Superfinanciera-Prop-No.-05.xlsx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Early claims roles are not ultimate losses, payments are incomplete source-reported values; no actual counterparty or claim identity.

## IUMI Stats Report 2026 marine insurance market aggregates

**Candidate ID:** `iumi.marine.stats-report.2026`  
**Provider:** International Union of Marine Insurance  
**Categories:** `marine`, `insurance`, `financial`, `economic`, `premiums`, `claims`, `market_statistics`  
**Spatial scope:** Worldwide, published marine insurance market regions and separate business-line marginals  
**Temporal scope:** 2025 premiums in 2026 report edition; multi-year cargo claim database aggregate context  
**Resolution / granularity:** Global total, regional and line percentage marginals, selected cumulative cargo claim database coverage aggregates  
**Potential roles:** `marine_premium_market_context`, `business_line_premium_constraints`, `cargo_claim_database_coverage_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://iumi.com/statistics/iumi-stats-report-2026/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Original public report supplies market aggregates, not insured values, individual insurer data or underlying claims data. Distinct scope and vintage; rights and model admission not reviewed.

## Buildings Department monthly digests 2025

**Candidate ID:** `hk.bd.monthly-digests.2025`  
**Provider:** Hong Kong Buildings Department  
**Categories:** `exposure`, `building`, `construction`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2025 monthly digests, distinct reporting periods  
**Resolution / granularity:** Permit and construction statistics, native report rows  
**Potential roles:** `building_permit_context`, `construction_activity_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.bd.gov.hk/en/whats-new/monthly-digests/index.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Permit and construction records are not a census of standing buildings or insured values; preserve source dates and native identifiers.

## Public housing estate profile

**Candidate ID:** `hk.ha.public-housing-estate-profile`  
**Provider:** Hong Kong Housing Authority  
**Categories:** `exposure`, `building`, `occupancy`  
**Spatial scope:** Hong Kong public rental housing estates  
**Temporal scope:** Provider release; historic validity requires explicit source dates  
**Resolution / granularity:** Estate-level profile, not individual buildings or units  
**Potential roles:** `public_housing_stock_context`, `estate_occupancy_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-housing-eslocator-eslocator/resource/8368c433-78b5-4ed9-bee8-444bcedc5b5f>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Estate scope is not individual building identity; current profiles must not be backdated.

## Hong Kong Housing Society estate profiles

**Candidate ID:** `hk.hs.rental-estate-profile`  
**Provider:** Hong Kong Housing Society  
**Categories:** `exposure`, `building`, `occupancy`  
**Spatial scope:** Hong Kong Housing Society estates  
**Temporal scope:** Provider release; historic validity requires explicit source dates  
**Resolution / granularity:** Estate-level contextual profile  
**Potential roles:** `rental_housing_stock_context`, `estate_occupancy_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hkhs-hkhs-hkhs-estates-and-projects/resource/2b54826e-5bbe-40d7-b0ec-20e12b0c5103>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** No individual building identity, asset value or insured exposure inferred.

## Building Works Tender Price Index

**Candidate ID:** `hk.archsd.building-works-tender-price-index`  
**Provider:** Hong Kong Architectural Services Department  
**Categories:** `exposure`, `economic`, `construction_cost`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Quarterly historical index; edition-specific observation and publication dates  
**Resolution / granularity:** Quarterly index series  
**Potential roles:** `construction_price_index_context`, `historical_cost_trend_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-archsd-archsddata-tpi-bw/resource/3f16f495-c252-4a81-8504-7f866388db4b>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Index is not a replacement cost per square metre, insured value or building-level valuation.

## Hong Kong Property Review annual tables

**Candidate ID:** `hk.rvd.property-review.annual-tables`  
**Provider:** Hong Kong Rating and Valuation Department  
**Categories:** `exposure`, `economic`, `building`, `property`  
**Spatial scope:** Hong Kong; territory, region and district tables  
**Temporal scope:** Annual report editions including 2015–2026; observation years differ from edition years  
**Resolution / granularity:** Published sector stock tables, dwelling counts and floor area; units distinct  
**Potential roles:** `property_stock_by_sector_context`, `regional_exposure_validation_context`, `historical_exposure_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.rvd.gov.hk/en/publications/hkpr.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Historical editions at https://www.rvd.gov.hk/en/publications/hkpr_previous.html. Geographic and sector aggregates, not individual building values or insured portfolios. Attribution and reuse conditions apply.

## Tropical Cyclones in 2025

**Candidate ID:** `hk.hko.tropical-cyclone-annual-report.2025`  
**Provider:** Hong Kong Observatory  
**Categories:** `physical`, `event`, `economic`, `insurance`  
**Spatial scope:** Hong Kong and Western North Pacific report scope  
**Temporal scope:** 2025 events; report publication and observation dates distinct  
**Resolution / granularity:** Event descriptions, warning intervals and published impact context  
**Potential roles:** `tropical_cyclone_native_event_context`, `territory_warning_context`, `reported_impact_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.hko.gov.hk/en/publica/tc/files/TC2025.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Do not equate warnings with hazard intensity footprints, estimated losses with actual claims, or local event numbers with global event identity. HKO reuse conditions apply.

## Tropical cyclone reports index

**Candidate ID:** `hk.hko.tropical-cyclone-reports-index`  
**Provider:** Hong Kong Observatory  
**Categories:** `physical`, `event`  
**Spatial scope:** Hong Kong and Western North Pacific report scope  
**Temporal scope:** Report listing by year, not guaranteed complete at capture  
**Resolution / granularity:** Individual published event reports and listing metadata  
**Potential roles:** `tropical_cyclone_report_discovery`, `event_territory_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.hko.gov.hk/en/informtc/tcReporte.htm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** A listed report is not proof of complete year coverage; retain publisher version and capture time. HKO reuse conditions apply.

## Catastrophe claims data reporting calendar

**Candidate ID:** `hk.ia.catastrophe-claims-reporting-calendar`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `event`, `insurance`, `regulatory`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Historical and prospective reporting periods; calendar edition specific  
**Resolution / granularity:** Published event-code/reporting period obligations  
**Potential roles:** `regulatory_event_code_context`, `claims_reporting_schedule_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/forms/Catastrophe_claims_data.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official reporting schedule only, not actual submitted returns, compliance, claims or payments. Copyright restrictions: public discovery metadata only.

## Hong Kong administrative district boundary (GeoJSON)

**Candidate ID:** `hk.had.district-boundary.geojson`  
**Provider:** Hong Kong Home Affairs Department  
**Categories:** `exposure`, `geography`, `administrative_boundaries`  
**Spatial scope:** Hong Kong; 18 administrative districts  
**Temporal scope:** Current provider listing updated 12/09/2026; geometry effective date not stated  
**Resolution / granularity:** One polygon role per district with native code and bilingual labels  
**Potential roles:** `point_to_district_context`, `regional_exposure_geography`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.had.gov.hk/psi/hong-kong-administrative-boundaries/hksar_18_district_boundary.json>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official portal: https://data.gov.hk/en-data/dataset/hk-had-json1-hong-kong-administrative-boundaries/resource/c3810fd6-7b47-40f8-91bc-3e5bc9618cc8. DATA.GOV.HK attribution conditions; no historic identity or insured exposure inferred.

## Hong Kong building information register

**Candidate ID:** `hk.bd.building-information-age-records`  
**Provider:** Hong Kong Buildings Department  
**Categories:** `exposure`, `building`, `building_attributes`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Provider release edition; current data not retroactive to previous years  
**Resolution / granularity:** Native building block and permit-context roles; exact feature grain retained  
**Potential roles:** `building_block_attribute_context`, `building_age_context`, `native_permit_key_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-building-information/resource/7aa743db-363f-4658-bdb7-764981eb255d>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Native block records are not necessarily unique physical buildings, individual insured objects or historic stock. Preserve editions and explicit source rights.

## Hong Kong building framework

**Candidate ID:** `hk.landsd.building-framework`  
**Provider:** Hong Kong Lands Department  
**Categories:** `exposure`, `building`, `footprints`, `geography`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Provider edition archives; preserve 2024, 2025 and 2026 editions distinctly  
**Resolution / granularity:** Native geometry and building framework source roles  
**Potential roles:** `native_building_geometry`, `historical_edition_context`, `building_location_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Separate native geographic record roles and archive editions; not additive unique assets, actual insurance coverage or asset value. Provider reuse conditions apply.

## IUMI Stats Report 2024 marine insurance market aggregates

**Candidate ID:** `iumi.marine.stats-report.2024`  
**Provider:** International Union of Marine Insurance  
**Categories:** `marine`, `insurance`, `financial`, `market_statistics`  
**Spatial scope:** Worldwide, marine market regions and separate lines  
**Temporal scope:** 2024 report edition; 2023 market observation basis  
**Resolution / granularity:** Published aggregate marine market premium and line/region marginals  
**Potential roles:** `marine_premium_market_context`, `historical_market_baseline`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://iumi.com/wp-content/uploads/2024/12/IUMI-Stats-Report-2024.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Separate report vintage from observation year; not insurer-specific portfolios, individual policies or claims.

## IUMI Stats Report 2025 marine insurance market aggregates

**Candidate ID:** `iumi.marine.stats-report.2025`  
**Provider:** International Union of Marine Insurance  
**Categories:** `marine`, `insurance`, `financial`, `market_statistics`  
**Spatial scope:** Worldwide, marine market regions and separate lines  
**Temporal scope:** 2025 report edition; 2024 market observation basis; multiple document versions  
**Resolution / granularity:** Published aggregate marine market premium and separate line/region marginals  
**Potential roles:** `marine_premium_market_context`, `historical_market_baseline`, `edition_comparison_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://iumi.com/wp-content/uploads/2025/11/IUMI-Stats-Report-2025.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Later provider version https://iumi.com/wp-content/uploads/2026/02/IUMI-Stats-Report-2025-2.pdf. Retain version differences and reporting scope; do not merge conflicting values or infer individual portfolios.

## HNB Assurance annual report 2025

**Candidate ID:** `lk.hnb-assurance.annual-report.2025`  
**Provider:** HNB Assurance PLC (Colombo Stock Exchange filing)  
**Categories:** `insurance`, `economic`, `financial`, `catastrophe`  
**Spatial scope:** Sri Lanka; reporting issuer and stated reporting scope  
**Temporal scope:** FY2025 annual filing, distinct fiscal and publication dates  
**Resolution / granularity:** Published annual issuer and segment/context disclosure  
**Potential roles:** `issuer_financial_context`, `event_loss_disclosure_context`, `line_level_ceded_premium_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://cdn.cse.lk/cmt/upload_report_file/375_1772810056519.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Issuer reporting scope only; no inference of specific policy, actual signed reinsurance shares or payment cash flows.

## NWS Tallahassee Isaias Eastpoint tornado survey

**Candidate ID:** `noaa.nws.tae.isaias2026.tornado-survey`  
**Provider:** NOAA National Weather Service Tallahassee  
**Categories:** `event`, `physical`, `tornado`, `survey`  
**Spatial scope:** Florida, USA; local storm survey  
**Temporal scope:** October 2026 survey edition  
**Resolution / granularity:** Source-reported path, rating, estimated peak wind and time context  
**Potential roles:** `tornado_survey_context`, `local_territory_event_context`, `damage_line_comparison`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.weather.gov/media/tae/TropicalEventSummary/PSHTAE_2026AL09_Isaias_Tornadoes.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Preliminary survey estimate; not a measured local intensity surface, complete event inventory, damage value or insured loss. NWS attribution and reuse conditions apply.

## Hong Kong IA reporting insurer roster 2023

**Candidate ID:** `hk.ia.reporting-insurer-list.2023`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `regulatory`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2023 statistics; names updated July 2024  
**Resolution / granularity:** Appendix 1 reporting insurer population  
**Potential roles:** `historical_insurer_reporting_scope`, `regulatory_name_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/files/Insurerlist_2023.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Includes long-term, general and composite reporting populations. Historical reporting scope, not current authorisation, legal identity, contracts or claims. Copyright restrictions: public discovery metadata only.

## Hong Kong IA reporting insurer roster 2024

**Candidate ID:** `hk.ia.reporting-insurer-list.2024`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `regulatory`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2024 statistics; financial year ends after 30 June 2024; names updated November 2025  
**Resolution / granularity:** Appendix 1 reporting insurer population  
**Potential roles:** `historical_insurer_reporting_scope`, `regulatory_name_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/files/Insurerlist_2024.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Includes general and composite reporting populations. Historical reporting scope, not current authorisation, legal identity, contracts or claims. Copyright restrictions: public discovery metadata only.

## Chile administrative CUT code reference for Ñuble, Biobío and La Araucanía

**Candidate ID:** `cl.subdere.cut-2018.three-regions`  
**Provider:** Subsecretaría de Desarrollo Regional y Administrativo (SUBDERE)  
**Categories:** `exposure`, `geography`, `regulatory`  
**Spatial scope:** Chile: Ñuble, Biobío and La Araucanía  
**Temporal scope:** CUT 2018 administrative code framework; source edition specific  
**Resolution / granularity:** Municipality, province and region code/name reference  
**Potential roles:** `administrative_geographic_context`, `reported_locality_code_mapping`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://proactiva.subdere.gov.cl/bitstream/handle/123456789/572/LIBRO%20ORIENTACIONES_PARA_GOBIERNOS_REGIONALES-SUBDERE%20UDD.pdf?sequence=1#page=92>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official handbook code table; separate legal framework at https://www.bcn.cl/leychile/navegar?i=1123248. Scoped source discovery only, not polygon geometry or event identity.

## Singapore HDB Property Information

**Candidate ID:** `sg.hdb.property-information`  
**Provider:** Housing &amp; Development Board (HDB), Singapore  
**Categories:** `exposure`, `building_attributes`  
**Spatial scope:** Singapore, HDB property records  
**Temporal scope:** Provider edition and source completion years; no inferred historical stock  
**Resolution / granularity:** Native property record, block/street and contract-town labels  
**Potential roles:** `source_dwelling_components`, `completion_year_context`, `maximum_floor_level_context`, `facility_flag_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.sg/datasets/d_17f5382f26140b1fdae0ba2ef6239d2f/view>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Singapore Open Data Licence v1.0 at https://data.gov.sg/open-data-licence. Source roles and flags are not canonical building identities, occupancy histories, insured portfolios or model admission.

## Hong Kong Housing Authority public rental housing stock

**Candidate ID:** `hk.ha.public-rental-housing-stock`  
**Provider:** Hong Kong Housing Authority  
**Categories:** `exposure`, `building_attributes`  
**Spatial scope:** Hong Kong, native district/estate/block contexts  
**Temporal scope:** Quarterly provider release; actual stock reference date must be verified independently  
**Resolution / granularity:** Published native flat-information listing by district  
**Potential roles:** `ground_up_housing_context`, `internal_floor_area_context`, `elevator_availability_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-housing-emms-emms-housing-stock>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official provider dictionary at https://data.housingauthority.gov.hk/dataset/emms/emms_housing_stock_data_dictionary.pdf. DATA.GOV.HK terms apply. No unit identifiers or raw records reproduced; not GFA, insured exposure, historical inventory or model admission.

## Hong Kong IA reporting insurer roster 2024, long-term

**Candidate ID:** `hk.ia.reporting-insurer-list.2024-long-term`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `regulatory`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Annual 2024 long-term statistics; names updated December 2025  
**Resolution / granularity:** Appendix 1 long-term and composite reporting population  
**Potential roles:** `historical_insurer_reporting_scope`, `regulatory_name_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/files/Insurerlist-2024.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Distinct from general 2024 annual reporting roster. Reporting population is not current authorisation, legal identity, policy, contract or loss. Copyright restrictions; discovery metadata only.

## Hong Kong IA reporting insurer roster 2025 fourth-quarter provisional general business

**Candidate ID:** `hk.ia.reporting-insurer-list.2025q4-general`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `regulatory`  
**Spatial scope:** Hong Kong  
**Temporal scope:** January–December 2025 provisional statistics; names updated April 2026  
**Resolution / granularity:** General and composite reporting population, including pure reinsurance classifications  
**Potential roles:** `historical_insurer_reporting_scope`, `regulatory_name_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/files/4q25gen_List_of_Insurers_Covered_in_these_Statistics.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Provisional reporting population distinct from audited annual scope; no current authorisation, legal identity, contracts or claims. Copyright restrictions; discovery metadata only.

## Hong Kong Observatory Tropical Cyclone Impact Data, 9 October 2026 edition

**Candidate ID:** `hk.hko.tropical-cyclone-impact-data.2026-10-09`  
**Provider:** Hong Kong Observatory  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong territory and meteorological station roles  
**Temporal scope:** 1988–2025 source reference years; edition 9 October 2026  
**Resolution / granularity:** Native warning passage, station meteorology, reported physical impacts and estimated monetary losses  
**Potential roles:** `tropical_cyclone_event_context`, `station_hazard`, `physical_damage_context`, `published_loss_estimate`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.hko.gov.hk/en/informtc/tc_impact.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Provider workbook https://www.hko.gov.hk/en/informtc/files/TC_Impact_Data_HKO.xlsx and dictionary https://www.hko.gov.hk/en/informtc/files/TC_Impact_Data_Metadata_HKO.pdf. Reports may be incomplete; market-share adjusted estimates are not independently observed ground-up loss. Conditional noncommercial terms https://www.hko.gov.hk/en/appweb/applink.htm and third-party contributors; no data or model admission.

## Taiwan NSTC flood disaster point data (past five years)

**Candidate ID:** `tw.nstc.flood-disaster-points.130016`  
**Provider:** National Science and Technology Council, Taiwan  
**Categories:** `physical`, `event`, `geography`  
**Spatial scope:** Taiwan reported territory; coordinate reference system/zone unresolved  
**Temporal scope:** Native year field; observed edition 2021–2025, exact publication date unknown  
**Resolution / granularity:** Reported flood-point FID, year, native X_97/Y_97 and source labels  
**Potential roles:** `reported_flood_point_context`, `annual_hazard_source_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.tw/dataset/130016>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public CSV resource https://mas.nstc.gov.tw/OPENDATA/GetFile?fileodr=1&amp;format=csv&amp;serialno=455; Open Government Data License v1.0 at https://data.gov.tw/license. Native point reports are not unique events, confirmed coordinates, loss or model admission.

## Taiwan WRA historical flood areas

**Candidate ID:** `tw.wra.historical-flood-areas.25770`  
**Provider:** Water Resources Agency, Ministry of Economic Affairs, Taiwan  
**Categories:** `physical`, `event`, `geography`  
**Spatial scope:** Taiwan, selected surveyed major flood areas  
**Temporal scope:** Historical flood investigation editions; irregular updates  
**Resolution / granularity:** Event/county flood extent survey geometry catalogue  
**Potential roles:** `flood_extent_context`, `event_region_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.tw/en/datasets/25770>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official catalogue describes major flood investigations; not exhaustive for local/urban-road or low-lying areas. Open Government Data License v1.0. Original access and exact version must be checked; no source data or model admission.

## Taiwan WRA water facility disaster records

**Candidate ID:** `tw.wra.facility-water-disaster.86030`  
**Provider:** Water Resources Agency, Ministry of Economic Affairs, Taiwan  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Taiwan  
**Temporal scope:** Reported facility damage and emergency-response records; irregular updates  
**Resolution / granularity:** Facility damage location, date, class and estimated repair costs described by catalogue  
**Potential roles:** `facility_damage_context`, `repair_cost_estimate_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.tw/dataset/86030>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official catalogue scope only. Open Government Data License v1.0; original access/version and cost semantics must be verified, no actual cash or model admission.

## Hong Kong Observatory Tropical Cyclones in 2003 annual report

**Candidate ID:** `hk.hko.tropical-cyclone-annual-report.2003`  
**Provider:** Hong Kong Observatory  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong and reported regional impacts  
**Temporal scope:** 2003 cyclone season; original annual report  
**Resolution / granularity:** Historical named storm narratives, warning and geographic impact context  
**Potential roles:** `historical_tropical_cyclone_country_context`, `provider_storm_identifier_conflict_review`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.hko.gov.hk/en/publica/tc/files/TC2003.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official narratives pages 50 and 57 explicitly identify Krovanh (0312) and Dujuan (0313). Source editions can disagree; preserve original identifiers and check independent date/name evidence before cross-linking. Government-owned materials conditional noncommercial use https://www.hko.gov.hk/en/appweb/applink.htm, third-party rights separate. No raw report redistribution or actual loss/model admission.

## Hong Kong Planning Department Land Utilization in Hong Kong annual statistics

**Candidate ID:** `hk.pland.land-utilisation.statistics`  
**Provider:** Hong Kong Planning Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** territory-level rounded km2 and percent by land-use category; 2024/25, no detailed calculation or building assignment  
**Resolution / granularity:** territory-level rounded km2 and percent by land-use category; 2024/25, no detailed calculation or building assignment  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-pland-pland1-land-utilization-in-hong-kong-statistics>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public official provider source checked; research context only. territory-level rounded km2 and percent by land-use category; 2024/25, no detailed calculation or building assignment. Attribution and provider restrictions retained; no raw data or model admission.

## Hong Kong 2021 Population Census Small Tertiary Planning Unit Groups

**Candidate ID:** `hk.censtatd.census2021.stpu`  
**Provider:** Hong Kong Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2021 census native 211 STPU groups plus total, 208 source columns; no individual building identification  
**Resolution / granularity:** 2021 census native 211 STPU groups plus total, 208 source columns; no individual building identification  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-censtatd-census_geo-2021-population-census-by-stpu>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public official provider source checked; research context only. 2021 census native 211 STPU groups plus total, 208 source columns; no individual building identification. Attribution and provider restrictions retained; no raw data or model admission.

## Hong Kong 2021 Population Census Housing Market Areas and Building Groups

**Candidate ID:** `hk.censtatd.census2021.hma-building-groups`  
**Provider:** Hong Kong Census and Statistics Department / Centamap  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2021 household and dwelling-group statistical attributes, 3286 BG, 36 residual other-building groups, 1 total; HMA, LSUG, district and whole-territory distinct nonadditive populations  
**Resolution / granularity:** 2021 household and dwelling-group statistical attributes, 3286 BG, 36 residual other-building groups, 1 total; HMA, LSUG, district and whole-territory distinct nonadditive populations  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-censtatd-census_geo-2021-population-census-by-hmabg>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public official provider source checked; research context only. 2021 household and dwelling-group statistical attributes, 3286 BG, 36 residual other-building groups, 1 total; HMA, LSUG, district and whole-territory distinct nonadditive populations. Attribution and provider restrictions retained; no raw data or model admission.

## Hong Kong RVD valuation list private domestic assessments by district

**Candidate ID:** `hk.rvd.private-domestic-valuation-list.by-district`  
**Provider:** Hong Kong Rating and Valuation Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 22 district/region/overall GML roles; 2026-09 publication update, valuation date unconfirmed; annual rental estimate, not replacement or insured value  
**Resolution / granularity:** 22 district/region/overall GML roles; 2026-09 publication update, valuation date unconfirmed; annual rental estimate, not replacement or insured value  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-rvd-tsinfo_rvd-statistical-tables-on-valuation-list-and-government-rent-roll/resource/e436a60b-b1c4-43c7-aebb-a436c69638c8>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public official provider source checked; research context only. 22 district/region/overall GML roles; 2026-09 publication update, valuation date unconfirmed; annual rental estimate, not replacement or insured value. Attribution and provider restrictions retained; no raw data or model admission.

## Hong Kong RVD Names of Buildings

**Candidate ID:** `hk.rvd.names-of-buildings`  
**Provider:** Hong Kong Rating and Valuation Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** territory two XML volumes, names, addresses, completion year, quarterly update 2026-10-30; exact building identity requires review  
**Resolution / granularity:** territory two XML volumes, names, addresses, completion year, quarterly update 2026-10-30; exact building identity requires review  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-rvd-tsinfo_rvd-names-of-buildings>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official source metadata; potential completion-year and address crosswalk to building footprints; no raw records downloaded yet.

## Hong Kong HAD database of private buildings

**Candidate ID:** `hk.had.private-building-organisations`  
**Provider:** Hong Kong Home Affairs Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** official building-organisation register; CSDI API; no inference of exhaustive physical buildings  
**Resolution / granularity:** official building-organisation register; CSDI API; no inference of exhaustive physical buildings  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-had-json1-db-of-private-buildings-in-hong-kong>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Cited by GEM Hong Kong exposure source documentation. Building organisation names/roles are not building IDs or confirmed construction attributes.

## Hong Kong Housing Bureau Light Public Housing Stock

**Candidate ID:** `hk.hb.light-public-housing-stock`  
**Provider:** Hong Kong Housing Bureau  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** project, block, unit, floor number, internal floor area, lift service; 2026-10-15 update  
**Resolution / granularity:** project, block, unit, floor number, internal floor area, lift service; 2026-10-15 update  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-hb-lph-housing-stock>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official provider data; for research prefer safe project/block aggregation, no private resident identifiers, no individual occupancy inference.

## HK-BFETD Hong Kong Building Function and Energy Typology Dataset

**Candidate ID:** `hk.polyu.hk-bfetd`  
**Provider:** Li et al. / Hong Kong Polytechnic University  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 341153 building-footprint-based modeled typology roles, v1.1.0; newer v2.0.0 DOI 10.5281/zenodo.24237921 listed in NLM, not yet acquired  
**Resolution / granularity:** 341153 building-footprint-based modeled typology roles, v1.1.0; newer v2.0.0 DOI 10.5281/zenodo.24237921 listed in NLM, not yet acquired  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://doi.org/10.5281/zenodo.20710499>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Scientific Data DOI 10.1038/s41597-026-07921-w; CC BY 4.0 derived dataset v1.1.0. Official BD deterministic linkage and inferred mixed-use semantics/probabilities are different; no modeled values as observations. Source datasets retain separate licenses.

## HKUST Hong Kong Flood Catastrophe Model for the Insurance Industry

**Candidate ID:** `hk.hkust.flood-catastrophe-model.prp-052-24li`  
**Provider:** HKUST / LSCM  
**Categories:** `physical`, `event`, `economic`, `insurance`  
**Spatial scope:** Hong Kong  
**Temporal scope:** project 2024-09-30 to 2027-03-31; planned stochastic rainfall, 5 m flood event footprints and vulnerability calibration  
**Resolution / granularity:** project 2024-09-30 to 2027-03-31; planned stochastic rainfall, 5 m flood event footprints and vulnerability calibration  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.lscm.hk/en/project/database_detail/293/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public R&amp;D project description, not delivered model or access to private Taiping Re loss data; no model validation or raw data claim.

## Hong Kong Digital Policy Office Address Lookup Service

**Candidate ID:** `hk.dpo.address-lookup-service`  
**Provider:** Digital Policy Office  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** bilingual machine-readable address lookup, some results represent complexes rather than buildings  
**Resolution / granularity:** Bilingual address point coordinates, building CSU identifier and district; one building can have multiple addresses.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-dpo-als_01-als>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official bulk archive https://www.als.gov.hk/data/ALS-GeoJSON.zip; 18 district point files and separate nested public-rental-housing 3D file. Coordinate source and native CSUID contexts; not individual asset identity or historical validity.

## Summary of Gross Floor Area (GFA) Concessions and Related Information of Private Developments

**Candidate ID:** `hk.bd.gfa-concessions.private-developments`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** monthly private developments completed after August 2010; GFA concessions, energy and BEAM attributes; development vs component scope; actual GFA CSV HTTP200 captured 2027-01-02  
**Resolution / granularity:** monthly private developments completed after August 2010; GFA concessions, energy and BEAM attributes; development vs component scope; actual GFA CSV HTTP200 captured 2027-01-02  
**Potential roles:** `floor_area`, `building_modifier_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-gfa>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** monthly private developments completed after August 2010; GFA concessions, energy and BEAM attributes; development vs component scope; actual GFA CSV HTTP200 captured 2027-01-02

## Hong Kong 5 m Digital Terrain Model

**Candidate ID:** `hk.landsd.dtm.5m`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 5 m raster, +/-5 m accuracy, 2014/15 imagery source, 2019 revision, non-ground bridges/vegetation may appear; not true bare earth  
**Resolution / granularity:** 5 m raster, +/-5 m accuracy, 2014/15 imagery source, 2019 revision, non-ground bridges/vegetation may appear; not true bare earth  
**Potential roles:** `terrain`, `flood_exposure`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-5m-grid-dtm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 5 m raster, +/-5 m accuracy, 2014/15 imagery source, 2019 revision, non-ground bridges/vegetation may appear; not true bare earth

## Recycling potential of secondary resources in built environment stocks: Evidence from Hong Kong public rental housing

**Candidate ID:** `hk.polyu.prh.material-stock.liu2025`  
**Provider:** Liu et al. / Journal of Industrial Ecology  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2022 public rental housing age-archetype material inventory; model/context not per-building observed materials; supplements S1/S2 direct HTTP403  
**Resolution / granularity:** 2022 public rental housing age-archetype material inventory; model/context not per-building observed materials; supplements S1/S2 direct HTTP403  
**Potential roles:** `construction_material`, `roof_covering`, `structural_archetype`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://doi.org/10.1111/jiec.70063>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 2022 public rental housing age-archetype material inventory; model/context not per-building observed materials; supplements S1/S2 direct HTTP403

## Hong Kong iB1000 Digital Topographic Map

**Candidate ID:** `hk.landsd.ib1000.topographic-map`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** topographic base/roof levels, measurement source codes and podium certainty; availability and source method review needed  
**Resolution / granularity:** topographic base/roof levels, measurement source codes and podium certainty; availability and source method review needed  
**Potential roles:** `height`, `measurement_method`, `roof_level`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.landsd.gov.hk/en/spatial-data/open-data.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** topographic base/roof levels, measurement source codes and podium certainty; availability and source method review needed

## Hong Kong Lands Department 3D Indoor Map

**Candidate ID:** `hk.landsd.3d-indoor-map`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** indoor floors and units; pilot buildings distinct from whole territory; use aggregate authorized fields only  
**Resolution / granularity:** indoor floors and units; pilot buildings distinct from whole territory; use aggregate authorized fields only  
**Potential roles:** `floor_level`, `opening_and_access_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-indoor-map>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indoor floors and units; pilot buildings distinct from whole territory; use aggregate authorized fields only

## Enhanced Natural Terrain Landslide Inventory

**Candidate ID:** `hk.cedd.entli`  
**Provider:** CEDD Geotechnical Engineering Office  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** native landslide inventory; exact observed source geography and dates to be validated  
**Resolution / granularity:** native landslide inventory; exact observed source geography and dates to be validated  
**Potential roles:** `landslide_hazard`, `historical_validation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-cedd-csu-cedd-entli>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** native landslide inventory; exact observed source geography and dates to be validated

## Location of Landslide Incidents

**Candidate ID:** `hk.cedd.landslide-incidents`  
**Provider:** CEDD Geotechnical Engineering Office  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** reported landslide incident points, annually updated; no automatic event alias or loss  
**Resolution / granularity:** reported landslide incident points, annually updated; no automatic event alias or loss  
**Potential roles:** `event_location`, `historic_validation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-cedd-csu-cedd-incident>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** reported landslide incident points, annually updated; no automatic event alias or loss

## Historical Landslide Catchment

**Candidate ID:** `hk.cedd.historical-landslide-catchment`  
**Provider:** CEDD Geotechnical Engineering Office  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** historical catchment geometry, not a date-specific event footprint without evidence  
**Resolution / granularity:** historical catchment geometry, not a date-specific event footprint without evidence  
**Potential roles:** `hazard_context`, `exposure_join`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-cedd-csu-cedd-hlc>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** historical catchment geometry, not a date-specific event footprint without evidence

## GEO Raingauge Data

**Candidate ID:** `hk.cedd.geo-raingauges`  
**Provider:** CEDD Geotechnical Engineering Office  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** quarterly rain gauge source; native location/time/units to verify  
**Resolution / granularity:** quarterly rain gauge source; native location/time/units to verify  
**Potential roles:** `hazard_intensity`, `validation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-cedd-csu-cedd-rg>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** quarterly rain gauge source; native location/time/units to verify

## List of Building Materials

**Candidate ID:** `hk.bd.building-materials-register`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** approved product/material dictionary including structural fixing and fire protection materials; not materials installed on individual buildings  
**Resolution / granularity:** approved product/material dictionary including structural fixing and fire protection materials; not materials installed on individual buildings  
**Potential roles:** `construction_taxonomy`, `fire_protection`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-cdbbm>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** approved product/material dictionary including structural fixing and fire protection materials; not materials installed on individual buildings

## HKU Urban Building Database Platform (UBDP)

**Candidate ID:** `hk.hku.ubdp`  
**Provider:** University of Hong Kong  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** reported 2018 private building records and registered works 2005–2016, source access/collaboration restrictions; no proprietary dataset access asserted  
**Resolution / granularity:** reported 2018 private building records and registered works 2005–2016, source access/collaboration restrictions; no proprietary dataset access asserted  
**Potential roles:** `historical_building_stock`, `construction_attributes`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://fac.arch.hku.hk/ubdp/recent-results/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** reported 2018 private building records and registered works 2005–2016, source access/collaboration restrictions; no proprietary dataset access asserted

## Milleleaf Hong Kong Buildings

**Candidate ID:** `hk.milleleaf.buildings.geoparquet`  
**Provider:** Milleleaf  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** reproducible public LandsD distributor; PMTiles/GeoParquet, derived height top-base, not independent source; verify revision and original hash  
**Resolution / granularity:** reproducible public LandsD distributor; PMTiles/GeoParquet, derived height top-base, not independent source; verify revision and original hash  
**Potential roles:** `replication`, `building_geometry`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://github.com/milleleaf/hk-buildings>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** reproducible public LandsD distributor; PMTiles/GeoParquet, derived height top-base, not independent source; verify revision and original hash

## Automatic building information model reconstruction in high-density urban areas: Augmenting multi-source data with architectural knowledge

**Candidate ID:** `hk.hku.mstep.bim.reconstruction`  
**Provider:** University of Hong Kong / Chen et al.  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** study 1361 Hong Kong Island structures, 81.9% reconstruction reported, limitations from LiDAR and 2014–16 topo data; methodology only  
**Resolution / granularity:** study 1361 Hong Kong Island structures, 81.9% reconstruction reported, limitations from LiDAR and 2014–16 topo data; methodology only  
**Potential roles:** `roof_geometry`, `lidar`, `validation`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://hub.hku.hk/bitstream/10722/254754/1/content.pdf?accept=1>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** study 1361 Hong Kong Island structures, 81.9% reconstruction reported, limitations from LiDAR and 2014–16 topo data; methodology only

## Assessment of physical building vulnerability to landslides

**Candidate ID:** `hk.hkust.thesis.luo-building-landslide-vulnerability`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** university thesis abstract; empirical/FE calibration source files not yet acquired  
**Resolution / granularity:** debris depth, velocity, material, structural system, component failure  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://researchportal.hkust.edu.hk/en/studentTheses/assessment-of-physical-building-vulnerability-to-landslides/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** RC-building reliability fragility; depth/velocity and mechanism-specific force/overturning intensity; sequential landslide damage; university thesis abstract; empirical/FE calibration source files not yet acquired

## Multi-risk assessment and stress testing in Hong Kong under extreme storms

**Candidate ID:** `hk.hkust.thesis.owolabi-multirisk-stress`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** thesis scenario research, not observed damage or verified protective effectiveness  
**Resolution / granularity:** building uses; storeys/flats, flood/debris depths, velocities  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://researchportal.hkust.edu.hk/en/studentTheses/multi-risk-assessment-and-stress-testing-in-hong-kong-under-extre/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** GIS exposure overlay, multiple rainstorm scenarios, engineering barriers; thesis scenario research, not observed damage or verified protective effectiveness

## Multi-hazards modelling in urban environment under extreme storms

**Candidate ID:** `hk.hkust.thesis.gao-multihazard`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** thesis abstract, identify original HKSlid source access and historical validation  
**Resolution / granularity:** rainfall records, slope failures, affected buildings, drainage, building geometry  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://researchportal.hkust.edu.hk/en/studentTheses/multi-hazards-modelling-in-urban-environment-under-extreme-storms/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** HKSlid historical storms/landslides database and physically based flood/debris interaction models; thesis abstract, identify original HKSlid source access and historical validation

## Rain-induced multi-hazard risk assessment and management

**Candidate ID:** `hk.hkust.thesis.he-rain-multihazard`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** doctoral thesis abstract, historical validation reported, no independent execution  
**Resolution / granularity:** 83 historical rainstorms 1995–2016, landslide records, drainage, building data  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://researchportal.hkust.edu.hk/en/studentTheses/rain-induced-multi-hazard-risk-assessment-and-management/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** probabilistic landslide risk, hydrodynamic process-based impact, Bayesian networks and sequential fragility; doctoral thesis abstract, historical validation reported, no independent execution

## Dataset for article Machine Learning-Based Spatially Varying Parameter Learning Network for Efficient Urban Flood Modeling

**Candidate ID:** `hk.polyu.flood-spatial-parameter-learning-dataset`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** dataset metadata, files 144.2 MB, original and rights review pending  
**Resolution / granularity:** DTM, building shapefiles, 2018–22 land-use rasters, drainage pipes/manholes/outlets  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://zenodo.org/records/14602793>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Kowloon urban flood source bundle; dataset metadata, files 144.2 MB, original and rights review pending

## Coastal Flooding Hazard, Exposure, and Readiness of Buildings in Hong Kong in 2080–2100, and the Implications for Real Estate Management

**Candidate ID:** `hk.coastal-flooding.readiness.study2023`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** future scenario, not historic observed damages; follow original provider sources  
**Resolution / granularity:** DEM, extreme sea levels, storm surge, pumping stations, drains, green infrastructure, BEAM Plus  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://doi.org/10.3390/ijgi12030086>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** building flood depth and preparedness indicator framework; source appendix C links; future scenario, not historic observed damages; follow original provider sources

## Building-Level Typhoon Loss Modelling in Hong Kong

**Candidate ID:** `hk.hkust.urop.building-typhoon-loss`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** research project summary; private insurance claim data not publicly available  
**Resolution / granularity:** two recent typhoons, building addresses, damage levels/amounts and meteorology  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://urop.hkust.edu.hk/projects/building-level-typhoon-loss-modelling-hong-kong>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** claim-level typhoon loss potential model; research project summary; private insurance claim data not publicly available

## Time-lapse and infrared thermographic defects/features classifications for ageing building envelopes and secondary landslide hazards

**Candidate ID:** `hk.polyu.thesis.chiu-ageing-envelope`  
**Provider:** Research institution / publication  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** thesis abstract; no citywide actual roof/condition data  
**Resolution / granularity:** thermographic defect observation and field validation  
**Potential roles:** `research_method`, `model_input_discovery`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://hdl.handle.net/10397/116387>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** thermal decay mapping and supervised ML for ageing envelopes; thesis abstract; no citywide actual roof/condition data

## Hong Kong Annual Digest of Statistics 2026

**Candidate ID:** `hk.censtatd.annual-digest.2026`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2016/2021–2026 permanent quarters by area/type; 2015/2020–2025 completed usable floor area; schools by region/sector; non-additive definitions.  
**Resolution / granularity:** 2016/2021–2026 permanent quarters by area/type; 2015/2020–2025 completed usable floor area; schools by region/sector; non-additive definitions.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.censtatd.gov.hk/en/data/stat_report/product/B1010003/att/B10100032026AN26B0100.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Hong Kong Monthly Digest of Statistics February 2026

**Candidate ID:** `hk.censtatd.monthly-digest.2026-02`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Table 8.1 18 districts permanent living quarters controls 2023–25; different reference period from annual and yearbook.  
**Resolution / granularity:** Table 8.1 18 districts permanent living quarters controls 2023–25; different reference period from annual and yearbook.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.censtatd.gov.hk/en/data/stat_report/product/B1010002/att/B10100022026MM02B0100.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## RVD Private Industrial/Office Stock, Completions and Vacancy by District

**Candidate ID:** `hk.rvd.property-market.industrial-office-stock-district`  
**Provider:** Rating and Valuation Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2024/25 district property stock, completion, vacancy in reported scope; dash not automatically zero; distinct from all office or industrial.  
**Resolution / granularity:** 2024/25 district property stock, completion, vacancy in reported scope; dash not automatically zero; distinct from all office or industrial.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-rvd-tsinfo_rvd-property-market-statistics/resource/ea4d8871-6b32-4811-9879-f9802b691ffc>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Hong Kong Yearbook 2025 Housing chapter

**Candidate ID:** `hk.isd.yearbook.2025.housing`  
**Provider:** Information Services Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Q4 2025 flat count by tenure; different underlying definition from CSD permanent quarters.  
**Resolution / granularity:** Q4 2025 flat count by tenure; different underlying definition from CSD permanent quarters.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.yearbook.gov.hk/2025/en/pdf/E08.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Stock of permanent living quarters by District Council district

**Candidate ID:** `hk.censtatd.table.920-04001`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Half-yearly district series; public CSV route returned HTML; JSON/API next.  
**Resolution / granularity:** Half-yearly district series; public CSV route returned HTML; JSON/API next.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-censtatd-tablechart-920-04001>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Establishments and persons engaged by industry and district

**Candidate ID:** `hk.censtatd.table.215-16008`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Economic coverage denominators by year, 18 districts and sector; CSV route returned HTML, direct API next.  
**Resolution / granularity:** Economic coverage denominators by year, 18 districts and sector; CSV route returned HTML, direct API next.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-censtatd-tablechart-215-16008>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Retail establishments and persons engaged by type of retail outlet

**Candidate ID:** `hk.censtatd.table.215-16004`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Retail locations by category, quarterly; CSV route returned HTML, direct API next.  
**Resolution / granularity:** Retail locations by category, quarterly; CSV route returned HTML, direct API next.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-censtatd-tablechart-215-16004>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Statistics on domestic households

**Candidate ID:** `hk.censtatd.table.130-06102`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Published household counts and dwelling tenure; not dwelling stock or vacancy; CSV route returned HTML.  
**Resolution / granularity:** Published household counts and dwelling tenure; not dwelling stock or vacancy; CSV route returned HTML.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.censtatd.gov.hk/en/web_table.html?id=130-06102>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Hong Kong mid-2026 population and revised year-end 2025

**Candidate ID:** `hk.censtatd.population.2026-midyear-revision`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Mid-2026 provisional, end 2025 revised; publication versus reference date.  
**Resolution / granularity:** Mid-2026 provisional, end 2025 revised; publication versus reference date.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.censtatd.gov.hk/en/press_release_detail.html?id=5792&r=rss>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Q4 2025 persons engaged and vacancies statistics

**Candidate ID:** `hk.censtatd.establishments.2025q4`  
**Provider:** Census and Statistics Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 383115 private surveyed sector establishments Dec2025; not unique company count, no building location.  
**Resolution / granularity:** 383115 private surveyed sector establishments Dec2025; not unique company count, no building location.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.censtatd.gov.hk/en/wbr.html?ecode=B10500032025QQ04>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Lands Department Land Parcel Framework Lot

**Candidate ID:** `hk.landsd.land-parcel-lot`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Lot CSUID/land lot and lease permitted use, height, restrictions; link building lot context with exact ID; permitted not constructed.  
**Resolution / granularity:** Lot CSUID/land lot and lease permitted use, height, restrictions; link building lot context with exact ID; permitted not constructed.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-lot>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Lands Department Building Licence

**Candidate ID:** `hk.landsd.building-licence`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Quarterly New Territories village building licence location and permitted structure height; not as-built.  
**Resolution / granularity:** Quarterly New Territories village building licence location and permitted structure height; not as-built.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building-licence>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Land Parcel and Public Utility Number Search API

**Candidate ID:** `hk.landsd.land-parcel-public-utility-search`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Building CSUID/Lot CSUID/PRN (lot scope only), utility location; avoid high rate access, source terms.  
**Resolution / granularity:** Building CSUID/Lot CSUID/PRN (lot scope only), utility location; avoid high rate access, source terms.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-land-parcel-and-public-utility-number-search-api>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## HKU architectural archive Cho Yiu Chuen

**Candidate ID:** `hk.hku.architecture.cho-yiu-chuen`  
**Provider:** HKU Libraries  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Original archival sections, floor plans, GFA, structural beam and slab drawing context; rights/factual extraction review needed; design not as-built.  
**Resolution / granularity:** Original archival sections, floor plans, GFA, structural beam and slab drawing context; rights/factual extraction review needed; design not as-built.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://digitalrepository.lib.hku.hk/catalog/x920nm75t>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Statutory Orders and Notices under Lifts and Escalators Ordinance

**Candidate ID:** `hk.emsd.lift-escalator-orders`  
**Provider:** EMSD  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Geocoded equipment order evidence, date and status; not all buildings or proof equipment absence.  
**Resolution / granularity:** Geocoded equipment order evidence, date and status; not all buildings or proof equipment absence.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-emsd-emsd1-statutory-orders-and-notices-under-lifts-and-escalators>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Fire Safety Directions under Fire Safety (Industrial Buildings) Ordinance

**Candidate ID:** `hk.bd.industrial-fire-safety-directions`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Post 1 May 2023 geocoded industrial building direction roles; some blocks missing geometry; no no-order implies safe.  
**Resolution / granularity:** Post 1 May 2023 geocoded industrial building direction roles; some blocks missing geometry; no no-order implies safe.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://portal.csdi.gov.hk/csdi-webpage/dataset/bd_rcd_1631168151430_55023>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Mandatory Building and Window Inspection / Fire Safety Notices and Directions

**Candidate ID:** `hk.bd.mbis-mwis-fire-safety-notices`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Search and target list by address/building; condition and fire compliance context, not full inventory; no indiscriminate querying.  
**Resolution / granularity:** Search and target list by address/building; condition and fire compliance context, not full inventory; no indiscriminate querying.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.bd.gov.hk/en/resources/online-tools/search/notices.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## Buildings Department issuance/compliance status of statutory orders

**Candidate ID:** `hk.bd.statutory-orders`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Building repair, unauthorized use, drainage and other orders; pre-2021 outstanding-only; public query scope limited.  
**Resolution / granularity:** Building repair, unauthorized use, drainage and other orders; pre-2021 outstanding-only; public query scope limited.  
**Potential roles:** `source_evidence_context`, `coverage_control_or_exposure_attribute`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.bd.gov.hk/en/resources/online-tools/orders-search/ordersearch-disclaimer.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public provider/academic discovery, native scope only; actual source data access and model readiness separately validated.

## HOT/HDX Hong Kong OSM building footprints

**Candidate ID:** `hk.hotosm.buildings`  
**Provider:** Humanitarian OpenStreetMap Team / OSM contributors  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Actual HDX GeoParquet building features incl polygons, points, building type and levels tags; ODbL, completeness not guaranteed; overlaps other OSM-derived products.  
**Resolution / granularity:** Actual HDX GeoParquet building features incl polygons, points, building type and levels tags; ODbL, completeness not guaranteed; overlaps other OSM-derived products.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.humdata.org/dataset/hotosm_hkg_buildings>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## HOT/HDX Hong Kong OSM points of interest

**Candidate ID:** `hk.hotosm.points-of-interest`  
**Provider:** Humanitarian OpenStreetMap Team / OSM contributors  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Actual OSM amenity/shop/tourism/man_made roles and geometry; not economic establishment census; mixed source feature types.  
**Resolution / granularity:** Actual OSM amenity/shop/tourism/man_made roles and geometry; not economic establishment census; mixed source feature types.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.humdata.org/dataset/hotosm_hkg_points_of_interest>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## HRHD-HK photogrammetric urban 3D point-cloud benchmark

**Candidate ID:** `hk.research.hrhd-hk`  
**Provider:** HRHD-HK research authors  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 150 tiles, ~273M point roles, 9.375 km², EPSG2326, semantic classes building/terrain/etc; local validation, not territory-wide, rights review.  
**Resolution / granularity:** 150 tiles, ~273M point roles, 9.375 km², EPSG2326, semantic classes building/terrain/etc; local validation, not territory-wide, rights review.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://github.com/maosuli/HRHD-HK>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## GBHM global building height raster 10 m

**Candidate ID:** `global.research.gbhm.2024`  
**Provider:** Research dataset authors  
**Categories:** `physical`, `economic`  
**Spatial scope:** Global; Hong Kong subset requires verification  
**Temporal scope:** Sentinel-based predicted building height at 10m, large per-region archives; independent validation not measured actual individual height.  
**Resolution / granularity:** Sentinel-based predicted building height at 10m, large per-region archives; independent validation not measured actual individual height.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://zenodo.org/records/13285155>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Microsoft Global ML Building Footprints

**Candidate ID:** `microsoft.globalmlbuildingfootprints`  
**Provider:** Microsoft  
**Categories:** `physical`, `economic`  
**Spatial scope:** Global; Hong Kong subset requires verification  
**Temporal scope:** Worldwide imagery-based footprint detections, date ranges and inferred heights conditional; verify HKG tile availability, CDLA Permissive 2.0 source statement.  
**Resolution / granularity:** Worldwide imagery-based footprint detections, date ranges and inferred heights conditional; verify HKG tile availability, CDLA Permissive 2.0 source statement.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://github.com/microsoft/GlobalMLBuildingFootprints>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## HKU Historical GIS commercial entities and maps 1900–1933

**Candidate ID:** `hk.hku.historical-gis.commercial.1900-1933`  
**Provider:** HKU Libraries / research project  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Historical directory records and geocoded businesses for core urban Hong Kong Island; original archival spatial data, not all HKG or all years.  
**Resolution / granularity:** Historical directory records and geocoded businesses for core urban Hong Kong Island; original archival spatial data, not all HKG or all years.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://hkh-gis.lib.hku.hk/data>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Liber Research Community Hong Kong Spatial Database

**Candidate ID:** `hk.liber.spatial-database`  
**Provider:** Liber Research Community  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Historical surveyed building list 1996–2000 and spatial research; original provider and accessible file rights to check, not necessarily independent of government records.  
**Resolution / granularity:** Historical surveyed building list 1996–2000 and spatial research; original provider and accessible file rights to check, not necessarily independent of government records.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://liber-research.com/en/liber-hong-kong-spatial-database>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Development of urban building energy models in Hong Kong based on open-source datasets

**Candidate ID:** `hk.ibpsa.ubem.deng2023`  
**Provider:** Deng et al. / IBPSA  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Method and historical 2022 LandsD cleaning of 413961 raw to 339511 roles, building function/energy modeling, source not independent of LandsD.  
**Resolution / granularity:** Method and historical 2022 LandsD cleaning of 413961 raw to 339511 roles, building function/energy modeling, source not independent of LandsD.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://publications.ibpsa.org/proceedings/bs/2023/papers/bs2023_1470.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Urban morphology detection and computation for urban climate research

**Candidate ID:** `hk.research.urban-morphology.kowloon`  
**Provider:** Research authors / Landscape and Urban Planning  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Kowloon satellite-derived morphology validation, height/volume/frontal/roughness metrics, paper only until source data acquired.  
**Resolution / granularity:** Kowloon satellite-derived morphology validation, height/volume/frontal/roughness metrics, paper only until source data acquired.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sciencedirect.com/science/article/pii/S0169204617301561>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Use of publicly available data to create a dataset for data-driven urban commercial building energy intensity classification

**Candidate ID:** `hk.research.urban-energy-intensity.2023`  
**Provider:** Research authors / Sustainable Cities and Society  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Building usage and energy intensity classification methods, limitations; no observed occupancy or building values inferred.  
**Resolution / granularity:** Building usage and energy intensity classification methods, limitations; no observed occupancy or building values inferred.  
**Potential roles:** `source_evidence_context`, `exposure_attribute_and_model_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.sciencedirect.com/science/article/pii/S221067072300673X>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publicly discoverable source; distinguish actual OSM source tags, remote sensing and modeled classification from ground truth. No raw or derivative publication, rights or model admission.

## Maximum flood depth survey and simulated depth, Kowloon 7–8 Sep 2023

**Candidate ID:** `hk.research.flood-depth.kowloon.2023`  
**Provider:** Zenodo dataset authors  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 4.1MB published files, survey-based measurements and modeled max flood depth around MTR; distinct roles; metadata search verified, direct API HTTP403, no actual acquisition.  
**Resolution / granularity:** 4.1MB published files, survey-based measurements and modeled max flood depth around MTR; distinct roles; metadata search verified, direct API HTTP403, no actual acquisition.  
**Potential roles:** `source_evidence_context`, `hazard_and_exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://zenodo.org/records/15226732>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Academic discovery only; source-specific access and model validation pending; no raw dataset or admission claim.

## Coupling 1D-2D hydrodynamic model for urban flooding simulation in Hong Kong

**Candidate ID:** `hk.research.hydrodynamic-flood-1d2d.2026`  
**Provider:** Research authors / Natural Hazards  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Drainage networks, 3D visualisation, habitat maps, rainfall and Kai Tak river level, simulated outdoor/indoor hazard; method and data discovery.  
**Resolution / granularity:** Drainage networks, 3D visualisation, habitat maps, rainfall and Kai Tak river level, simulated outdoor/indoor hazard; method and data discovery.  
**Potential roles:** `source_evidence_context`, `hazard_and_exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://link.springer.com/article/10.1007/s11069-026-08093-x>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Academic discovery only; source-specific access and model validation pending; no raw dataset or admission claim.

## Hong Kong Annotated Airborne LiDAR Point Clouds

**Candidate ID:** `hk.research.annotated-airborne-lidar`  
**Provider:** Zenodo dataset authors  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 16.4GB dataset; labels and tiled data, resource limits and licensing review; not download entire archive.  
**Resolution / granularity:** 16.4GB dataset; labels and tiled data, resource limits and licensing review; not download entire archive.  
**Potential roles:** `source_evidence_context`, `hazard_and_exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://zenodo.org/records/13311916>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Academic discovery only; source-specific access and model validation pending; no raw dataset or admission claim.

## 3D LiDAR and Photogrammetry Scans of Housing Conditions in Kowloon City, Hong Kong

**Candidate ID:** `hk.research.kowloon-housing-lidar-scans`  
**Provider:** Daniel Elkin and Chi-Yuen Leung / Mendeley Data  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** Six research case point clouds, case-level housing condition; not whole territory or unit identity. Review consent/rights before use.  
**Resolution / granularity:** Six research case point clouds, case-level housing condition; not whole territory or unit identity. Review consent/rights before use.  
**Potential roles:** `source_evidence_context`, `hazard_and_exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.mendeley.com/datasets/gfmwkxpdns/1>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Academic discovery only; source-specific access and model validation pending; no raw dataset or admission claim.

## Supporting data for structural defect localization, quantification and evaluation

**Candidate ID:** `hk.hku.structural-defect-dataset.27288516`  
**Provider:** HKU DataHub  
**Categories:** `physical`, `event`, `economic`  
**Spatial scope:** Hong Kong  
**Temporal scope:** 2384 labeled defect images from aging reinforced concrete Hong Kong buildings, method evidence, not citywide observed defects or asset identity.  
**Resolution / granularity:** 2384 labeled defect images from aging reinforced concrete Hong Kong buildings, method evidence, not citywide observed defects or asset identity.  
**Potential roles:** `source_evidence_context`, `hazard_and_exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://datahub.hku.hk/articles/dataset/Supporting_Data_for_Deep_learning-aided_parallel_laser_line-camera_system_for_structural_defect_localization_quantification_and_evaluation_/27288516>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Academic discovery only; source-specific access and model validation pending; no raw dataset or admission claim.

## Profile of Old Buildings in Hong Kong (2009 age stock by building type)

**Candidate ID:** `hk.legco.bd.age-profile.2009`  
**Provider:** Buildings Department / Legislative Council  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2009-12-31; Annex II official BD counts, includes others/prewar  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.legco.gov.hk/yr09-10/english/hc/sub_leg/sc05/papers/sc050209cb1-1163-1-e.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Achievements and Challenges of Urban Renewal in Hong Kong, Table 8.2

**Candidate ID:** `hk.urs.had.age-profile.2010`  
**Provider:** Urban Renewal Strategy Review / Home Affairs Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2010-01-18 HAD database; published total differs from sum by 409, retain both; not BD population  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.ursreview.gov.hk/eng/doc/Achievements%20n%20challenges%20in%20UR%20Final%20report%20100505.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Age profile of private buildings by District Council district, end 2016

**Candidate ID:** `hk.devb.bd.age-district.2016`  
**Provider:** Development Bureau / Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2016-12-31; excludes NT exempted houses; 40–49 and ≥50  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.devb.gov.hk/filemanager/en/content_69/P20180110__LCQ21_Annex1.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## 2018–19 expenditure estimate response PL101: private residential/composite age by district

**Candidate ID:** `hk.bd.estimates.age-district.2017`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2017-12-31; strict cumulative &gt;30/&gt;50/&gt;70; native Chinese and English contexts  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.bd.gov.hk/doc/tc/resources/codes-and-references/notices-and-reports/SFCQ2018/PL101c.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Policies on improving building management and operation of owners corporations, Figure 1

**Candidate ID:** `hk.legco.bd.age-profile.2011-2021`  
**Provider:** Legislative Council Research Office / Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2011/2016/2021 year-end; all private vs residential/composite separately  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.legco.gov.hk/research-publications/english/2022in09-policies-on-improving-building-management-and-operation-of-owners-corporations-in-selected-places-20221229-e.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Estimates of Expenditure 2023–24: private residential and composite building ages

**Candidate ID:** `hk.devb.bd.age-district.2022`  
**Provider:** Development Bureau / Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2022-12-31; district age bands ≥30 and subtotal  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.devb.gov.hk/filemanager/en/content_1333/s-devb-pl-e.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Maintenance of old buildings, Figure 1, 2025 private residential/composite buildings

**Candidate ID:** `hk.legco.bd.age-profile.2025`  
**Provider:** Legislative Council Research Office / Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2025 source reference year, exact stock date unreported in chart; domestic/composite only  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://app7.legco.gov.hk/rpdb/en/uploads/2026/ISSH/ISSH19_2026_20260715_en.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Private Domestic Stock by Age

**Candidate ID:** `hk.rvd.property-market.private-domestic-stock-by-age`  
**Provider:** Rating and Valuation Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; published source population only  
**Temporal scope:** 2016–2025 year-end; seven completion cohorts, observed rounded shares and total unit counts, not building counts  
**Resolution / granularity:** Published age, completion cohort, and population control table/chart, not asset-level data  
**Potential roles:** `historical_exposure_population_control`, `building_age_or_completion_cohort_context`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://rvd.gov.hk/datagovhk/Private_Dom_Stock_by_Age.xls>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public source descriptor only; distinguish reported counts, rounded shares, scope and date. No raw redistribution, commercial or model admission.

## Database of Private Buildings in Hong Kong

**Candidate ID:** `hk.had.private-building-management-database`  
**Provider:** Home Affairs Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** Private buildings: units, storeys and year built, source register; historic versions unknown  
**Resolution / granularity:** Private buildings: units, storeys and year built, source register; historic versions unknown  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://www.buildingmgt.gov.hk/en/Reference_Materials/12.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## Historical Maps of Hong Kong

**Candidate ID:** `hk.landsd.historical-maps`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 1889–1970 selected maps, georeferenced Hong Kong 1980 Grid; uneven locations and periods  
**Resolution / granularity:** 1889–1970 selected maps, georeferenced Hong Kong 1980 Grid; uneven locations and periods  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-historical-maps>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## Aerial Photo Flight Index

**Candidate ID:** `hk.landsd.aerial-photo-flight-index`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** Aerial-photo date/location/coverage/flying height metadata; imagery separate, source archive begins 1924  
**Resolution / granularity:** Aerial-photo date/location/coverage/flying height metadata; imagery separate, source archive begins 1924  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-aerial-photo-flight-index>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## DOP1000-1963P Orthophoto

**Candidate ID:** `hk.landsd.orthophoto.1963`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 1963 0.1m GeoTIFF most land areas, gaps; tile access and source rights to review  
**Resolution / granularity:** 1963 0.1m GeoTIFF most land areas, gaps; tile access and source rights to review  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-development-hkms-digital-dop1k-1963p>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## DOP1000-1976P Orthophoto

**Candidate ID:** `hk.landsd.orthophoto.1976`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 1976 January/June/August 0.1m imagery, 782 tiles mostly Hong Kong Island and selected districts; actual footprint extraction pending  
**Resolution / granularity:** 1976 January/June/August 0.1m imagery, 782 tiles mostly Hong Kong Island and selected districts; actual footprint extraction pending  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-digital-orthophoto-dop1000-1976p>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## DOP1000-1982P Orthophoto

**Candidate ID:** `hk.landsd.orthophoto.1982.1k`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 1982 GeoTIFF tile imagery, not asset identification; CSDI portal linked  
**Resolution / granularity:** 1982 GeoTIFF tile imagery, not asset identification; CSDI portal linked  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-development-hkms-digital-dop1k-1982p>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## DOP5000-1982 Orthophoto

**Candidate ID:** `hk.landsd.orthophoto.1982.5k`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** October 1982 0.3m 182 tiles territory coverage; source imagery not processed  
**Resolution / granularity:** October 1982 0.3m 182 tiles territory coverage; source imagery not processed  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-development-hkms-digital-dop5k-1982>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## Old Photos of Hong Kong 1961–1969, part 1

**Candidate ID:** `hk.landsd.old-photos.1961-1969`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 50 selected street views, district and some building names; not systematic stock  
**Resolution / granularity:** 50 selected street views, district and some building names; not systematic stock  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-old-photos-of-hong-kong/resource/482aa9a6-ab0e-45f6-a3c0-08fa34ed331e>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## Old Photos of Hong Kong 1970–1979, part 1

**Candidate ID:** `hk.landsd.old-photos.1970-1979`  
**Provider:** Lands Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 50 selected street views, not systematic stock  
**Resolution / granularity:** 50 selected street views, not systematic stock  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-landsd-openmap-old-photos-of-hong-kong/resource/ed6ab471-2e2e-4a18-80f8-65a7cde86bcc>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## HK Building Timeline (hkbtl)

**Candidate ID:** `hk.research.hkbtl`  
**Provider:** kct-hkg  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** Open code benchmark for BD occupation permit and LandsD 3D footprint matching; reported coverage is project claim, not independent proof or canonical match  
**Resolution / granularity:** Open code benchmark for BD occupation permit and LandsD 3D footprint matching; reported coverage is project claim, not independent proof or canonical match  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://github.com/kct-hkg/hkbtl>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## Private Building Information and Age Records Esri edition

**Candidate ID:** `hk.esri.private-building-age.20260424`  
**Provider:** Esri China (Hong Kong) / Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; product-specific coverage  
**Temporal scope:** 2026-04-24 labelled derivative; compare against official BD, distinct mirror release, not independent observations  
**Resolution / granularity:** 2026-04-24 labelled derivative; compare against official BD, distinct mirror release, not independent observations  
**Potential roles:** `historical_geospatial_or_building_age_context`, `exposure_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://opendata.esrichina.hk/datasets/74dca4aca6e84f508c82a91b49886a4b_0/explore>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public discovery metadata, actual payload and rights review pending. No raw redistribution, commercial or model admission.

## List of demolished buildings

**Candidate ID:** `hk.bd.demolished-buildings`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; source-specific scope  
**Temporal scope:** Completed demolition acknowledgement register, 2022–25; dates/CSUID source roles not actual demolition timestamp or complete population.  
**Resolution / granularity:** Completed demolition acknowledgement register, 2022–25; dates/CSUID source roles not actual demolition timestamp or complete population.  
**Potential roles:** `historical_exposure_change_context`, `redevelopment_and_demolition_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-ldb>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public catalogue descriptor only. Acknowledgement, order and consent dates are distinct. Project GFA is proposed and not as-built. No raw redistribution, asset identity, model or commercial admission.

## Monthly Digest Table 5.1 demolition orders

**Candidate ID:** `hk.bd.demolition-orders`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; source-specific scope  
**Temporal scope:** Order month and region; not completed demolition. Owner names omitted.  
**Resolution / granularity:** Order month and region; not completed demolition. Owner names omitted.  
**Potential roles:** `historical_exposure_change_context`, `redevelopment_and_demolition_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-monthly-digests/resource/c36a004a-7934-4503-a2ba-50a0211694a5>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public catalogue descriptor only. Acknowledgement, order and consent dates are distinct. Project GFA is proposed and not as-built. No raw redistribution, asset identity, model or commercial admission.

## Monthly Digest Table 5.2 demolition consents

**Candidate ID:** `hk.bd.demolition-consents`  
**Provider:** Buildings Department  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; source-specific scope  
**Temporal scope:** Consent months 2011–2026, region aggregates only; not completed demolition. Personal names omitted.  
**Resolution / granularity:** Consent months 2011–2026, region aggregates only; not completed demolition. Personal names omitted.  
**Potential roles:** `historical_exposure_change_context`, `redevelopment_and_demolition_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/hk-bd-opendata-monthly-digests/resource/0129fb50-500b-427d-88f8-ce21ab9b6600>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public catalogue descriptor only. Acknowledgement, order and consent dates are distinct. Project GFA is proposed and not as-built. No raw redistribution, asset identity, model or commercial admission.

## Information of Completed URA Redevelopment Projects (CSV)

**Candidate ID:** `hk.ura.completed-redevelopment.csv`  
**Provider:** Urban Renewal Authority  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; source-specific scope  
**Temporal scope:** 42 project-code roles; affected block count and proposed development GFA, flats and area; not observed building stock.  
**Resolution / granularity:** 42 project-code roles; affected block count and proposed development GFA, flats and area; not observed building stock.  
**Potential roles:** `historical_exposure_change_context`, `redevelopment_and_demolition_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://data.gov.hk/en-data/dataset/ura-ura-ura-redev>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public catalogue descriptor only. Acknowledgement, order and consent dates are distinct. Project GFA is proposed and not as-built. No raw redistribution, asset identity, model or commercial admission.

## Project development information of completed URA redevelopment projects (CSDI)

**Candidate ID:** `hk.ura.completed-redevelopment.csdi`  
**Provider:** Urban Renewal Authority / CSDI  
**Categories:** `physical`, `economic`  
**Spatial scope:** Hong Kong; source-specific scope  
**Temporal scope:** 42 project geometry and native attributes; source release distinct from CSV; proposed GFA, not as-built; seven CSV/GIS disagreements held.  
**Resolution / granularity:** 42 project geometry and native attributes; source release distinct from CSV; proposed GFA, not as-built; seven CSV/GIS disagreements held.  
**Potential roles:** `historical_exposure_change_context`, `redevelopment_and_demolition_research`  
**Access hint:** `public_provider_source_checked_bounded_research_context_only_no_admission`  
**Authoritative source:** <https://portal.csdi.gov.hk/csdi-webpage/dataset/devb_plb_rcd_1632986756263_92728>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public catalogue descriptor only. Acknowledgement, order and consent dates are distinct. Project GFA is proposed and not as-built. No raw redistribution, asset identity, model or commercial admission.
