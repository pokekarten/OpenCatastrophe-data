-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only GHSL source-sample provenance classification; execute on authorized insurance DB.
-- 'observed_values' is NOT proof of a pixel-level model input.
SELECT sample_id, source_id, sample_kind, product_version,
       left(request_identity, 160) AS request_evidence,
       left(rights_scope, 240) AS source_scope,
       provider_response_sha256,
       source_byte_persistence_authorized, model_input_approved,
       sample_json ? 'gridcode_legend' AS has_legend,
       sample_json ? 'raster_pixels' AS has_raster_pixels,
       sample_json ? 'no_geo_raster_pixels_downloaded' AS explicitly_no_pixels
FROM research.source_sample_v0
WHERE source_id IN (
  'ec-jrc.ghsl.ghs-age.r2025a',
  'ec-jrc.ghsl.ghs-built-s.r2023a',
  'ec-jrc.ghsl.ghs-built-v.r2023a'
)
ORDER BY source_id, sample_id;
