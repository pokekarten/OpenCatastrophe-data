<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
# ACS housing-unit marginal validation

Use the [Census table-based summary files](https://www.census.gov/programs-surveys/acs/data/summary-file.html)
with the matching year and product label shell. B25024 describes units in structure and
B25034 describes year structure built. Both have housing units as their universe.
A county literal may be absent from the one-year product. Absence is not zero.

Offline runner:

```sh
python -m research_runners.us_acs_housing_marginals_v0 acsdt1y2025-b25024.dat ACS20251YR_Table_Shells.txt \
  --table B25024 --county 53063 --county 53003 \
  --data-sha256 37dc3d81e06d9e01137f310456b33785991900e0b5e2f16ad10f6e187845f989 \
  --shell-sha256 ff33ade0dad19e66d86027604bcef5f41bbfe1a77ac494735a9f36d693491799
```

The original files live under the Census [2024](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/)
and [2025](https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/) releases,
in data/1YRData and documentation. Local replay on four table files and two label shells
checked 16 complete county partitions across a fixed set of 11 Washington county identifiers;
seven smaller counties were absent in both products and both tables. Independent unit tests
are synthetic. No external raw data are committed.

| Edition | B25024 SHA256 | B25034 SHA256 | Label shell SHA256 |
|---|---|---|---|
| 2024 | 00680fe89713a9545184db0b3caa0347341d3ada6096d9f8be3bef0407fb6eb9 | fe810dcb17400109b127a7ff3852ec00d4aa37a6347f3f3846fe53dfd71d5725 | 2e4d8a460131be19ca06e87bb478e12ccb4dd44892369245049ee0e463454ad4 |
| 2025 | 37dc3d81e06d9e01137f310456b33785991900e0b5e2f16ad10f6e187845f989 | 358c86261da38cc3dd76d68d3c84bfa14348c3fabc2d631ff4e96da6889c608f | ff33ade0dad19e66d86027604bcef5f41bbfe1a77ac494735a9f36d693491799 |

This is a bounded structural receipt, not completeness, scientific validation, year
identity independent of the retrieval metadata, affected asset inventory, building
counts, replacement cost, or approval for model use. Counts and MOEs are separate;
type and age marginals must not be combined into an invented joint distribution.
