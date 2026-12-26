<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: manifests/tw.caa.airport-activity.table3.2024.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Dataset manifest: `tw.caa.airport-activity.table3.2024.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Dataset id:** tw.caa.airport-activity.table3.2024

**Provider:** Taiwan Civil Aviation Administration (CAA), Ministry of Transportation and Communications

**Product name:** Civil air transport airport activity by airport, Table 3, ROC113 annual edition

**Version or release:** ROC113 (2024) annual edition, archive dated 2025-02-04

**Canonical source:** <https://data.gov.tw/dataset/31915>

**Retrieved at:** 2026-12-26T04:11:33Z

**Retrieval query or filters:** Metadata review at 2026-12-26T04:11:33Z. Official archive https://www.caa.gov.tw/article.aspx?a=1736 lists ROC113 Jan-Dec, last update 2025-02-04. Earlier independently retained official spreadsheet https://www.caa.gov.tw/FileAtt.ashx?id=36772&amp;lang=1, 76288 bytes, SHA-256 70ba8c18777edb1a36dc8d9147357d9263c150a070ed233470fd3060fe8ae1f3; separate PDF https://www.caa.gov.tw/FileAtt.ashx?id=36771&amp;lang=1, 331704 bytes, SHA-256 3475106f7e1f831c5c047bd65bc57c99d354938d2a31991c173590cfaed1b6c8. Prior bounded airport-level research replay verified 39 cross-format values and three annual-monthly reconciliations for Hualien, RCYU. No source bytes newly acquired during this metadata registration; no combined artifact checksum. The exact archive edition is not asserted published at any earlier monthly date.

**Access class:** open

**Modelling layer:** other

**Intended use:** Historical observed civil airport-wide flow metadata for a dated, source-only activity consumer. Preserve annual versus monthly period grain and source availability; do not treat annual plus monthly as additive. Not an event-time physical asset inventory, hazard, actual interruption attribution, insured exposure, TIV, premiums, policy coverage, claim, loss frequency or loss severity.

**Raw artifact:** `null`

**Derived artifact:** `null`

## Licensing

**Status:** verified

**Spdx expression:** `null`

**Licence name:** Taiwan Open Government Data License, version 1.0

**Terms reference:** <https://data.gov.tw/en/license>

**Terms reviewed at:** 2026-12-26T04:11:33Z

**Terms version or date:** Open Government Data License version 1.0, CAA catalog and archive reviewed 2026-12-26

**Terms content sha256:** `null`

**Commercial use status:** allowed

**Attribution requirements:** Attribute Taiwan Civil Aviation Administration, Ministry of Transportation and Communications, civil air transport airport activity by airport, ROC113 annual edition; preserve the provider reference and license notice, identify any local transformations, and do not imply government endorsement. See https://data.gov.tw/dataset/31915 and https://data.gov.tw/license/ .

**Share alike or derivative requirements:** The version 1.0 license permits use including commercial adaptation with required attribution and is compatible with CC BY 4.0; do not treat this compatibility as a blanket third-party licence or a repository raw approval.

**Notes:** The official catalog lists the dataset under government open data license version 1.0. This metadata-only review is limited to historical civil activity publication and prior bounded source receipts; no rights transfer to other products, raw copies, model inputs or independent physical assets.

## Redistribution

**Status:** allowed

**Scope:** metadata_only

**Conditions:** This new canonical source registration authorizes metadata only. The exact earlier separately retained XLS/PDF are identified for reproduction, not newly redistributed or approved for raw/derived publication by this manifest. No broad raw-sample or model approval.

## Privacy

**Personal data status:** none

**Confidential or proprietary status:** none

**Notes:** The reviewed source scope is published civil airport-wide aggregate counts/tonnes, not identities, passenger-level records, flight-level schedules, private infrastructure details or insured portfolios.

## Spatial

**Crs:** `null`

**Extent:** Taiwan civil airports; prior bounded research observation for Hualien airport RCYU only, no location coordinates or physical geometry admission.

## Temporal

**Extent:** ROC113 calendar 2024, twelve monthly flows and published annual total; archive date 2025-02-04, precise publication time not established. Earlier monthly editions not verified; annual-edition values remain unknown as of earlier cutoffs.

## Variables and units

### Item 1

**Name:** aircraft movements

**Unit:** count

**Description:** Operational aircraft movements in period, not ground taxi movements, individual craft identity or losses.

### Item 2

**Name:** passenger movements

**Unit:** count

**Description:** Airport aggregate passenger movements, not unique persons, exposure stock or policy counts.

### Item 3

**Name:** freight

**Unit:** metric tonnes

**Description:** Operational period freight flow. Preserve exact spreadsheet precision and PDF display rounding; no inferred economic value or loss.


**Transformation:** `null`

## Review

**Status:** approved_metadata_only

**Reviewed at:** 2026-12-26T04:11:33Z

**Reviewer:** OpenCatastrophe source audit

**Notes:** Canonical metadata only. Internal dataset_id is the registry source identity, not an externally allocated provider record ID. Two original source receipts remain independently bound; no single raw_artifact/derived_artifact identity claimed. Existing historical annual/monthly observations are not overwritten or newly acquired during this review; no new database insert, raw persistence, physical identity or model admission.
