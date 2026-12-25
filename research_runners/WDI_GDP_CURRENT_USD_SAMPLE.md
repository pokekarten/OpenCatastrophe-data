<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# World Bank WDI GDP (current US$) sample (source intake only)

Exact API: `https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.CD?date=2022%3A2024&format=json&per_page=10`

The retained 723-byte API response is at
`fixtures/worldbank_wdi_gdp_current_usd/usa-ny-gdp-mktp-cd-2022-2024.json.b64`;
its SHA-256 is `fe13e9f5309a02204ea38fb1c61e0cace2004674df45f610a0f323f19f471058`.
It contains World Development Indicators `NY.GDP.MKTP.CD` for USA, annual
2022–2024, with API `lastupdated=2026-12-16`. The indicator is GDP at current
prices/current US dollars. It is not inflation-adjusted constant-price GDP,
subnational output, geolocated exposure, insured value or loss. A later API
revision must receive a new pin; this reader rejects changed bytes.

The World Bank Data Catalog terms are CC BY 4.0 with additional attribution
terms: <https://datacatalog.worldbank.org/public-licenses> and
<https://data.worldbank.org/summary-terms-of-use>. Attribution: “Source:
World Bank, World Development Indicators, GDP (current US$)
(NY.GDP.MKTP.CD), accessed 2026-12-25.” This small response is a permitted
attributed sample; no third-party microdata is included.

The WDI API's native `unit` string is empty; the unit above comes from the
provider's indicator definition, not inferred from numeric magnitude. API
`null` values remain unknown, not zero. The checked sample has three
nonmissing values. Nothing here establishes exposure or a catastrophe-loss
relationship.

Run: `python -m unittest tests/test_wdi_gdp_current_usd_sample_v0.py -v`.

Fixture is the lossless base64 of the exact source bytes. Dot independently retrieved 723 bytes matching the same digest. Both WDI indicators use the shared source validator from #1902, not duplicated logic.
The official indicator page identifies the CC BY 4.0 license and national
statistics/central banks, OECD national accounts and World Bank staff
estimates as data sources: https://data.worldbank.org/indicator/NY.GDP.MKTP.CD.
