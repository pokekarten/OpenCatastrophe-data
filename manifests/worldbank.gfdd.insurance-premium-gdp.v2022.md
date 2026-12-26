<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: manifests/worldbank.gfdd.insurance-premium-gdp.v2022.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Dataset manifest: `worldbank.gfdd.insurance-premium-gdp.v2022.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Dataset id:** worldbank.gfdd.insurance-premium-gdp.v2022

**Provider:** World Bank

**Product name:** Global Financial Development Database (GFDD), life/nonlife insurance premium volume to GDP

**Version or release:** 2022-09-23

**Canonical source:** <https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development>

**Retrieved at:** 2026-12-26T02:31:03Z

**Retrieval query or filters:** Historical World Bank API source=32 (not WDI source=2), IND/JPN/THA annual 2019-2022 requested, 2019-2021 returned. Separate already preserved 2026-12-26 HTTP 200 fixtures: https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/GFDD.DI.09?date=2019:2022&amp;format=json&amp;per_page=100&amp;source=32 ; fixtures/worldbank_gfdd_insurance_premium/jpn-ind-tha-gfdd-di09-2019-2022.json.b64, original 2025 bytes SHA-256 56ffbf5dac994cc0532965ded2b1144a7e719e37bfc001e7119d6ceafaa9d02b at 02:30:38Z; https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/GFDD.DI.10?date=2019:2022&amp;format=json&amp;per_page=100&amp;source=32 ; fixtures/worldbank_gfdd_insurance_premium/jpn-ind-tha-gfdd-di10-2019-2022.json.b64, original 2061 bytes SHA-256 d48766b6d0298b615c98f3f779c3758cddf093968ca1efdeca0691216598fc6c at 02:31:03Z. Each contains four known, five explicit null and three omitted requested 2022 cells; no additional source retrieval. The manifest dataset_id is local canonical registry identity, not an official World Bank dataset identifier.

**Access class:** open

**Modelling layer:** other

**Intended use:** Bounded historical national premium/GDP reference for market-depth research only, retaining life/nonlife indicator, country, reported year, version, observation availability and provenance. Not insurance penetration in terms of actual insured assets or policy coverage, premium pricing, insurer market share, portfolio TIV, loss, risk frequency or current market coverage.

**Raw artifact:** `null`

**Derived artifact:** `null`

## Licensing

**Status:** verified

**Spdx expression:** CC-BY-4.0

**Licence name:** Creative Commons Attribution 4.0 International (World Bank published GFDD dataset only)

**Terms reference:** <https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development>

**Terms reviewed at:** 2026-12-26T03:44:13Z

**Terms version or date:** 2026-12-26 catalog and indicator metadata review (2022-09-23 data vintage)

**Terms content sha256:** `null`

**Commercial use status:** allowed

**Attribution requirements:** Cite World Bank Global Financial Development Database; premium source Sigma Reports, Swiss Re; GDP source World Development Indicators. Attribute the source, indicate changes and avoid suggesting endorsement. See https://data.worldbank.org/summary-terms-of-use and indicator definitions https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.09 and https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.10 .

**Share alike or derivative requirements:** CC BY 4.0 applies to the publisher's derived GFDD dataset, not independent original third-party material. Attribution, licence link and changes required; no general source approval.

**Notes:** The provider catalog identifies GFDD as publicly accessible under CC BY 4.0. This is not a licence for separate original Swiss Re Sigma reports/market data or WDI beyond their respective rights. The two indicator-specific original API receipts remain separately bound.

## Redistribution

**Status:** allowed

**Scope:** metadata_only

**Conditions:** This registration authorizes metadata only and preserves the separate existing exact Git fixture rights review. No new raw/derived asset publication, broader product download, or scientific/model admission. Two independently hashed research-sample candidates are staged for review, not inserted or approved.

## Privacy

**Personal data status:** none

**Confidential or proprietary status:** none

**Notes:** Published national indicator aggregates only; no insurer/individual-level records.

## Spatial

**Crs:** `null`

**Extent:** Global product; exact bounded sample only IND/JPN/THA country aggregates, no geometry or finer exposure attribution.

## Temporal

**Extent:** GFDD September 2022 release, discontinued afterward; 2019–2022 request, 2019–2021 returned labels, no 2022 source observations. Exact publication timestamp not established; 2022-09-23 lastupdated is dataset vintage.

## Variables and units

### Item 1

**Name:** GFDD.DI.09

**Unit:** percent of GDP

**Description:** Life insurance premium volume / GDP; preserve provider year label, no inferred policy year shift, exact decimal not rounded to display precision.

### Item 2

**Name:** GFDD.DI.10

**Unit:** percent of GDP

**Description:** Nonlife insurance premium volume / GDP; same reported-year and exact precision boundary.


**Transformation:** `null`

## Review

**Status:** approved_metadata_only

**Reviewed at:** 2026-12-26T03:44:13Z

**Reviewer:** OpenCatastrophe source audit

**Notes:** Canonical source metadata only. No single raw_artifact/derived_artifact identity claimed for the pair; exact two sample URL, byte size, SHA and fixture path above remain separate and are independently checked by existing GFDD parser. Prior exact public fixture evidence \#1909, no new source acquisition or live registry/sample write. Source key intended manifest:worldbank.gfdd.insurance-premium-gdp.v2022; sample candidates require independent registration/review; no source or model admission.
