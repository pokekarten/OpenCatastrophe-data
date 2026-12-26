<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# World Bank global population reference, 2020

This source-only reference contains the World Bank WDI `SP.POP.TOTL` indicator
for 2020. Its country output is keyed by `country_iso3`, `year`, `indicator`,
and `source_vintage`. It records national annual population in persons. It is
not geolocated exposure, total insured value, insured value, hazard,
vulnerability, or loss and must not be substituted for those quantities.

## Exact inputs and coverage

The two complete, bounded JSON responses are kept losslessly as base64 source
fixtures. The indicator request was
`https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=2020&format=json&per_page=500`;
its 53,602 original bytes have SHA-256
`a9a4ec44756f15a402770cb5503ecd2352b517e9267c15db0959b62e5ee5f95f`. The
World Bank API envelope reports one page, 266 rows, source id `2`, and WDI
`lastupdated` `2026-12-16`.

Country identity and aggregate classification use the pinned
`https://api.worldbank.org/v2/country?format=json&per_page=500` response. Its
113,954 original bytes have SHA-256
`ba006d57b1fb243ff5a6d13a9fd1283e0a758ab6750cc4159eebbd454a98b462`. The
catalog response has one page and 296 entries: 217 entries with `region.id`
other than `NA` (World Bank country/economy records) and 79 entries with `region.id == "NA"`
(aggregates). The indicator response has 217 country rows, 44 ISO3-coded
aggregate rows, and 5 additional aggregate rows with blank ISO3 codes. The
aggregate `WLD` row and every other aggregate are excluded from the output.
Here `country_iso3`/`country_iso2` preserve the World Bank catalogue codes,
including Kosovo `XKX`/`XK` (user-assigned, not officially assigned ISO 3166
codes). The 217 entries include economies and territories, not a verified
roster of 217 sovereign countries or worldwide exposure coverage.

All 217 catalog countries have one 2020 row. No country is omitted, and no
country row has an explicit null. The five blank-code group rows include one
explicit null, retained in the source bytes and counted as an excluded
aggregate null. All five blank ISO3 rows resolve via unique catalogue ISO2
identities to the aggregate entries HIC, LIC, LMC, INX, UMC, none also
present as coded rows. A blank code alone does not establish an aggregate.
No null is changed to zero. Original empty `unit` and native
`decimal: 0` fields are validated. The generated output is
`research_runners/wdi_global_population_2020_v0.json`.

The runner checks both exact source hashes and strict JSON keys, complete
single-page envelopes, response vintage, indicator, year, country ISO2/ISO3
identity, country-versus-aggregate classification, duplicate rows, explicit
value fields, nonnegative integer-or-null values, and native unit metadata. It
then calls the shared WDI observation validator for every ISO3-coded row. A
source response or catalog update requires deliberate review and a new pin.
Independent replay checked every one of the 217 emitted rows against the
retained original indicator/catalogue bytes and the complete unchanged output;
no new provider fetch was needed. Four focused tests in normal and optimized
Python include semantic blank-code and duplicate-aggregate rejection.

## Rights and attribution

World Bank WDI is published under CC BY 4.0 with the World Bank's additional
mandatory attribution terms. Attribution: “Source: World Bank, World
Development Indicators, Population, total (SP.POP.TOTL), accessed
2026-12-25.” Terms: <https://data.worldbank.org/summary-terms-of-use> and
<https://datacatalog.worldbank.org/public-licenses>. Indicator details and
provider notes: <https://data.worldbank.org/indicator/SP.POP.TOTL>. No
third-party microdata is included. The small fixtures preserve the complete
original API response bytes with the required source attribution.

Run the focused tests with:

```sh
python -m unittest tests/test_wdi_global_population_2020_v0.py -v
python -O -m unittest tests/test_wdi_global_population_2020_v0.py -v
```
