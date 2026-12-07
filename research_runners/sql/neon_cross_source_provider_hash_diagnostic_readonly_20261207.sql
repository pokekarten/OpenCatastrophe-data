-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only diagnostic: shared provider-response hashes across source IDs.
-- Shared hashes may legitimately represent the same publisher response;
-- they MUST NOT be interpreted as independently verified original bytes.
WITH grouped AS (
 SELECT provider_response_sha256,
        count(*) AS sample_rows,
        count(DISTINCT source_id) AS distinct_sources,
        array_agg(DISTINCT source_id ORDER BY source_id) AS source_ids,
        array_agg(DISTINCT sample_kind ORDER BY sample_kind) AS sample_kinds
 FROM research.source_sample_v0
 WHERE provider_response_sha256 IS NOT NULL
 GROUP BY provider_response_sha256
)
SELECT provider_response_sha256, sample_rows, distinct_sources,
       source_ids, sample_kinds
FROM grouped
WHERE distinct_sources > 1
ORDER BY distinct_sources DESC, provider_response_sha256;
