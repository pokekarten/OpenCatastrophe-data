<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-global-supervisory-financial-20270101.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-global-supervisory-financial-20270101.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2027-01-01`  
**Purpose:** Non-admission source family discovery and prior Globus evidence reconciliation for insurance balance, premium, reserves, capital and reinsurance reporting across regions, years and risks.

**Entries:** 22

## OSFI PC1 P&amp;C Core Financial Statement Return

**Candidate ID:** `ca.osfi.pc1.core-financial-statement`  
**Provider:** OSFI Canada  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `canada`, `financial_statements`  
**Spatial scope:** Canada federal P&amp;C reporting roles  
**Temporal scope:** Q4 2023–25 and Q3 2026 selected original-derived roles; broader availability  
**Resolution / granularity:** company code, fiscal quarter, DPA; balance stock vs comparative flow  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `stock_flow_reconciliation`  
**Access hint:** `verified_prior_globus_original_derived_receipt_not_raw_or_model_admission`  
**Authoritative source:** <https://open.canada.ca/data/en/dataset/4c6c515f-7c44-4bb6-ab56-c5f79f75f705/resource/d4c1d98d-c19e-4730-ab2d-6e64160351a7>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** observed original-derived previous receipt #2002. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## OSFI PC3 P&amp;C Supervisory Annual Return

**Candidate ID:** `ca.osfi.pc3.supervisory-annual`  
**Provider:** OSFI Canada  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `canada`, `reserving`  
**Spatial scope:** Canada federal P&amp;C reporting roles  
**Temporal scope:** 2023–25 actual prior source receipts; all earlier years to inspect  
**Resolution / granularity:** ID, quarter, DPA, reporting basis P6035/P9335, line; reserve development, gross and recoveries  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `reserve_development_context`  
**Access hint:** `verified_prior_globus_original_derived_receipt_not_raw_or_model_admission`  
**Authoritative source:** <https://open.canada.ca/data/en/dataset/4c6c515f-7c44-4bb6-ab56-c5f79f75f705/resource/c046ea03-a121-470d-bd23-20a4d7fd7b20>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** observed original-derived previous receipt #2002/#2130. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## OSFI PC2 P&amp;C Supervisory Quarterly Return

**Candidate ID:** `ca.osfi.pc2.supervisory-quarterly`  
**Provider:** OSFI Canada  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `canada`, `financial_statements`  
**Spatial scope:** Canada federal P&amp;C reporting market  
**Temporal scope:** active quarterly, October2026 catalogue; actual scope unknown  
**Resolution / granularity:** institution/fiscal quarter/DPA; API cap1000, no bulk download  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `stock_flow_reconciliation`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://open.canada.ca/data/en/dataset/4c6c515f-7c44-4bb6-ab56-c5f79f75f705/resource/1d3afc80-6482-4b27-93e9-91127825232f>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** publisher metadata. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## OSFI PC4 Minimum Capital Test / BAAT

**Candidate ID:** `ca.osfi.pc4.capital-test`  
**Provider:** OSFI Canada  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `canada`, `capital`  
**Spatial scope:** Canada federal P&amp;C reporting market  
**Temporal scope:** active quarterly; historical scope to verify  
**Resolution / granularity:** institution/fiscal quarter/DPA/capital scope  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `capital_and_solvency_context`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://open.canada.ca/data/en/dataset/4c6c515f-7c44-4bb6-ab56-c5f79f75f705/resource/2658af9f-0676-4d61-8e49-fc8fa612bc69>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** publisher metadata. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## SUSEP accounting statements OData

**Candidate ID:** `br.susep.informacoescontabeis.odata`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `brazil`, `financial_statements`  
**Spatial scope:** Brazil insurance/reinsurance entity reporting  
**Temporal scope:** year parameter; historical extent to verify  
**Resolution / granularity:** CNPJ/month/template/CMPID; stock/flow, currency and reporting scope  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `stock_flow_reconciliation`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://dados.susep.gov.br/olinda/servico/informacoescontabeis/versao/v1/documentacao>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indexed official documentation, source original access not yet verified. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## SUSEP technical provisions OData

**Candidate ID:** `br.susep.provisoes.odata`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `brazil`, `reserving`  
**Spatial scope:** Brazil insurance/reinsurance/pension separate  
**Temporal scope:** year parameter, month reference  
**Resolution / granularity:** CNPJ/month/line/provision, BRL stock  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `reserve_development_context`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://dados.susep.gov.br/olinda/servico/provisoes/versao/v1/documentacao>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indexed official documentation, source original access not yet verified. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## SUSEP technical operating premium/reinsurance revenue OData

**Candidate ID:** `br.susep.receitasoperacionais.odata`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `brazil`, `underwriting`  
**Spatial scope:** Brazil insurance/reinsurance separate markets  
**Temporal scope:** year parameter, month reference  
**Resolution / granularity:** CNPJ/month/line BRL flow, source basis to verify  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `premium_loss_ratio_context`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://dados.susep.gov.br/olinda/servico/receitasoperacionais/versao/v1/documentacao>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indexed official documentation, source original access not yet verified. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## SUSEP technical operating expense incurred loss OData

**Candidate ID:** `br.susep.despesasoperacionais.odata`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `brazil`, `claims`  
**Spatial scope:** Brazil insurance/reinsurance separate markets  
**Temporal scope:** year parameter, month reference  
**Resolution / granularity:** CNPJ/month/line BRL incurred loss, no event attribution  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `incurred_claims_context`  
**Access hint:** `official_public_metadata_original_retrieval_pending`  
**Authoritative source:** <https://dados.susep.gov.br/olinda/servico/despesasoperacionais/versao/v1/documentacao>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indexed official documentation, source original access not yet verified. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## CNSF individual institution financial files 2025–26

**Candidate ID:** `mx.cnsf.financial-institutions.2025-26`  
**Provider:** CNSF Mexico  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `mexico`, `financial_statements`  
**Spatial scope:** Mexico supervised insurers and mutuals  
**Temporal scope:** FY2025/Q1/Q2 2026 catalogue; full year availability later  
**Resolution / granularity:** institution/report date, market type, financial statement fields  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `stock_flow_reconciliation`  
**Access hint:** `public_catalogue_website_403_prior_evidence_source_access_pending`  
**Authoritative source:** <https://www.datos.gob.mx/es/dataset/instituciones_sociedades_mutualistas>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** existing registry access 403; indexed catalogue only. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## CNSF underwriting and financial income statement data

**Candidate ID:** `mx.cnsf.revista-underwriting-financial.csv`  
**Provider:** CNSF Mexico  
**Categories:** `insurance`, `reinsurance`, `financial`, `regulation`, `mexico`, `underwriting`  
**Spatial scope:** Mexico insurance reporting entities  
**Temporal scope:** reporting date field, actual years unknown  
**Resolution / granularity:** institution/date; gross/ceded/retained premium, non-proportional claims recoveries  
**Potential roles:** `insurer_financial_state`, `historical_reporting_market_context`, `reinsurance_context`, `premium_loss_ratio_context`  
**Access hint:** `public_catalogue_website_403_prior_evidence_source_access_pending`  
**Authoritative source:** <https://www.datos.gob.mx/dataset/revista_actualidad_seguros_fianzas/resource/062227f4-d952-492d-b811-02494164d967/view/5fa36641-6036-4bde-b316-8fe8df97073e>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** indexed source fields only; no confirmed original access. Reuse the same reporting-market/currency/date/ID pattern across APRA, CBI, OSFI, SUSEP and CNSF; line and primary/reinsurance scope explicit. No actual treaty, cash, event or group inference.

## SUSEP AutoSeg vehicle insurance exposure and loss statistics

**Candidate ID:** `br.susep.autoseg`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `economic`  
**Spatial scope:** Brazil, insurer and state reporting scope where available  
**Temporal scope:** Publisher indicates 2006H2 onward; actual years to verify  
**Resolution / granularity:** aggregated vehicle model/category, region, premium, insured sum, exposure, counts and indemnities  
**Potential roles:** `historical_portfolio_exposure_constraint`, `premium_claims_by_line_constraint`, `reinsurance_context`  
**Access hint:** `prior_provider_indexed_metadata_original_access_blocked`  
**Authoritative source:** <https://www2.susep.gov.br/menuestatistica/autoseg/principal.aspx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 503 official page; no actual file; only nonpersonal aggregate roles. Discovery only; no actual data admission, no original or commercial rights inferred. Preserve stock/flow, reporting cohorts, geography and direct/inward separately; no actual portfolio, contract or payment assignment.

## SUSEP comprehensive property insurance reporting metadata

**Candidate ID:** `br.susep.compreensivo`  
**Provider:** SUSEP Brazil  
**Categories:** `insurance`, `reinsurance`, `financial`, `economic`  
**Spatial scope:** Brazil, insurer and state reporting scope where available  
**Temporal scope:** Annual reporting definition (2023 manual), actual vintages and public aggregate products pending  
**Resolution / granularity:** coverage/class/state and policy/item schema; no confidential/personal or individual data acquisition  
**Potential roles:** `historical_portfolio_exposure_constraint`, `premium_claims_by_line_constraint`, `reinsurance_context`  
**Access hint:** `prior_provider_indexed_metadata_original_access_blocked`  
**Authoritative source:** <https://dadosabertos.susep.gov.br/dadosabertos/compreensivo/Dados_Compreensivo.pdf>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 503 official PDF; indexed source documentation only; public aggregate access must be verified. Discovery only; no actual data admission, no original or commercial rights inferred. Preserve stock/flow, reporting cohorts, geography and direct/inward separately; no actual portfolio, contract or payment assignment.

## Hong Kong IA individual general business statistics (pre RBC)

**Candidate ID:** `hk.ia.general-insurance-individual-statistics.pre-rbc`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `reinsurance`, `financial`, `economic`  
**Spatial scope:** Hong Kong reporting market, direct and inward/offshore scopes separate  
**Temporal scope:** 2017, 2022, 2023 official indexed pages; other historical years pending  
**Resolution / granularity:** G19 underwriting, G20 gross/net premiums, G21 gross/net claims paid, G22 reserves; insurer and class of business  
**Potential roles:** `historical_portfolio_exposure_constraint`, `premium_claims_by_line_constraint`, `reinsurance_context`  
**Access hint:** `prior_provider_indexed_metadata_original_access_blocked`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/market_4_2023.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 403 original pages and 2023 claims PDF; indexed publisher pages only; no source bytes. Discovery only; no actual data admission, no original or commercial rights inferred. Preserve stock/flow, reporting cohorts, geography and direct/inward separately; no actual portfolio, contract or payment assignment.

## Hong Kong IA 2024 RBC individual general business statistics

**Candidate ID:** `hk.ia.general-insurance-individual-statistics.rbc2024`  
**Provider:** Hong Kong Insurance Authority  
**Categories:** `insurance`, `reinsurance`, `financial`, `economic`  
**Spatial scope:** Hong Kong reporting market, direct and inward/offshore scopes separate  
**Temporal scope:** 2024 financial year-end Jul–Dec only for new reporting cohort, prior layout separately; next annual editions pending  
**Resolution / granularity:** Individual insurer direct/inward/offshore and line gross/net premiums, claims paid and liability  
**Potential roles:** `historical_portfolio_exposure_constraint`, `premium_claims_by_line_constraint`, `reinsurance_context`  
**Access hint:** `prior_provider_indexed_metadata_original_access_blocked`  
**Authoritative source:** <https://www.ia.org.hk/en/infocenter/statistics/market_4_2024.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** 403 official page and claims PDF; no original bytes; reporting regime cut not a market loss/change. Discovery only; no actual data admission, no original or commercial rights inferred. Preserve stock/flow, reporting cohorts, geography and direct/inward separately; no actual portfolio, contract or payment assignment.

## IRDAI General insurer register

**Candidate ID:** `in.irdai.general-insurer-register`  
**Provider:** Insurance Regulatory and Development Authority of India (IRDAI)  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `entity`  
**Spatial scope:** India regulatory reporting jurisdiction, not proof of group domicile or current contracts  
**Temporal scope:** Public register snapshot observed 2027-01-01; source effective date not specified  
**Resolution / granularity:** Published corporate role/name and registration identifiers where supplied; role type specific to the named list  
**Potential roles:** `regulatory_presence_observation`, `source_registration_identifier`, `portfolio_candidate`  
**Access hint:** `public_official_register_snapshot_scope_review_pending`  
**Authoritative source:** <https://irdai.gov.in/web/guest/list-of-general-insurers>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public corporate register role/label, not individual insurance coverage, effective licensing date, group identity, portfolio or actual reinsurance relationship. Source description only; no original file, personal data or commercial reuse admission.

## IRDAI Handbook Table 81 accepted reinsurance/retrocession premiums

**Candidate ID:** `in.irdai.handbook.reinsurance-accepted-premiums.table81`  
**Provider:** Insurance Regulatory and Development Authority of India (IRDAI)  
**Categories:** `insurance`, `reinsurance`, `financial`, `india`, `premium`  
**Spatial scope:** India reporting market; accepted premium reporting roles, not group domicile  
**Temporal scope:** Financial years 2017–18 through 2024–25 in two Handbook editions, captured 2027-01-01  
**Resolution / granularity:** Table 81 accepted reinsurance and retrocession premiums by reported reinsurer/branch, segment and fiscal year, INR crore  
**Potential roles:** `accepted_reinsurance_retrocession_premium_context`, `annual_market_reporting_constraints`, `historical_portfolio_constraints`  
**Access hint:** `public_official_handbook_download_archive_scope_review_pending`  
**Authoritative source:** <https://irdai.gov.in/handbook-of-indian-insurance>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Official source editions were located and aggregate fields checked. Preserve the fiscal year, reporting role, segment, blank cells and rounding/reconciliation differences; not actual legal entity, premium cash, event loss, treaty, or insured portfolio. Source description only; no original file or commercial reuse admission.

## IRDAI Life insurer register

**Candidate ID:** `in.irdai.life-insurer-register`  
**Provider:** Insurance Regulatory and Development Authority of India (IRDAI)  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `entity`  
**Spatial scope:** India regulatory reporting jurisdiction, not proof of group domicile or current contracts  
**Temporal scope:** Public register snapshot observed 2027-01-01; source effective date not specified  
**Resolution / granularity:** Published corporate role/name and registration identifiers where supplied; role type specific to the named list  
**Potential roles:** `regulatory_presence_observation`, `source_registration_identifier`, `portfolio_candidate`  
**Access hint:** `public_official_register_snapshot_scope_review_pending`  
**Authoritative source:** <https://irdai.gov.in/web/guest/list-of-life-insurers1>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public corporate register role/label, not individual insurance coverage, effective licensing date, group identity, portfolio or actual reinsurance relationship. Source description only; no original file, personal data or commercial reuse admission.

## IRDAI Reinsurer branches and Lloyd’s roles register

**Candidate ID:** `in.irdai.reinsurer-branch-register`  
**Provider:** Insurance Regulatory and Development Authority of India (IRDAI)  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `entity`  
**Spatial scope:** India regulatory reporting jurisdiction, not proof of group domicile or current contracts  
**Temporal scope:** Public register snapshot observed 2027-01-01; source effective date not specified  
**Resolution / granularity:** Published corporate role/name and registration identifiers where supplied; role type specific to the named list  
**Potential roles:** `regulatory_presence_observation`, `source_registration_identifier`, `portfolio_candidate`  
**Access hint:** `public_official_register_snapshot_scope_review_pending`  
**Authoritative source:** <https://irdai.gov.in/web/guest/list-of-reinsurer-branches>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public corporate register role/label, not individual insurance coverage, effective licensing date, group identity, portfolio or actual reinsurance relationship. Source description only; no original file, personal data or commercial reuse admission.

## IRDAI Reinsurer register

**Candidate ID:** `in.irdai.reinsurer-register`  
**Provider:** Insurance Regulatory and Development Authority of India (IRDAI)  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `entity`  
**Spatial scope:** India regulatory reporting jurisdiction, not proof of group domicile or current contracts  
**Temporal scope:** Public register snapshot observed 2027-01-01; source effective date not specified  
**Resolution / granularity:** Published corporate role/name and registration identifiers where supplied; role type specific to the named list  
**Potential roles:** `regulatory_presence_observation`, `source_registration_identifier`, `portfolio_candidate`  
**Access hint:** `public_official_register_snapshot_scope_review_pending`  
**Authoritative source:** <https://irdai.gov.in/web/guest/list-of-reinsurers>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Public corporate register role/label, not individual insurance coverage, effective licensing date, group identity, portfolio or actual reinsurance relationship. Source description only; no original file, personal data or commercial reuse admission.

## IRDAI Handbook Table 82 and 82(A) market premium retention

**Candidate ID:** `in.irdai.handbook.net-premium-retention.table82`  
**Provider:** Insurance Regulatory and Development Authority of India  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `premium_retention`  
**Spatial scope:** India reporting market, not actual insured-risk territory  
**Temporal scope:** FY2015–16 to FY2024–25; official 2023–24 and 2024–25 Handbook editions  
**Resolution / granularity:** Table 82 segment-year combined market as published (% gross premium); 82(A) 2024–25 distinct reinsurer/non-life insurer reporting populations (% gross written premium)  
**Potential roles:** `market_premium_retention_prior`, `portfolio_constraint`, `reporting_population_comparison`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://irdai.gov.in/handbook-of-indian-insurance>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Do not equate gross premium and gross written premium denominators, different population or segment scope; percentage is market premium retention, not a treaty attachment or actual loss cession. XLSX fraction formatting must be accounted for. No original data redistribution or scientific admission asserted.

## IRDAI Handbook Table 83 net earned premium and net incurred claims

**Candidate ID:** `in.irdai.handbook.net-earned-incurred-claims.table83`  
**Provider:** Insurance Regulatory and Development Authority of India  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `premium`, `incurred_claims`  
**Spatial scope:** India reporting market and published reporting-population roles, not risk territory  
**Temporal scope:** Official 2023–24 and 2024–25 Handbook editions; historical fiscal-year rows as published  
**Resolution / granularity:** Reporting population, fiscal year and segment; net earned premium, net incurred claims and reported ratios with missing/zero denominators preserved  
**Potential roles:** `market_loss_ratio_constraint`, `portfolio_constraint`, `reporting_population_comparison`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://irdai.gov.in/handbook-of-indian-insurance>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Do not interpret incurred claims as paid event cash or named counterparty recovery; preserve published figures and independently recomputed ratios as separate roles. No original workbook rows reproduced or scientific/rights admission.

## IRDAI Handbook Table 84 underwriting experience of reinsurers

**Candidate ID:** `in.irdai.handbook.underwriting-experience.table84`  
**Provider:** Insurance Regulatory and Development Authority of India  
**Categories:** `insurance`, `reinsurance`, `regulation`, `india`, `underwriting`, `incurred_claims`  
**Spatial scope:** India reporting market and published reporting-population roles, not risk territory  
**Temporal scope:** Official 2023–24 and 2024–25 Handbook editions; historical fiscal-year rows as published  
**Resolution / granularity:** Reporting population, fiscal year, net earned premium, net incurred claims, commission and management expenses, premium deficiency and underwriting result; missing markers retained  
**Potential roles:** `reinsurance_market_underwriting_constraint`, `portfolio_constraint`, `reporting_population_comparison`  
**Access hint:** `official_public_report_reuse_scope_pending`  
**Authoritative source:** <https://irdai.gov.in/handbook-of-indian-insurance>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Compare Table 83 total-segment figures only within the same edition, fiscal year and literal reporting role. Differences and missing cells remain explicit; fiscal reporting scopes do not establish legal identity, actual treaty cash or event-level loss. No original workbook rows redistributed.
