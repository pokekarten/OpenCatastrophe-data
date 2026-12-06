<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Live Neon sample coverage reconciliation — 2026-12-06

Scope: **read-only**, inventory-to-Neon coverage; no schema or data changes. Git main at start: `c65a0cd45e95ac135f4e9576fa26ef51b0b1b765`. Existing source-specific PRs #1866, #1865, #1864, #1844–#1834, #1563 checked for overlap; no competing change to this new SQL path.

Executed `research_runners/sql/neon_sample_coverage_by_inventory_lane_readonly_20261206.sql` successfully against Neon project `insurance-risk-core`, database `insurance`, research schema, default branch. The current connection exposes two projects, `insurance-risk-core` and unrelated `tcgp2p-core`; the former has 75 research tables, including the inventory and sample QC views. No SQL writes were attempted.

| inventory lane | records | no sample | metadata-only | observed/preview candidate | explicitly model-approved | sample rows joined | QC rows joined | structural failures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| admitted_manifest | 15 | 13 | 1 | 1 | 0 | 3 | 3 | 0 |
| landscape_candidate | 717 | 583 | 15 | 119 | 0 | 272 | 272 | 0 |
| **total** | **732** | **596** | **16** | **120** | **0** | **275** | **275** | **0** |

`SELECT count(*), count(DISTINCT source_id) FROM research.all_source_inventory_v0` returned **732 rows / 731 distinct source IDs**. The two inventory lanes share one ID; the totals count inventory records, not unique sources. `research.source_sample_v0` has 275 rows: 120 `observed_values` (76 IDs), 60 `geospatial_preview` (44 IDs), 95 `public_metadata` (38 IDs). None of the 275 has `model_input_approved=true`. 180 rows across 120 source IDs are **candidate data records**, not verified original source bytes. The quality view checked structural shape only; zero structural failures do not imply scientific, CRS, licensing, or original-byte acceptance.

**Actionable gaps:** 596 inventory records have no sample at all; 16 have metadata only. The older 707-source denominator in PR #1563 is not current and must not be used as live coverage. Do not equate 717 landscape candidates with 732 inventory records, 731 unique source IDs, 275 sample rows, or 120 candidate-data sources.

**Next source-specific action:** inspect a candidate source's `sample_json`, `provider_response_sha256`, version, rights, native geometry/units and raw-byte provenance before claiming an original sample; use the existing source-specific PR to run its bounded acquisition and independently check an allowed original-data import. No automatic insert was justified here: a verified rights-cleared original payload for a missing source was not available from this read-only reconciliation. Current Linux container cannot resolve github.com DNS; live GitHub and Neon connectors were used. Avoid fabricating original data.

Reproduction: execute the linked SQL against the authorized `insurance-risk-core` research DB; its aggregates are dynamic and will change with subsequent imports. This PR changes only the independent read-only query and this evidence note.

## 2026-12-06 — duplicate-safe live refresh (read-only)

Executed `research_runners/sql/neon_sample_coverage_unique_sources_readonly_20261206.sql` against the same authorized Neon project/database after the earlier snapshot. The database changed since the 275-row snapshot: **279 joined sample rows**, 732 inventory records but **731 distinct source IDs**. Distinct-source partition: **593 no sample + 15 metadata-only + 123 observed/preview candidate = 731**. **0 explicitly model-approved**, one duplicate inventory source ID, **0 sampled sources without QC rows**, **0 sources with explicit structural failure**. A separate anti-join of sample source IDs against distinct inventory source IDs returned **0 orphan source IDs**. The aggregate query initially failed due to a SQL alias typo, which was corrected and rerun successfully; only the successful SQL is committed.

This newer live snapshot supersedes the earlier 275-row totals, which remain dated historical evidence. Candidate rows are *not* independently verified original samples, and QC-row presence is not scientific or legal admission. No Neon inserts, updates, or schema changes; no model approval. This query deliberately groups inventory by source ID before joining samples and QC to prevent double-counting the duplicated inventory ID. The query is safe to rerun as sample coverage evolves.

## 2026-12-06 15:26 UTC — independent live evidence-tier readback

Re-executed duplicate-safe source coverage SQL on authorized `insurance-risk-core` / `insurance` research DB: **732 inventory records, 731 unique IDs, 592 without sample, 15 metadata-only, 124 observed/preview candidate, 280 sample rows, zero model-approved**, one duplicate inventory ID, zero sampled without QC and zero explicit structural failures. This is a timestamped snapshot, not an immutable live counter.

