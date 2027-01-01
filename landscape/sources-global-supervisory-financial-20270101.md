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

**Entries:** 10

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
