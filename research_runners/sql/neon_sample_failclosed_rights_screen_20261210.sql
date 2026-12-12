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
   COALESCE(rights_records, 0) > 0 AS has_rights_evidence,
   source_byte_persistence_authorized IS TRUE AS persistence_flag,
   COALESCE(allowed_scopes, 0) > 0 AND COALESCE(conditional_scopes, 0) = 0
     AND COALESCE(prohibited_scopes, 0) = 0 AND COALESCE(unknown_scopes, 0) = 0 AS scope_screen_ok,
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
   AND persistence_flag AND scope_screen_ok AND no_conditional_rights_flag
   AND sample_kind IN ('observed_values','geospatial_preview'))
   AS screening_candidates_not_verified_originals,
 count(*) FILTER (WHERE model_flag) AS model_approval_flags,
 count(DISTINCT source_id) FILTER (WHERE qc_ok AND inventoried
   AND has_rights_evidence AND persistence_flag AND scope_screen_ok AND no_conditional_rights_flag
   AND sample_kind IN ('observed_values','geospatial_preview'))
   AS candidate_source_ids
FROM screened;
-- Regression diagnostic: every sample marked persistence-authorized but
-- lacking a rights record must remain outside the candidate population.
WITH q AS (
 SELECT sample_id FROM research.source_sample_quality_audit_v1
 WHERE source_byte_persistence_authorized IS TRUE
   AND COALESCE(rights_records, 0) = 0
)
SELECT count(*) AS rights_missing_must_not_qualify FROM q;
-- Deterministic, offline-safe regression cases: deliberately synthetic test rows.
-- These are NOT source samples and are never inserted into Neon.
DO $regression$
DECLARE failed integer;
BEGIN
 WITH cases(name, kind, qc, inventoried, rights_count, persistence, allowed_count, conditional_count, prohibited_count, unknown_count, flags, expected) AS (
   VALUES
   ('valid_observation', 'observed_values', true, true, 1, true, 1, 0, 0, 0, ARRAY[]::text[], true),
   ('no_rights', 'observed_values', true, true, 0, true, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('unknown_rights_count', 'observed_values', true, true, NULL, true, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('conditional_rights', 'observed_values', true, true, 1, true, 1, 0, 0, 0, ARRAY['RIGHTS_CONDITIONS_REVIEW_REQUIRED']::text[], false),
   ('metadata_not_data', 'metadata', true, true, 1, true, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('no_persistence', 'observed_values', true, true, 1, false, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('failed_qc', 'observed_values', false, true, 1, true, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('no_inventory', 'observed_values', true, false, 1, true, 1, 0, 0, 0, ARRAY[]::text[], false),
   ('valid_preview_only_screening', 'geospatial_preview', true, true, 1, true, 1, 0, 0, 0, ARRAY[]::text[], true),
   ('unknown_scope', 'observed_values', true, true, 1, true, 1, 0, 0, 1, ARRAY[]::text[], false),
   ('prohibited_scope', 'observed_values', true, true, 1, true, 1, 0, 1, 0, ARRAY[]::text[], false),
   ('conditional_scope', 'observed_values', true, true, 1, true, 1, 1, 0, 0, ARRAY[]::text[], false),
   ('no_allowed_scope', 'observed_values', true, true, 1, true, 0, 0, 0, 0, ARRAY[]::text[], false)
 ), evaluated AS (
 SELECT name, expected, (
   qc AND inventoried AND COALESCE(rights_count, 0) > 0 AND persistence
   AND COALESCE(allowed_count, 0) > 0 AND COALESCE(conditional_count, 0) = 0
   AND COALESCE(prohibited_count, 0) = 0 AND COALESCE(unknown_count, 0) = 0
   AND NOT (flags && ARRAY['RIGHTS_CONDITIONS_REVIEW_REQUIRED']::text[])
   AND kind IN ('observed_values','geospatial_preview')
 ) AS actual FROM cases
 )
 SELECT count(*) INTO failed FROM evaluated WHERE actual IS DISTINCT FROM expected;
 IF failed <> 0 THEN
   RAISE EXCEPTION 'Fail-closed screening regression: % synthetic cases failed', failed;
 END IF;
END
$regression$;
ROLLBACK;
