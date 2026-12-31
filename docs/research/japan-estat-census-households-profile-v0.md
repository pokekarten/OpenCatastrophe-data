<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->
# Japan 2020 Census household structure, offline profile

The [Statistics Bureau e-Stat Table 19-4](https://www.e-stat.go.jp/stat-search/files?stat_infid=000032142552&toukei=00200521) original XLSX was retrieved and validated. Its SHA-256 is `13226960da0f254db57774f146666c1d51443359aec3152bb85d1698dc7f181f`. The official [terms](https://www.e-stat.go.jp/en/terms-of-use) cover statistical data; original data bytes are not redistributed here. Run from the repository root:

```sh
python research_runners/japan_estat_census_households_profile_v0.py /path/to/households.xlsx
OPENCAT_JAPAN_ESTAT_CENSUS_ORIGINAL=/path/to/households.xlsx python -m unittest tests.test_japan_estat_census_households_profile_v0
```

Actual 19,650 source geography/tenure rows, 1,965 distinct geographic roles, 183,188 numeric household entries and 170,512 dash entries (preserved null, not silently zero). National ordinary households 55,704,949; 54,953,523 living in housing. Kumamoto prefecture 716,740 ordinary households, of which 706,446 live in housing and 448,341 in detached housing. Independent openpyxl extraction agreed with the raw XML count and selected totals.

The original is a census of ordinary **households**, not building counts, values or insured properties. Apartment building height and occupied floor are overlapping classifications; ward and municipality roles are hierarchical. No implied earthquake exposure or economic loss, no model-input admission. Source-specific parser rejects wrong original hashes, formulas, duplicate identities and invalid numeric representations; does not require external packages.

## 2025 census edition (same parser)

[Table 24-4 original](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040506530&fileKind=0), SHA-256 `24be0333f55a928b37dcdb713f18c336dc61754efb7f81ac2959e17676e3da45`, effective 2025-10-01; released 2026-09-29. The changed header location is explicitly selected by edition, not guessed from data.

```sh
python research_runners/japan_estat_census_households_profile_v0.py /path/to/2025.xlsx --year 2025
OPENCAT_JAPAN_ESTAT_CENSUS_2025_ORIGINAL=/path/to/2025.xlsx python -m unittest tests.test_japan_estat_census_households_profile_v0
```

19,610 source rows / 1,961 geography roles, 184,864 numeric entries and 168,116 dashes. Ordinary households national 57,181,619; Kumamoto 734,612 (721,859 in housing; 451,715 detached-house, 258,042 apartment households). The 2020 edition remains the default and the original output is unchanged. These are separate source snapshots, not interpolated asset values. No raw workbook redistribution or model approval.
