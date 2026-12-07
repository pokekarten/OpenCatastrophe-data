-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only DLR WSF Evolution #291: relational + JSON provenance cross-check.
-- Relational retrieved_at is authoritative for sample retrieval time; do not
-- demand a redundant JSON timestamp. Never infer CRS/affine/IDC from tile name.
WITH s AS (
 SELECT sample_id,source_id,source_url,product_version,sample_kind,
 retrieved_at,created_at,request_identity,provider_response_sha256,
 sample_sha256,provider_license,licence_evidence_url,rights_scope,
 research_only,model_input_approved,source_byte_persistence_authorized,
 sample_json AS j
 FROM research.source_sample_v0
 WHERE sample_id=291 AND source_id='dlr.wsf.evolution.1985-2015'
), checks AS (
 SELECT sample_id,source_id,product_version,sample_kind,
 retrieved_at IS NOT NULL AS retrieved_at_present,
 created_at IS NOT NULL AS created_at_present,
 nullif(request_identity,'') IS NOT NULL AS request_identity_present,
 nullif(source_url,'') IS NOT NULL AS original_url_present,
 provider_response_sha256=(j->>'original_sha256') AS original_hash_matches_column,
 sample_sha256 IS NOT NULL AS normalized_sample_hash_present,
 provider_license,licence_evidence_url IS NOT NULL AS licence_evidence_present,
 rights_scope IS NOT NULL AS rights_scope_present,
 research_only,model_input_approved,source_byte_persistence_authorized,
 coalesce(j ? 'crs',false) OR coalesce(j ? 'epsg',false) AS json_crs_present,
 coalesce(j ? 'geotransform',false) OR coalesce(j ? 'affine_transform',false) AS json_affine_present,
 coalesce(j ? 'idc_sha256',false) OR coalesce(j ? 'idc_raster_sha256',false) AS json_idc_hash_present,
 (j->>'original_bytes')::bigint AS claimed_original_bytes,
 (SELECT sum(value::bigint) FROM jsonb_each_text(j->'quality'->'window_histogram_by_raw_code')) AS window_pixels,
 jsonb_array_length(j->'records') AS point_samples
 FROM s
)
SELECT *, CASE WHEN retrieved_at_present AND original_url_present
 AND original_hash_matches_column AND normalized_sample_hash_present
 AND licence_evidence_present AND rights_scope_present
 AND window_pixels=262144 AND point_samples=20
 AND research_only AND NOT model_input_approved
 THEN CASE WHEN json_crs_present AND json_affine_present AND json_idc_hash_present
 THEN 'STORED_PROVENANCE_COMPLETE_BUT_ORIGINAL_REPLAY_STILL_REQUIRED'
 ELSE 'RELATIONAL_PROVENANCE_PRESENT_SPATIAL_IDC_GATE_OPEN' END
 ELSE 'STORED_PROVENANCE_REQUIRES_REVIEW' END AS qc_disposition
FROM checks;
