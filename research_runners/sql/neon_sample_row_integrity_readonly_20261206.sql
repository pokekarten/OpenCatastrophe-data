-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only row-level audit: sample-level QC parity, hash syntax, timestamp.
-- Execute against insurance-risk-core / insurance; do not infer original-byte
-- authenticity or scientific acceptance from structural completeness.
WITH sample_rows AS (
 SELECT sample_id, source_id, sample_kind, provider_response_sha256, created_at
 FROM research.source_sample_v0
), qc_rows AS (
 SELECT sample_id, count(*) AS qc_count,
        count(*) FILTER (WHERE structural_checks_pass IS FALSE) AS failed_count
 FROM research.source_sample_quality_audit_v1 GROUP BY sample_id
), joined AS (
 SELECT s.*, coalesce(q.qc_count,0) AS qc_count,
        coalesce(q.failed_count,0) AS failed_count
 FROM sample_rows s LEFT JOIN qc_rows q USING (sample_id)
)
SELECT count(*) AS sample_rows,
 count(*) FILTER (WHERE qc_count=0) AS missing_qc,
 count(*) FILTER (WHERE qc_count>1) AS duplicate_qc,
 count(*) FILTER (WHERE failed_count>0) AS structural_fail_rows,
 count(*) FILTER (WHERE provider_response_sha256 IS NULL OR
   provider_response_sha256 !~ '^[0-9a-f]{64}$') AS missing_or_invalid_sha,
 count(*) FILTER (WHERE created_at IS NULL) AS missing_created_at,
 (SELECT count(*) FROM research.source_sample_quality_audit_v1 q
  LEFT JOIN sample_rows s USING(sample_id) WHERE s.sample_id IS NULL) AS orphan_qc
FROM joined;
