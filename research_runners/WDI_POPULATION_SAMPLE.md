<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# World Bank WDI population sample (source intake only)

Exact API: `https://api.worldbank.org/v2/country/USA/indicator/SP.POP.TOTL?date=2022%3A2024&format=json&per_page=10`

One actual 699-byte response is stored as a reversible base64 encoding at
`fixtures/worldbank_wdi_population/usa-sp-poptotl-2022-2024.json.b64` with
SHA-256 `6e9ec9c290adc19e46ce4226d8d78a757368227b2eb0e697075818f65999af5b`.
It is World Development Indicators `SP.POP.TOTL`, USA national annual
population, years 2022–2024, API `lastupdated` 2026-12-16. The indicator is
in persons; it is not geolocated building exposure, insured value, hazard or
loss. This sample is a point-in-time API response; later API revisions may
change historical values and will fail the pin.

The response is licensed under World Bank dataset terms, CC BY 4.0 with
additional mandatory attribution terms. Attribution: “Source: World Bank,
World Development Indicators, Population, total (SP.POP.TOTL), accessed
2026-12-25.” See https://data.worldbank.org/summary-terms-of-use and
https://datacatalog.worldbank.org/public-licenses. The indicator page explicitly lists CC BY 4.0 and the provider sources (UN
Population Division, national statistical offices, Eurostat and UN Statistics
Division): https://data.worldbank.org/indicator/SP.POP.TOTL. No third-party microdata
is involved. The fixture is small and retained solely as permitted source
data with attribution.

The reader checks response hash, exact country/indicator and annual window,
unique years, and native empty-unit metadata. The complete page and explicit value field are mandatory. A JSON `null` remains unknown;
it is not converted to zero. Current three observations are nonmissing.
Source bytes do not establish national exposure or any claim/risk rate.

Run: `python -m unittest tests/test_wdi_population_sample_v0.py -v`.

Independent readback on 2026-12-25: 699 bytes from the exact official API URL,
byte-for-byte identical to the fixture. Three local tests in both normal and
optimized Python. This is an intake receipt, not a model calibration.

The .json.b64 fixture encodes the complete upstream byte sequence losslessly, including the original absence of a trailing newline. Decode with strict base64 before checking the exact original SHA-256. It is external source input, not a generated canonical JSON/Markdown projection.

## Kenya population and GDP reference

Two additional bounded World Bank API responses share the exact join key
`countryiso3code=KEN`, `date=2020`, and API `lastupdated=2026-12-16`:

- `SP.POP.TOTL` is 284 original bytes, SHA-256
  `de5077710f966dd8a9e8507a8183ec9eeadaaee1ddfc921419c82d4a646fe0da`, with
  52,217,334 persons.
- `NY.GDP.MKTP.CD` is 295 original bytes, SHA-256
  `456ef22d516df3ebd33770c0f10fad06ddcdf77c5157b34674258256827e32a8`, with
  100,657,505,750.545 current US dollars.

The lossless base64 fixtures are in `fixtures/worldbank_wdi_population/`.
WDI's response `unit` field is empty; units above come from the indicator
definitions, not a populated response unit. The joined source output keeps the
ISO3/year/indicator/unit/source hash for each measure. Both values are national
annual context, not geolocated exposure, insured value, hazard, loss, real GDP,
or purchasing-power-parity GDP. WDI explicit null remains missing; the parser
rejects an omitted value field and does not replace either with zero.

The checked joined reference output is
`research_runners/kenya_wdi_reference_2020.json`; its test rebuilds it from the
two original response fixtures and compares every field. Existing Globus
country exposure coverage uses `iso3`, year 2020, and `NY.GDP.MKTP.CD` for its
GDP availability key, so this source output can be joined on `KEN`/`2020` while
keeping national population and nominal GDP as separately typed measures.

World Bank dataset terms are CC BY 4.0 with the additional attribution terms
listed above. Attribution for both indicators is recorded in their adjacent
`.license` files. The join key `KEN`/`2020` and nominal current USD metric
`NY.GDP.MKTP.CD` match the existing Globus Atlas coverage reader's country/year
GDP convention; population remains a separate reference measure.
