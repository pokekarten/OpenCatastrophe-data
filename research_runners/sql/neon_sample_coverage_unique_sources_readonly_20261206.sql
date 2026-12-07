-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only unique-source reconciliation. Execute against insurance-risk-core / insurance.
-- Prevents a duplicated source ID in multiple inventory lanes from inflating sample counts.
-- Potential data rows are NOT necessarily authenticated original provider samples.
WITH inventory AS (
 SELECT source_id, count(*) AS inventory_records
 FROM research.all_source_inventory_v0 GROUP BY source_id
), samples AS (
 SELECT source_id, count(*) AS sample_rows,
 count(*) FILTER (WHERE sample_kind = 'public_metadata') AS metadata_rows,
 count(*) FILTER (WHERE sample_kind IN ('observed_values','geospatial_preview')) AS candidate_rows,
 count(*) FILTER (WHERE model_input_approved IS TRUE) AS approved_rows
 FROM research.source_sample_v0 GROUP BY source_id
), audits AS (
 SELECT source_id, count(*) AS qc_rows,
 count(*) FILTER (WHERE structural_checks_pass IS FALSE) AS failed_rows
 FROM research.source_sample_quality_audit_v1 GROUP BY source_id
)
SELECT count(*) AS unique_sources, sum(i.inventory_records) AS inventory_records,
 count(*) FILTER (WHERE coalesce(s.sample_rows,0)=0) AS no_sample_unique,
 count(*) FILTER (WHERE coalesce(s.sample_rows,0)>0 AND coalesce(s.candidate_rows,0)=0) AS metadata_only_unique,
 count(*) FILTER (WHERE coalesce(s.candidate_rows,0)>0) AS candidate_unique,
 count(*) FILTER (WHERE coalesce(s.approved_rows,0)>0) AS approved_unique,
 sum(coalesce(s.sample_rows,0)) AS joined_sample_rows,
 count(*) FILTER (WHERE i.inventory_records>1) AS duplicated_inventory_ids,
 count(*) FILTER (WHERE coalesce(s.sample_rows,0)>0 AND coalesce(a.qc_rows,0)=0) AS sampled_without_qc,
 count(*) FILTER (WHERE coalesce(a.failed_rows,0)>0) AS failed_qc_sources
FROM inventory i LEFT JOIN samples s USING(source_id) LEFT JOIN audits a USING(source_id);
