-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only DLR WSF Evolution sample provenance/CRS admission gate.
-- This tests stored metadata, NOT independent source TIFF byte identity.
WITH s AS (
 SELECT sample_id,source_id,source_url,provider_license,provider_response_sha256,
 sample_kind,source_byte_persistence_authorized,model_input_approved,sample_json AS j
 FROM research.source_sample_v0 WHERE sample_id=291 AND source_id='dlr.wsf.evolution.1985-2015'
), audit AS (
 SELECT sample_id,source_id,sample_kind,source_byte_persistence_authorized,model_input_approved,
 j->>'original_sha256' AS original_sha256,provider_response_sha256,
 j->>'metadata_sha256' AS metadata_sha256,
 j->'quality'->'window' AS window,j->'quality'->'tile_shape' AS tile_shape,
 j->>'crs' AS crs,j->>'geotransform' AS geotransform,
 j->>'retrieved_at_utc' AS retrieved_at_utc,
 j->>'idc_quality_raster_sha256' AS idc_quality_raster_sha256,
 (j->>'original_bytes')::bigint AS original_bytes,
 (SELECT sum(value::bigint) FROM jsonb_each_text(j->'quality'->'window_histogram_by_raw_code')) AS histogram_pixels,
 source_url,provider_license
 FROM s
)
SELECT *, CASE
 WHEN sample_kind<>'geospatial_preview' OR model_input_approved THEN 'INVALID_RESEARCH_STATUS'
 WHEN original_sha256 IS DISTINCT FROM provider_response_sha256 OR original_sha256 !~ '^[0-9a-f]{64}$'
 THEN 'ORIGINAL_HASH_METADATA_MISMATCH'
 WHEN original_bytes<=0 OR histogram_pixels<>262144 THEN 'WINDOW_EVIDENCE_INCONSISTENT'
 WHEN crs IS NULL OR geotransform IS NULL OR retrieved_at_utc IS NULL OR idc_quality_raster_sha256 IS NULL
 THEN 'BLOCKED_SPATIAL_PROVENANCE_OR_IDC_INCOMPLETE'
 ELSE 'METADATA_GATE_ONLY_NOT_ORIGINAL_REPLAY' END AS qc_disposition
FROM audit;
