-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only per-sample provenance completeness. Run on insurance-risk-core / insurance.
-- A passing result is metadata completeness, NOT source-byte authenticity, legal admission or model readiness.
WITH inv AS (
 SELECT DISTINCT source_id FROM research.all_source_inventory_v0
), s AS (
 SELECT sample_id,source_id,sample_kind,source_url,provider_license,
 licence_evidence_url,product_version,request_identity,retrieved_at,created_at,
 source_byte_persistence_authorized,model_input_approved,provider_response_sha256,
 sample_sha256 FROM research.source_sample_v0
), checks AS (
 SELECT s.*, (i.source_id IS NULL) orphan,
 (s.retrieved_at IS NULL OR s.retrieved_at > now()) bad_retrieval,
 (s.source_url IS NULL OR s.source_url !~ '^https://') bad_url,
 (s.provider_license IS NULL OR btrim(s.provider_license)='') bad_license,
 (s.licence_evidence_url IS NULL OR s.licence_evidence_url !~ '^https://') bad_licence_url,
 (s.product_version IS NULL OR btrim(s.product_version)='') bad_version,
 (s.request_identity IS NULL OR btrim(s.request_identity)='') bad_request,
 (s.sample_sha256 IS NULL OR s.sample_sha256 !~ '^[0-9a-f]{64}$') bad_sample_hash
 FROM s LEFT JOIN inv i USING(source_id)
)
SELECT count(*) AS rows,
 count(*) FILTER(WHERE orphan) AS orphan_rows,
 count(*) FILTER(WHERE bad_retrieval) AS bad_retrieval_rows,
 count(*) FILTER(WHERE bad_url) AS bad_source_urls,
 count(*) FILTER(WHERE bad_license) AS missing_licenses,
 count(*) FILTER(WHERE bad_licence_url) AS bad_license_urls,
 count(*) FILTER(WHERE bad_version) AS missing_versions,
 count(*) FILTER(WHERE bad_request) AS missing_request_identities,
 count(*) FILTER(WHERE bad_sample_hash) AS invalid_sample_hashes,
 count(*) FILTER(WHERE model_input_approved) AS model_approved_rows,
 count(*) FILTER(WHERE source_byte_persistence_authorized AND sample_kind<>'public_metadata') AS persistence_authorized_candidate_rows
FROM checks;
