-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Compare today's stored WSF2019 masks with historical independent GDAL receipts.
-- Receipt: Actions 43226483288, job 131210866777, 2026-11-12T13:21:32Z.
-- No fresh provider request permitted by documented-only access contract.
-- This tests historical byte lineage of two windows, not the complete TIFF.
WITH expected(sample_id,mask_sha) AS (
 VALUES
 (28,'ff08ea1f4b89475bb4bcf8d4a453e55058f21eba2de2daa1fb5943d1706293df'),
 (29,'85aaf92c2b87fc7ea80359498680bca371aaa0e974d65476328bb70e314b3fce')
), actual AS (
 SELECT e.sample_id,e.mask_sha,s.source_id,s.provider_response_sha256,
 s.sample_json->>'original_tiff_header_32k_sha256' AS header_sha,
 s.model_input_approved,q.digest
 FROM expected e LEFT JOIN research.source_sample_v0 s
 ON s.sample_id=e.sample_id AND s.source_id='dlr.wsf.2019'
 LEFT JOIN LATERAL (
 SELECT encode(sha256(convert_to(string_agg(v,chr(10) ORDER BY ord),'UTF8')),'hex') AS digest
 FROM jsonb_array_elements_text(
 CASE WHEN jsonb_typeof(s.sample_json->'window_raster_rows_binary_1_is_255')='array'
 THEN s.sample_json->'window_raster_rows_binary_1_is_255' ELSE '[]'::jsonb END
 ) WITH ORDINALITY AS a(v,ord)
 ) q ON true
)
SELECT sample_id,digest,
 coalesce(digest=mask_sha AND
 provider_response_sha256='8f06d03fcc3cc63930d216a834bca6c51275da6b436e1b2639a39952ddbf0503'
 AND header_sha='1e881e8323d3ade63ad4453a0c1b7af6d792ae254356ceb20c197d0316ab80b7',
 false) AS matches_historical_gdal_receipt,
 model_input_approved
FROM actual ORDER BY sample_id;
