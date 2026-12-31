<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
# Census national PEP housing-stock and county geography validation

The [Housing Unit Estimates](https://www.census.gov/programs-surveys/popest/data/tables.html)
and matching [2024](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2024.html)
and [2025](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2025.html)
Gazetteer releases provide housing-unit counts and geographic identifiers, respectively.
The offline runner joins exact source county and state names, rejects duplicate or
missing keys, and checks every national housing-total column.

Local original replay used the following six files, outside Git. All are under the
Census [Population Estimates](https://www2.census.gov/programs-surveys/popest/tables/)
or [Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/) directories.

| Year | National housing workbook SHA256 | County Gazetteer ZIP SHA256 | State Gazetteer ZIP SHA256 |
|---|---|---|---|
| 2024 | f2e92cdc0d2951c3ece249a4837d00b959e113e440a172e2fb57ec6aba607833 | 3c337402b5c6e8d5aa26b4278ccf4edc8989f2683765b3ffbf22296cdb2df3a0 | 608678c4b1aee5bd7577d7ee8754763af5b9c662d44cef23f30fead56d9284ae |
| 2025 | a98bde3629dee32daa69d65e53a09100feb1eb93b9a2dfbf66b737d8577c31b6 | 4c90d0f805779923b5958ab13d0c1e9b99fe4932b786bfcf75dd739bb2dcb4ea | 5c0bb56f4824af366538d73bffd229e790d301356624302eeca24d09cf27ba30 |

Workbook paths are `2020-YYYY/housing/totals/CO-ESTYYYY-HU.xlsx`.
Gazetteer paths are `YYYY_Gazetteer/YYYY_Gaz_counties_national.zip` and
`YYYY_Gazetteer/YYYY_Gaz_state_national.zip`. Example:

```sh
python -m research_runners.us_pep_housing_geography_v0 CO-EST2025-HU.xlsx 2025_Gaz_counties_national.zip 2025_Gaz_state_national.zip \
  --year 2025 \
  --pep-sha256 a98bde3629dee32daa69d65e53a09100feb1eb93b9a2dfbf66b737d8577c31b6 \
  --county-sha256 4c90d0f805779923b5958ab13d0c1e9b99fe4932b786bfcf75dd739bb2dcb4ea \
  --state-sha256 5c0bb56f4824af366538d73bffd229e790d301356624302eeca24d09cf27ba30
```

Both releases had 3,144 exact county-equivalent joins; 13 national column sum
checks passed across the two editions. A leading-dot-only row filter drops
Benson County, North Dakota. The 2025 workbook totals 148,260,882 housing units
at July 1, 2025. Its Gazetteer uses pipe delimiters and fully qualified GEOIDs,
unlike the 2024 tab-delimited product. The 78 Puerto Rico Gazetteer geographies
are outside the workbook's coverage, not zero-count rows.

This is structural reconciliation, not confirmation of identical boundaries
between years, insured value, affected buildings or model admission. Housing
units are not building footprints. Revisions and changes between reference dates
are distinct. No raw external data or private source references are committed.
