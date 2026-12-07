-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Slot 24: product_version is a free-text label, not necessarily a canonical dataset release.
-- Read-only diagnostic; different strings do not by themselves prove data drift.
-- Run against insurance-risk-core / research.source_sample_v0.
WITH per_source AS (
 SELECT source_id, count(*) AS sample_entries,
        count(DISTINCT product_version) AS distinct_labels,
        count(DISTINCT provider_response_sha256) AS distinct_response_hashes,
        array_agg(DISTINCT product_version ORDER BY product_version) AS labels
 FROM research.source_sample_v0
 GROUP BY source_id
)
SELECT source_id, sample_entries, distinct_labels, distinct_response_hashes, labels
FROM per_source WHERE distinct_labels > 1
ORDER BY distinct_labels DESC, sample_entries DESC, source_id;
-- Follow-up: compare exact request_identity, retrieval time, source URL,
-- original response SHA and publisher release identifiers before declaring drift.
