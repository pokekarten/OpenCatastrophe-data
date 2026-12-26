<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Source review: CAA 2024 civil airport activity, ROC113 annual edition

- Review date: **2026-12-26**
- Admission state: **metadata only**
- Manifest: `manifests/tw.caa.airport-activity.table3.2024.json`
- Provider: Taiwan Civil Aviation Administration, Ministry of Transportation and Communications.
- Product: Table 3 airport-level civil activity, ROC113 (calendar 2024).

## Current role

This metadata identifies the historical annual-edition source for an
existing source-only civil activity consumer. It distinguishes archive
edition date, requested knowledge cutoff and period grain, and prevents
adding monthly flows to their published annual total. It supplies no
event-time inventory, economic valuation, policy exposure or loss model.

## Exact source and temporal scope

The [official catalog](https://data.gov.tw/dataset/31915) describes
airport movements, passengers and freight, with Open Government Data
License version 1.0. The [official CAA archive](https://www.caa.gov.tw/article.aspx?a=1736)
lists the ROC113 Jan–Dec files with last update **2025-02-04**.
This date is the verified archive edition date, not an exact intraday
publication timestamp or proof of the earliest available monthly data.

Previously retained independent publication formats were rehashed in
2026-12-26 research, using the original bounded replay:

- [XLS source](https://www.caa.gov.tw/FileAtt.ashx?id=36772&lang=1): 76,288 bytes,
  SHA-256 `70ba8c18777edb1a36dc8d9147357d9263c150a070ed233470fd3060fe8ae1f3`.
- [PDF source](https://www.caa.gov.tw/FileAtt.ashx?id=36771&lang=1): 331,704 bytes,
  SHA-256 `3475106f7e1f831c5c047bd65bc57c99d354938d2a31991c173590cfaed1b6c8`.

The bounded Hualien (RCYU) research replay independently compared 39
source fields (13 periods × three metrics) and reconciled published annual
totals to twelve monthly rows. Neither representation is another
independent airport or independent flow. Counts of aircraft and
passenger movements and freight metric tonnes are different dimensions;
passenger movements are not unique persons. PDF freight is display-rounded
relative to the spreadsheet; preserve the native spreadsheet precision.
Do not infer causal interruption or damages from adjacent-month differences.

At this **metadata review** no new original-source bytes were acquired
or copied to this repository. Original file hashes remain separate.
Earlier monthly editions were not verified in the bounded replay;
their existence or availability before the annual edition is unknown.
Before the pinned edition date, its values are not available for a
historical knowledge-cutoff calculation, even for earlier months.

## Rights and machine scope

The [Taiwan Open Government Data License version 1.0](https://data.gov.tw/en/license)
permits reuse including commercial adaptation, with the required source
attribution and no implication of endorsement. It is compatible with
CC BY 4.0, not a blanket approval of unrelated third-party data or
repository publication. Attribute CAA/MOTC, the civil-airport-activity
dataset and exact edition; identify any changes and preserve the
license notice.

The new source manifest is **metadata-only** and deliberately leaves
single raw and derived artifact fields null. The broad raw-sample
proposal audit therefore remains blocked
(`raw_redistribution_not_in_scope`), without invalidating previously
reviewed source-specific historical observations. This review does not
authorize a new raw copy, broad sample acquisition, database write, model
input, insured coverage or loss estimate. No earlier research sample is
overwritten; later, independently authorized source registration may
link an already retained research sample by exact source ID and hash.
