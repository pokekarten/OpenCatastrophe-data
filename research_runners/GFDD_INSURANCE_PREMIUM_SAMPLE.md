<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Historical GFDD insurance premium volume / GDP

**Source intake only.** Official World Bank Global Financial Development
Database (source ID32), life GFDD.DI.09 and nonlife GFDD.DI.10.
The [GFDD publisher catalog](https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development)
describes its September 2022 release through 2021; the
[successor FinData FAQ](https://data.worldbank.org/collections/findata/about-faq)
confirms that GFDD was discontinued thereafter. This is historical
data only, not a current country premium/coverage/market share.

Provider definitions:
[life](https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.09)
and
[nonlife](https://databank.worldbank.org/metadataglossary/global-financial-development/series/GFDD.DI.10).
The ratio is premium volume over GDP, in percentage units. The
provider describes direct premiums earned for property/casualty or
received for life/health in the previous calendar year, with premium
data from Swiss Re Sigma and GDP in USD from World Development
Indicators. Keep the API's reported year label, not a separately
inferred policy period or year shift. Do not conflate with a gross
written premium ratio from another provider, total insurance coverage,
insured-value exposure, density, price or claim amount.

Requested three country codes (IND/JPN/THA), annual 2019–2022.
Two direct official API HTTP 200 responses (World Bank):
- [Life](https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/GFDD.DI.09?date=2019:2022&format=json&per_page=100&source=32):
  2,025 bytes, SHA-256
  56ffbf5dac994cc0532965ded2b1144a7e719e37bfc001e7119d6ceafaa9d02b,
  retrieved 2026-12-26 02:30:38 UTC.
- [Nonlife](https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/GFDD.DI.10?date=2019:2022&format=json&per_page=100&source=32):
  2,061 bytes, SHA-256
  d48766b6d0298b615c98f3f779c3758cddf093968ca1efdeca0691216598fc6c,
  retrieved 2026-12-26 02:31:03 UTC.

Each response declares source32, lastupdated 2022-09-23, one page
and nine observations, 2019–2021. Neither returns a 2022 row.
For **each** indicator:
- Four numeric observations (Japan and Thailand in 2019 and 2020).
- Five explicitly supplied JSON null values: India all three years,
  and Japan and Thailand in 2021.
- Three requested 2022 country/year cells omitted from this response.
  This is a separate derived availability state, not an invented
  source observation or reported zero.

Both exact responses are preserved unchanged via lossless base64.
The observed numbers preserve source precision; display decimal
metadata 1 is not applied as a rounding rule. Source unit is empty
and observation status is empty; percentage unit comes from the
provider definition, not inferred from the number. Explicit zero
would be known (tested), not missing. No unobserved cell is filled.

| 2020 source percentage | Life | Nonlife |
|---|---:|---:|
| Japan | 5.416317 | 1.661973 |
| Thailand | 3.174634 | 1.314624 |
| India | null | null |

These sparse historical observations are not proof of the full
market or coverage of risks, and no country aggregate or combined
market shares are estimated. Lastupdated is dataset vintage, not
an exact historic publication time or evidence of what an insurer
knew. No second successful same-response live retrieval is claimed.

Attribution: The World Bank: Global Financial Development Database:
premium source Sigma Reports, Swiss Re; GDP source World Development
Indicators. The publisher catalog expressly licenses the **derived
GFDD dataset** CC BY 4.0; the two indicator metadata pages identify
the original data providers and show no separate restriction. This
does not license separate original Swiss Re publications or data.
The [World Bank summary terms](https://data.worldbank.org/summary-terms-of-use)
and additional mandatory terms apply, including source attribution
and no endorsement. Raw response bytes/metadata remain unchanged;
availability labels are an explicit local transform.

The existing shared World Bank indicator parser now accepts an
explicit source ID and nonnegative exact-decimal kind; pre-existing
WDI source2, integer GDP/population and signed CPI behavior is unchanged.
New tests cover the exact two responses and omitted/null distinctions,
known zero, negative/nonfinite/bool/text, foreign indicator/role,
wrong vintage, duplicate and missing/shifted date. Existing WDI tests
still pass. Normal and optimized replay output SHA-256
25805730407c31e6b1cda6a0e5e6f4e72b6ccd85b91bbb8aa6415ead9b31b481.

Offline:
```sh
python -m research_runners.gfdd_insurance_premium_sample_v0
python -O -m research_runners.gfdd_insurance_premium_sample_v0
python -m unittest discover -s tests -p 'test_gfdd*' -v
python -O -m unittest discover -s tests -p 'test_gfdd*' -v
python -m unittest discover -s tests -p 'test_wdi*' -v
python -O -m unittest discover -s tests -p 'test_wdi*' -v
```

## Canonical product and review-only research sample candidates

The local canonical product ID is `worldbank.gfdd.insurance-premium-gdp.v2022`
(`manifest:worldbank.gfdd.insurance-premium-gdp.v2022` in source_record).
It is separate from WDI and distinct from the provider source ID 32. The
[metadata-only source manifest](../manifests/worldbank.gfdd.insurance-premium-gdp.v2022.json)
does not claim one combined original artifact hash or promote the already
recorded two fixture-specific rights beyond their own reviewed scope.

```sh
python -B -m research_runners.gfdd_insurance_premium_sample_v0 --registry-candidates
```

The optional command reuses the exact original parser and outputs two
separate source_sample_v0 **review candidate** rows (one per response/digest).
It binds the local source ID to the exact manifest SHA, retains provider ID 32,
indicator, original URL/date/digest and all three availability states.
It does not execute SQL, register the source, approve a model input or
authorize a new raw-data copy. A later independently authorized ingestion
owner must verify the source_record key and manifest, allocate sample IDs,
calculate sample_sha256 from canonical PostgreSQL JSONB, and verify readback.
No offline hash is presented as that database canonical hash.
