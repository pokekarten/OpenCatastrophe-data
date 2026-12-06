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
