<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# CWON 2024 produced capital, 2020

This is a compact country roster projected from the official World Bank
[CWON 2024 Country Tool](https://datacatalog.worldbank.org/search/dataset/0042066/wealth-accounting)
(151 countries). The downloaded workbook was 4,550,824 bytes, SHA-256
`b0e03e865c18783ec1ace8313ad201b5f4b54c5574b6a93260ab7daff32a2278`. The
workbook is not copied into this repository; the derived output records its
exact official URL, byte count, digest, release, and source field.

The output is [`cwon_produced_capital_2020_current_usd_v0.json`](../research/observations/cwon_produced_capital_2020_current_usd_v0.json).
It contains all 151 2020 rows from the workbook's `country` sheet, keyed by
the workbook's three-letter World Bank economy code. Country names are kept
exactly as published. Regional and income aggregates from other workbook
sheets are excluded. The `pk_cd` field is selected because the workbook
codebook maps it to series `NW.PCA.TO.IN.CD`, “Produced capital, including
urban land (current US$).”

The workbook's `country` sheet also has a `unit` column for its separate
`torn_real_pk` measure. That column says “Real chained 2019 US$”; it is not the
unit for `pk_cd`. This roster keeps the nominal current-US-dollar field and
does not substitute the real chained series. Source rows contain 151 observed
values, no explicit nulls, and no numeric zeros. The output schema and reader
keep null and numeric zero as distinct states for future source variants.

This is a national produced-capital stock valuation covering machinery,
buildings, equipment, and residential and nonresidential urban land. It is
not insured value, total insured value, policy coverage, or model-derived
exposure. It should not be joined to event losses as an insured denominator
without a separate supported mapping.

The World Bank Data Catalog lists the dataset as public under CC BY 4.0. The
derived JSON has an adjacent SPDX license sidecar. The source artifact and
the compact projection are independently pinned; the reader validates exact
projection bytes and source identity without fetching a source or running a
network request.

Focused local checks:

```sh
python -m unittest tests.test_cwon_produced_capital_2020_v0 -v
python -O -m unittest tests.test_cwon_produced_capital_2020_v0 -v
python -m unittest tests.test_check_projection_families -v
python -O -m unittest tests.test_check_projection_families -v
```
