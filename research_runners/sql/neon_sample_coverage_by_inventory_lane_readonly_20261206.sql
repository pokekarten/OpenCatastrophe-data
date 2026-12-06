-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only live Neon coverage reconciliation; executed 2026-12-06 12:28 UTC
-- Project insurance-risk-core / database insurance / research schema.
-- Counts inventory records, not distinct source IDs; one source ID is shared
-- between admitted_manifest and landscape_candidate.
-- A potential data row is NOT proof of retained original bytes, rights, QC,
-- or model readiness. Model approval is a separate explicit boolean.
WITH sample_agg AS (
 SELECT source_id,
        count(*) AS all_rows,
        count(*) FILTER (WHERE sample_kind = 'public_metadata') AS metadata_rows,
        count(*) FILTER (WHERE sample_kind IN ('observed_values', 'geospatial_preview')) AS candidate_data_rows,
        count(*) FILTER (WHERE model_input_approved IS TRUE) AS approved_rows
 FROM research.source_sample_v0
 GROUP BY source_id
), qc AS (
 SELECT source_id, count(*) AS audited_rows,
        count(*) FILTER (WHERE structural_checks_pass IS FALSE) AS structural_fail_rows
 FROM research.source_sample_quality_audit_v1
 GROUP BY source_id
)
SELECT i.record_type,
       count(*) AS inventory_sources,
       count(*) FILTER (WHERE coalesce(s.all_rows,0) = 0) AS no_sample_rows,
       count(*) FILTER (WHERE coalesce(s.all_rows,0) > 0 AND coalesce(s.candidate_data_rows,0) = 0) AS metadata_only_rows,
       count(*) FILTER (WHERE coalesce(s.candidate_data_rows,0) > 0) AS potential_data_rows,
       count(*) FILTER (WHERE coalesce(s.approved_rows,0) > 0) AS model_approved_rows,
       count(*) FILTER (WHERE coalesce(q.structural_fail_rows,0) > 0) AS sources_with_structural_fail,
       sum(coalesce(s.all_rows,0)) AS joined_sample_rows,
       sum(coalesce(q.audited_rows,0)) AS audited_sample_rows
FROM research.all_source_inventory_v0 i
LEFT JOIN sample_agg s USING (source_id)
LEFT JOIN qc q USING (source_id)
GROUP BY i.record_type
ORDER BY i.record_type;