Executed `research_runners/sql/neon_sample_evidence_tiers_readonly_20261206.sql` against `research.source_sample_quality_audit_v1`: 61 geospatial preview rows (52 persistence-not-authorized / 9 authorized), 124 observed rows (115 / 9), 95 metadata rows (93 / 2), all 280 structurally passing. Thus **18 candidate rows across at most 12 source IDs** have persistence authorization; no evidence here of independently authenticated original bytes. Authorization is neither proof of retained original bytes nor of scientific/rights approval. Do not count these 12 IDs as approved originals. Slot 48's source-specific exceptions (rolling Dresden period, DLR PNG previews, reformatted Atlas14) still require source-owner remediation. No Neon writes.

The earlier CI blocker was missing SPDX metadata on this document and the initial inventory-lane SQL. Both headers were added without weakening checks; verify the new exact-head CI before integration.

## 2026-12-06 — duplicate identity resolved by live SQL (Slot 00)

Executed read-only SQL against the authorized Neon project `insurance-risk-core` (`square-resonance-68106861`), database `insurance`:

```sql
SELECT source_id, count(*) AS inventory_records,
       string_agg(DISTINCT record_type, ', ' ORDER BY record_type) AS lanes
FROM research.all_source_inventory_v0
GROUP BY source_id HAVING count(*) > 1 ORDER BY source_id;
```

Result: exactly **one duplicated ID**, `copernicus.cems.gfm.v4.1.1`, with **two inventory records** in `admitted_manifest` and `landscape_candidate`. This is a **cross-lane identity overlap**, not proof of two independent products or an error requiring deletion. Source-specific metadata, version and rights must be reconciled before changing either canonical JSON/MD projection. The existing distinct-ID SQL already prevents double-counting; no destructive deduplication, Neon write, sample promotion, or model admission was attempted. Handoff: inventory owner to inspect both canonical records and decide whether the landscape entry is a deliberate discovery alias or a stale duplicate; only then regenerate the verified views.

## 2026-12-06 16:28 UTC — row-level integrity regression (Slot 24)

Live main inventory and source claims refreshed; existing Draft PR #1867 retained for the coverage-only scope. Executed read-only unique-source reconciliation on authorized Neon `insurance-risk-core` / `insurance` / default branch: **732 inventory records, 731 unique source IDs, 591 no sample, 15 metadata-only, 125 candidate data, 281 sample rows, zero approved, one cross-lane duplicate ID, zero sampled source IDs without QC, zero explicitly failed QC source IDs**. The increase from 280 to 281 is sample ID **284**, `can.nrcan.nhsl.physical-exposure.2016-2020`, `geospatial_preview`, created 2026-12-06T15:35:18.605Z, hash `de965724567be49ddcd6b960f5a5048b51640d698ad4c90228ef8cf5dbc43f4c`. This remains a candidate, not independently authenticated original bytes or a model-ready asset.

New reproducible `research_runners/sql/neon_sample_row_integrity_readonly_20261206.sql` executed successfully via equivalent SQL against the live database: **281 sample rows, 0 missing QC, 0 duplicate QC, 0 orphan QC, 0 structural failures, 0 malformed/missing provider SHA256 strings, 0 missing creation timestamps**. This detects per-sample QC omissions and duplication missed by a source-level existence check; SHA *syntax* is not proof that downloaded original bytes match the hash. Current evidence-tier view: 62 geospatial preview rows (10 persistence-authorized), 124 observed rows (9 authorized), 95 metadata rows (2 authorized). Authorization does not prove original data persisted. No database writes or model approval. This snapshot is time-bound; rerun before integration. CI for the new exact head must be checked independently.

## 2026-12-06 17:xx UTC — executed exact cross-lane duplicate audit (Slot 00)

Executed `research_runners/sql/neon_inventory_cross_lane_identity_readonly_20261206.sql` as a read-only SELECT on live Neon project `insurance-risk-core` (project id `square-resonance-68106861`), database `insurance`. **Exactly one duplicated source ID:** `copernicus.cems.gfm.v4.1.1`, two inventory records, two distinct lanes (`admitted_manifest`, `landscape_candidate`), canonical paths `manifests/copernicus.cems.gfm.v4.1.1.json` and `landscape/sources-hazard-observation-gaps.json`. **Zero source-sample rows, zero model-approved rows** for this ID. Query returned one untruncated row. No SQL writes.

