<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# World Bank global GDP reference, 2020

This source-only reference contains WDI indicator `NY.GDP.MKTP.CD` for 2020.
Values are nominal GDP at current prices in current US dollars. They are kept
as exact decimal strings so the original response precision is preserved. The
join key is `country_iso3`, `year`, `indicator`, and `source_vintage`.

The output is a national annual economic indicator. It is not constant-price
real GDP and must not be treated as geolocated exposure, total insured value,
insured value, hazard, vulnerability, or loss.

## Pinned source and country identity

Exact API request:

`https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?date=2020&format=json&per_page=500`

The complete one-page response is 56,405 bytes, SHA-256
`ccc8bb28ab9bc05762946ed5dbc9a28593996ffcab12ff701a3b32af80e55ccd`, with
266 rows, WDI source id `2`, and `lastupdated` `2026-12-16`. A second bounded
readback matched byte-for-byte. The exact response is retained as a lossless
base64 fixture at
`fixtures/worldbank_wdi_gdp_current_usd/global-ny-gdp-mktp-cd-2020.json.b64`.

The country roster and aggregate classification reuse the exact catalog and
validator from the companion global population PR. This GDP change does not
copy the country catalog. Catalog records with `region.id == "NA"` are
aggregates and are excluded. Of 266 source rows, 217 are countries, 44 are
ISO3-coded aggregates, and 5 have blank ISO3 codes. The seven country rows
with explicit null are `ERI`, `GIB`, `MAF`, `PRK`, `SSD`, `VGB`, and `YEM`.
No country row is omitted. One more explicit null is in an excluded aggregate
row. There are no country values equal to zero in the actual response. Null
and omitted values remain distinct; a zero is retained as a measured zero.

The parser checks exact response hash, strict JSON fields, complete envelope,
source vintage, country identity, indicator/year, native unit metadata,
explicit value field, and finite nonnegative decimal values. It delegates
coded observation checks to the shared WDI validator and retains the original
decimal lexeme. The generated roster is
`research_runners/wdi_global_gdp_2020_v0.json`.

## Rights and attribution

World Bank WDI is published under CC BY 4.0 with additional mandatory
attribution terms. Attribution: “Source: World Bank, World Development
Indicators, GDP (current US$) (NY.GDP.MKTP.CD), accessed 2026-12-25.” Terms:
<https://data.worldbank.org/summary-terms-of-use> and
<https://datacatalog.worldbank.org/public-licenses>. Indicator details:
<https://data.worldbank.org/indicator/NY.GDP.MKTP.CD>. The small fixture
contains only the bounded official API response and is retained with required
attribution.

Run the focused tests in normal and optimized Python:

```sh
python -m unittest tests/test_wdi_global_gdp_2020_v0.py -v
python -O -m unittest tests/test_wdi_global_gdp_2020_v0.py -v
```
