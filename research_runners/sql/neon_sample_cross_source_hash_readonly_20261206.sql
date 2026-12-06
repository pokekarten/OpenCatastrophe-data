-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Detect identical provider bytes attributed to multiple source IDs.
-- Shared metadata/license text is legitimate, but is NOT original scientific
-- payload coverage for any of the associated source IDs.
WITH grouped AS (
 SELECT provider_response_sha256,
        count(*) AS sample_rows,
        count(DISTINCT source_id) AS source_ids,
        count(*) FILTER (WHERE sample_kind <> 'public_metadata') AS nonmetadata_rows,
        array_agg(DISTINCT source_id ORDER BY source_id) AS source_id_list,
        array_agg(DISTINCT sample_kind ORDER BY sample_kind) AS sample_kinds
 FROM research.source_sample_v0
 GROUP BY provider_response_sha256
 HAVING count(DISTINCT source_id)>1
)
SELECT provider_response_sha256,sample_rows,source_ids,nonmetadata_rows,
       source_id_list,sample_kinds,
       CASE WHEN nonmetadata_rows=0 THEN 'SHARED_METADATA_NOT_ORIGINAL_SAMPLE'
            ELSE 'REVIEW_CROSS_SOURCE_ORIGINAL_BYTE_IDENTITY' END AS qc_disposition
FROM grouped ORDER BY nonmetadata_rows DESC,source_ids DESC,provider_response_sha256;
