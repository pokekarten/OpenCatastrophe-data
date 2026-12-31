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
