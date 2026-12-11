-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
--
-- Source-ID denominator and fail-closed sample screening. READ ONLY.
-- Sample counts and candidate counts are NOT verified original-byte coverage.
-- Target: insurance-risk-core / research. No synthetic fixtures inserted.
BEGIN READ ONLY;
WITH inventory AS (
 SELECT DISTINCT source_id FROM research.all_source_inventory_v0
 WHERE source_id IS NOT NULL AND source_id <> ''
), s AS (
 SELECT q.*,
 EXISTS (SELECT 1 FROM inventory i WHERE i.source_id=q.source_id) AS inventory_matched,
 (q.structural_checks_pass IS TRUE
  AND q.inventory_records > 0 AND q.rights_records > 0
  AND q.source_byte_persistence_authorized IS TRUE
  AND q.allowed_scopes > 0 AND q.conditional_scopes = 0
  AND q.prohibited_scopes = 0 AND q.unknown_scopes = 0
  AND NOT (COALESCE(q.review_flags, ARRAY[]::text[])
   && ARRAY['RIGHTS_CONDITIONS_REVIEW_REQUIRED']::text[])
  AND q.sample_kind IN ('observed_values','geospatial_preview')
 ) AS candidate
 FROM research.source_sample_quality_audit_v1 q
)
SELECT (SELECT count(*) FROM inventory) AS inventory_distinct_sources,
 count(*) AS all_samples,
 count(DISTINCT s.source_id) AS sampled_distinct_sources,
 count(DISTINCT s.source_id) FILTER (WHERE inventory_matched) AS inventory_with_sample,
 (SELECT count(*) FROM inventory) - count(DISTINCT s.source_id)
  FILTER (WHERE inventory_matched) AS inventory_missing_sample,
 count(DISTINCT s.source_id) FILTER (WHERE inventory_matched AND sample_kind IN
  ('observed_values','geospatial_preview')) AS inventory_with_nonmetadata,
 count(DISTINCT s.source_id) FILTER (WHERE NOT inventory_matched) AS orphan_distinct_sources,
 count(*) FILTER (WHERE NOT inventory_matched) AS samples_not_in_inventory,
 count(*) FILTER (WHERE inventory_matched AND candidate) AS candidate_rows,
 count(DISTINCT s.source_id) FILTER (WHERE inventory_matched AND candidate) AS candidate_sources,
 count(*) FILTER (WHERE inventory_matched AND candidate AND sample_kind='geospatial_preview') AS preview_candidates,
 count(*) FILTER (WHERE inventory_matched AND candidate AND sample_kind='observed_values') AS observation_candidates,
 count(*) FILTER (WHERE inventory_matched AND candidate AND model_input_approved IS TRUE) AS candidate_model_approved
FROM s;
ROLLBACK;
-- For independent original-sample coverage require byte identity, native
-- scientific payload, per-use rights, QC and model-input tests beyond this query.
