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
