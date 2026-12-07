-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only JSON payload shape/missingness regression; never promotes metadata
-- or synthetic/reformatted preview data to original-byte/model readiness.
-- PostgreSQL jsonb has no jsonb_object_length(); test {} explicitly.
WITH samples AS (
 SELECT sample_id,source_id,sample_kind,sample_json::jsonb AS payload
 FROM research.source_sample_v0
)
SELECT sample_kind,count(*) AS sample_rows,
 count(*) FILTER (WHERE payload IS NULL OR payload='null'::jsonb) AS null_payload_rows,
 count(*) FILTER (WHERE jsonb_typeof(payload) <> 'object') AS nonobject_payload_rows,
 count(*) FILTER (WHERE payload='{}'::jsonb) AS empty_object_rows,
 count(*) FILTER (WHERE payload ? 'rows'
   AND jsonb_typeof(payload->'rows')='array'
   AND jsonb_array_length(payload->'rows')=0) AS empty_rows_array
FROM samples GROUP BY sample_kind ORDER BY sample_kind;
