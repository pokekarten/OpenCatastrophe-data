-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only per-source product-version drift and data persistence review.
-- Multiple versions are REVIEW flags, not automatic QC failures.
-- Authorization does not establish original-byte authenticity or model admission.
WITH s AS (
 SELECT source_id, count(*) AS sample_rows,
        count(DISTINCT product_version) AS product_versions,
        array_agg(DISTINCT product_version ORDER BY product_version) AS versions,
        min(retrieved_at) AS first_retrieved,
        max(retrieved_at) AS last_retrieved,
        count(*) FILTER (WHERE sample_kind <> 'public_metadata') AS candidate_rows,
        count(*) FILTER (WHERE source_byte_persistence_authorized IS TRUE
                          AND sample_kind <> 'public_metadata') AS authorized_candidate_rows,
        count(*) FILTER (WHERE sample_kind <> 'public_metadata'
                          AND (sample_json IS NULL OR sample_json='{}'::jsonb
                               OR sample_json='[]'::jsonb)) AS empty_candidate_rows
 FROM research.source_sample_v0 GROUP BY source_id
)
SELECT source_id, sample_rows, product_versions, versions,
       first_retrieved, last_retrieved, candidate_rows,
       authorized_candidate_rows, empty_candidate_rows,
       CASE WHEN empty_candidate_rows>0 THEN 'EMPTY_CANDIDATE_REVIEW'
            WHEN product_versions>1 THEN 'MULTI_VERSION_REVIEW'
            WHEN candidate_rows>0 AND authorized_candidate_rows=0
              THEN 'CANDIDATE_WITHOUT_PERSISTENCE_AUTHORIZATION'
            WHEN candidate_rows>0 THEN 'CANDIDATE_REQUIRES_ORIGINAL_BYTE_PROOF'
            ELSE 'METADATA_ONLY' END AS review_tier
FROM s
WHERE product_versions>1 OR empty_candidate_rows>0
ORDER BY product_versions DESC, sample_rows DESC, source_id;
