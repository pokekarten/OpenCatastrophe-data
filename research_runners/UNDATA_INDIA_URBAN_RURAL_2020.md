<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# UNdata India urban/rural population context, 2020

This is a source-backed demographic context from UNdata's Demographic
Statistics Database, table 1, “Population by sex and urban/rural residence.”
The country filter is UNdata code `356` (India). The exact country-filtered
CSV export includes 456 records; the selected records are 2020, Both Sexes,
for Urban, Rural, and a separate Total record. No regional aggregate rows are
included.

The source response is stored losslessly as base64 at
`fixtures/undata_india_urban_rural/undata-pop-table1-india-export.zip.b64`.
The original ZIP is 6,132 bytes, SHA-256
`231ff9f38afd49580716151635ea17a4ba1fed1677ff2691f64e778a1ac52f03`. Its
single CSV member is `UNdata_Export_20261226_083919198.csv`, 64,598 bytes,
SHA-256 `9404dec045076df5f5c02cb79eda0e1a23997f5fd02516d6673ec5f6e336a0a4`.

| Record | Year | Source year | Value (persons) | Record type | Reliability |
| --- | ---: | ---: | ---: | --- | --- |
| Urban | 2020 | 2021 | 463049000 | Estimate - de facto | Final figure, incomplete/questionable reliability |
| Rural | 2020 | 2021 | 890329000 | Estimate - de facto | Final figure, incomplete/questionable reliability |
| Total (separate source row) | 2020 | 2021 | 1353378000 | Estimate - de facto | Final figure, incomplete/questionable reliability |

All three source records carry footnote 1, which says the figures include the
Indian-held part of Jammu and Kashmir and notes the final status is
undetermined, and footnote 2, which says the data are projections based on the
2011 Population Census. The output preserves the exact source year, reliability
label, record type, and footnote text. `Estimate - de facto` is retained as an
estimate; it is not relabeled as an observed measurement. The Total is kept as
its own source row. No new total is calculated and no values are reconciled to
another source vintage.

Urban and Rural are national statistical labels in this source, not a
harmonized geospatial built-up classification. These population counts are
national context only; they are not buildings, building stock, TIV, insured
exposure, hazard, vulnerability, or loss.

## Reuse and attribution

UNdata's [published conditions of use](https://data.un.org/Host.aspx?Content=UNdataUse)
permit its data and metadata to be copied and further distributed with UNdata
cited as the reference. Attribution: “Source: UNdata, United Nations Statistics
Division, Demographic Statistics Database, Population by sex and urban/rural
residence (table 1), India, accessed 2026-12-26.” See the
[official India table](https://data.un.org/Data.aspx?d=POP&f=tableCode%3A1%3BcountryCode%3A356)
and [UNdata terms](https://data.un.org/Host.aspx?Content=UNdataUse). The source
fixture and deterministic output have source-specific
`LicenseRef-UNdata-Attribution` SPDX sidecars.

The reader is shared with the merged Brazil table 1 consumer; its Brazil
artifact remains byte-for-byte pinned. Run the focused tests in normal and
optimized Python:

```sh
python -m unittest tests/test_undata_india_urban_rural_2020_v0.py -v
python -O -m unittest tests/test_undata_india_urban_rural_2020_v0.py -v
python -m unittest tests/test_undata_brazil_urban_rural_2020_v0.py -v
python -O -m unittest tests/test_undata_brazil_urban_rural_2020_v0.py -v
```
