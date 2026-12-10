-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
--
-- Read-only, fail-closed Neon sample screening. This is NOT original-byte
-- verification, licence admission, or a model-ready source count.
-- Target: insurance-risk-core / research.source_sample_quality_audit_v1.
-- Run with psql -v ON_ERROR_STOP=1 -f this_file.sql on a READ-ONLY role.
BEGIN READ ONLY;
WITH screened AS (
 SELECT sample_id, source_id, sample_kind,
   structural_checks_pass IS TRUE AS qc_ok,
   inventory_records > 0 AS inventoried,
   rights_records > 0 AS has_rights_evidence,
   source_byte_persistence_authorized IS TRUE AS persistence_flag,
   NOT (COALESCE(review_flags, ARRAY[]::text[]) && ARRAY[
     'RIGHTS_CONDITIONS_REVIEW_REQUIRED'
   ]::text[]) AS no_conditional_rights_flag,
   model_input_approved IS TRUE AS model_flag
 FROM research.source_sample_quality_audit_v1
)
SELECT count(*) AS all_samples,
 count(*) FILTER (WHERE NOT has_rights_evidence AND persistence_flag)
   AS persistence_flag_without_rights_record,
 count(*) FILTER (WHERE qc_ok AND inventoried AND has_rights_evidence
   AND persistence_flag AND no_conditional_rights_flag
   AND sample_kind IN ('observed_values','geospatial_preview'))
   AS screening_candidates_not_verified_originals,
 count(*) FILTER (WHERE model_flag) AS model_approval_flags,
 count(DISTINCT source_id) FILTER (WHERE qc_ok AND inventoried
   AND has_rights_evidence AND persistence_flag AND no_conditional_rights_flag
   AND sample_kind IN ('observed_values','geospatial_preview'))
   AS candidate_source_ids
FROM screened;
-- Regression diagnostic: every sample marked persistence-authorized but
-- lacking a rights record must remain outside the candidate population.
WITH q AS (
 SELECT sample_id FROM research.source_sample_quality_audit_v1
 WHERE source_byte_persistence_authorized IS TRUE
   AND rights_records = 0
)
SELECT count(*) AS rights_missing_must_not_qualify FROM q;
ROLLBACK;