This is **not a duplicate product** and must not be blindly deleted: the manifest is `approved_metadata_only` (source review 2026-08-12) whereas the earlier discovery landscape entry retains `not_admitted`/`rights_review_status=not_reviewed` (review date 2026-08-10). The lanes record different stages of the *same* source. Source identity and sample joins must use unique `source_id`, not sum inventory lane counts. No sample is present, so neither the manifest nor the duplicate implies original-byte or model admission.

**Scientific discrepancy for source owner:** discovery entry says `10 m input pixel sampling`, whereas later reviewed manifest/source review says current PUM processing uses `20 m` preprocessed data cube. Preserve both historical statements until checked against current official PUM; do not silently infer delivered product raster resolution. Exact GFM API route/token/service-terms and scene-specific original-byte sample remain unverified; source review delegates access lane to Issue #173. No network request or Neon sample insert was justified in this cross-lane identity audit. Next source-specific handoff: reconcile native sampling/product grid against official PUM, choose an authorized bounded GFM scene route, record original response SHA and mask/flags, then use Slot 12 for acquisition and Slot 24 for rights-cleared original sample staging. This PR changes no canonical source entry or generated Markdown view, so JSON/MD parity is untouched.

## 2026-12-06 17:26 UTC — cross-source byte identity and metadata non-promotion (Slot 24)

Executed read-only Neon SQL on `insurance-risk-core` / `insurance` default branch. Snapshot **282 sample rows across 141 source IDs**. All 282 have nonempty product versions, retrieval timestamps, license names/evidence URLs, request identities and nonempty JSON; zero future retrieval timestamps, zero non-HTTPS source/license URLs, zero malformed sample hashes and zero model approvals. **109 sample rows reuse a provider SHA within their own or another source**; this alone does not imply duplicate native records. More specifically **three sample rows across three distinct GHSL source IDs** reuse one provider SHA `f20723519a580fb35b3499870f0b1baea54f483195105416e547f0014f1610d2`. These are IDs 9, 10 and 38 (`ghs-built-s.r2023a`, `ghs-built-v.r2023a`, `ghs-age.r2025a`), all **public_metadata** pointing to product-specific `copyright.txt` URLs. Their identical provider bytes are plausibly shared license text, not evidence that the three distinct scientific products have original raster samples. Do not treat as three independently authenticated original data payloads or silently deduplicate their source IDs.

Added `research_runners/sql/neon_sample_cross_source_hash_readonly_20261206.sql` as reproducible read-only regression to distinguish cross-source shared metadata from nonmetadata hash collisions. The equivalent grouping query was executed live and returned exactly one shared-hash group (three rows, zero nonmetadata); the saved query adds explicit disposition classification and requires a separate rerun for exact-script acceptance. No database writes or model admissions. Next gate: inspect native GHSL raster bytes separately for each source and establish per-product hashes, CRS, units, version and rights before promotion.

## 2026-12-06 17:58 UTC — duplicate-lane sample absence independently queried

Added and executed `research_runners/sql/neon_inventory_duplicate_lane_details_readonly_20261206.sql` against live authorized Neon project `insurance-risk-core` (project ID `square-resonance-68106861`), database `insurance`. Exactly **one** duplicate source ID: `copernicus.cems.gfm.v4.1.1`, with **two** inventory records, **zero** sample rows, **zero** metadata rows, **zero** observed/preview rows and **zero** model-approved rows. Result returned one row, untruncated. The two records represent separate inventory lanes, not proof of two independent GFM datasets.

Compared canonical `manifests/copernicus.cems.gfm.v4.1.1.json` and `landscape/sources-hazard-observation-gaps.json` at live main: the former records GFM v4.1.1 processing at **20 m** and a metadata-only reviewed CEMS terms assessment; the latter still describes **10 m input pixel sampling** and `rights_review_status=not_reviewed`. These fields have different review provenance and must not be silently promoted to equal status. Current source review points to Issue #173 for service-route selection; REST requires a token, while STAC/WMS require independent access/automation review. No GFM provider bytes were fetched, no Neon writes were attempted and no model readiness was inferred.

**Handoff for source owner / Slot 12:** source ID `copernicus.cems.gfm.v4.1.1`; verify one bounded current official STAC/API route and applicable service terms, freeze a real Sentinel-1 scene and flood extent + exclusion/advisory/reference masks, capture byte SHA-256, native CRS and pixel size, and request asset-specific publication authorization before any original sample persistence. Slot 24 can import only after that gate; Slot 36 must not treat a metadata manifest as a model input. Keep JSON/MD canonical views untouched in this read-only reconciliation PR; if changing source facts, update canonical JSON and regenerate its Markdown view together in a source-specific PR.
