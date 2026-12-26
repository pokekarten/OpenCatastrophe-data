<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# UNdata Brazil urban/rural population context, 2020

This is a small, source-backed demographic context extracted from UNdata's
Demographic Statistics Database, table 1, “Population by sex and urban/rural
residence.” It preserves the official 2020 values for Brazil, both sexes, for
Urban and Rural areas. The source query is scoped to UNdata country filter code
`76` (Brazil); the output contains no aggregate rows.

The exact source response is stored losslessly as base64 in
`fixtures/undata_brazil_urban_rural/undata-pop-table1-brazil-export.zip.b64`.
The original ZIP is 4,362 bytes with SHA-256
`a1dc8437d36aba9f83507b1b4aedd3dcb8b2ab65da757d32059d6c3751752ed2`. Its
single original CSV member is 48,071 bytes with SHA-256
`5a9ebf4141922a7a2a28e371607c31f847de039c12371d1262f609ddde0b2fd8` and is
named `UNdata_Export_20261226_081457609.csv`.

The exact selected rows are:

| Area | Year | Sex | Source year | Value (persons) | Record type | Reliability |
| --- | ---: | --- | ---: | ---: | --- | --- |
| Urban | 2020 | Both Sexes | 2024 | 184379265.764216 | Estimate - de jure | Final figure, incomplete/questionable reliability |
| Rural | 2020 | Both Sexes | 2024 | 27376426.235784 | Estimate - de jure | Final figure, incomplete/questionable reliability |

UNdata's table notes identify these 2020 values as projections based on
Brazil and Federation Units for 2010–2060 and mark them unrevised. The reader
preserves these notes, the source-year field, the reliability label, and exact
decimal strings. It does not round counts or reconcile them to a separate
national total. The same 2020 export has a separate Total/Both Sexes de jure
estimate of 209164889 persons from source year 2026 (projection 2000–2070);
the two **2024** urban/rural values sum to 211755692.000000, a difference of
2590803.000000 persons. These are different source vintages and must not be
combined, reconciled by forced scaling, or substituted for a WDI total.
Footnote IDs refer to the exact export; the live HTML can assign different
numbers to the same notes. Urban and Rural are national statistical
categories here, not a harmonized geospatial built-up classification.

These population figures are national context only. They do not describe
buildings, building stock, TIV, insured exposure, hazard, vulnerability, or
loss.

## Reuse and attribution

UNdata's [published conditions of use](https://data.un.org/Host.aspx?Content=UNdataUse)
permit its data and metadata to be copied and further distributed when UNdata
is cited as the reference. Attribution: “Source: UNdata, United Nations
Statistics Division, Demographic Statistics Database, Population by sex and
urban/rural residence (table 1), Brazil, accessed 2026-12-26.” See the
[official table](https://data.un.org/Data.aspx?d=POP&f=tableCode%3A1%3BcountryCode%3A76)
and [UNdata terms](https://data.un.org/Host.aspx?Content=UNdataUse). The source
fixture and deterministic output carry the source-specific
`LicenseRef-UNdata-Attribution` annotation.

Run the focused tests in normal and optimized Python:

```sh
python -m unittest tests/test_undata_brazil_urban_rural_2020_v0.py -v
python -O -m unittest tests/test_undata_brazil_urban_rural_2020_v0.py -v
```
