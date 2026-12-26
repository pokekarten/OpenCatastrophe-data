<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Source review: World Bank GFDD historical insurance premium/GDP

- Review date: **2026-12-26**
- Admission state: **metadata only**
- Manifest: `manifests/worldbank.gfdd.insurance-premium-gdp.v2022.json`
- Provider: World Bank; GFDD API source 32 (not WDI source 2).
- Product vintage: 2022-09-23; historical data through 2021.

## Current role

The accepted metadata identifies a national premium/GDP market-depth
research input, not an insured asset or direct risk-model parameter.
The exact two previously collected response fixtures are routed through
the existing GFDD parser into separate source-sample review candidates.
This establishes an explicit product identity distinct from GDP/WDI.
As of this review, no source registration or sample has been written to the database
under this manifest.

## Source scope and exact receipts

The [prior original-response receipt](../../research_runners/GFDD_INSURANCE_PREMIUM_SAMPLE.md)
records both original response URLs, retrieval times, individual SHA-256s
and 2,025 / 2,061 byte lengths for life GFDD.DI.09 and nonlife GFDD.DI.10.
Both were reported as World Bank source32, lastupdated 2022-09-23.
Requested IND/JPN/THA 2019–2022: each exact response has four observed
numeric values, five explicit nulls and three omitted requested 2022 cells.
Preserve these distinct states; an omitted cell is not a provider observation.

## Rights and separate scientific boundary

The [World Bank GFDD catalog](https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development)
identifies the publisher's derived dataset as CC BY 4.0. The
[life](https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.09)
and [nonlife](https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.10)
glossaries credit Swiss Re Sigma reports and GDP from WDI. Attribute the
World Bank GFDD and those original contributors, indicate transformations
and observe the World Bank [terms](https://data.worldbank.org/summary-terms-of-use).
As of this review, no right to separately acquired Sigma reports or WDI data is inferred.

This canonical manifest clears **metadata only**. It deliberately has no
single raw/derived artifact identity for the two separate responses.
The broad raw-sample audit therefore **must remain blocked**
(`raw_redistribution_not_in_scope`); that is consistent with the existing
exact #1909 fixture-specific review and does not revoke it or broaden it.
The optional research-sample exporter reuses those already retained bytes
without new raw acquisition or a persistence permission. Separate review is
required before database insertion; neither model input nor scientific
admission follows from this metadata registration.

The national ratio uses reported premium volume over GDP in percentage
units. Its dates, denomination and reported precision are preserved; no
current-market estimate, gross written premium identity from another
provider, insurance coverage, asset exposure, insurer-level portfolio,
loss or risk frequency is implied.
