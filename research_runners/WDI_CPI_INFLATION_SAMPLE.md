<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# World Bank WDI annual CPI inflation: India, Japan, Thailand

**Source intake only.** This is annual percentage change in national
consumer prices, not the CPI index level (FP.CPI.TOTL), claims inflation,
a repair/construction index, portfolio exposure, premium, loss, or forecast.
It can be joined by ISO3 country and observation year as contextual
macroeconomic input; any claim-cost mapping or period/currency adjustment
must be separately calibrated, identified and tested.

Exact official API retrieved 2026-12-26 UTC with HTTP 200:

```text
https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/FP.CPI.TOTL.ZG?date=2022:2025&format=json&per_page=100&source=2
```

One complete page, 12 observations for three countries × four years
(2022–2025), WDI source ID 2, API vintage `2026-12-16`. The exact 2,805
response-body bytes have SHA-256
`8cd6d0d50f9dc6966aafe35c316c60cb32ab99cd2f2c791fc902b7b4494535b3`
and are retained losslessly in
`fixtures/worldbank_wdi_cpi_inflation/jpn-ind-tha-fp-cpi-totl-zg-2022-2025.json.b64`.
Two subsequent connection attempts timed out; no independent second live
fetch is claimed. Future revisions must have a new source pin, not a
silent history replacement. No response headers/cookies retained in the
repository.

| Country | 2025 annual percent (source precision) |
|---|---:|
| IND | 2.39884954182294 |
| JPN | 3.17253034260247 |
| THA | -0.133634356480206 |

The signed negative number is genuine deflation, not missing data. All 12
observations in this pinned response are nonmissing. A native explicit
JSON null remains unknown and an absent value field fails validation.
The API unit is empty, with display decimal metadata 1; units come from
the indicator definition, not from guessing or rounding. The parser
preserves the exact decimal string alongside a JSON-serializable finite
numeric projection; no percent-to-rate conversion is performed.

The common prior WDI parser is extended with a typed country/year grid,
vintage, signed-decimal and display precision option. Existing USA
population/GDP one-country integer output and strict nonnegative
semantics are preserved. Actual pinned source and both previous samples,
identity, coverage, unit, duplicate, signed, zero/null, wrong type,
nonfinite and byte-mutation controls tested.

Attribution: The World Bank: World Development Indicators, Inflation,
consumer prices (annual %) (FP.CPI.TOTL.ZG): International Monetary Fund,
International Financial Statistics database; retrieved 2026-12-26.
The [indicator page](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG)
explicitly identifies the IMF source and CC BY 4.0. The
[World Bank open data terms](https://data.worldbank.org/summary-terms-of-use)
and [Data Catalog licenses](https://datacatalog.worldbank.org/public-licenses)
apply, including attribution and additional mandatory terms. The sample
contains only the public national series, no third-party microdata;
base64 is lossless transport, not an altered data product.

Run from repository root:
```sh
python -m unittest discover -s tests -p 'test_wdi_*' -v
python -O -m unittest discover -s tests -p 'test_wdi_*' -v
```
