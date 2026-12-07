-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only public-facing release projection: deliberately withhold the ENTIRE
-- spatial grid, sparse counts and margins. Historical private sample untouched.
-- No source or model admission, and no anonymity certification.
SELECT source_id,
       'positive_occurrence_reference_only'::text AS evidence_scope,
       true AS spatial_grid_withheld,
       false AS independent_holdout_verified,
       false AS model_input_approved
FROM research.source_sample_v0
WHERE sample_id=147
  AND source_id='us.usgs.helene.2024.landslides.swannanoa.point-service'
  AND sample_kind='geospatial_preview'
  AND sample_json->>'format'='usgs-helene-landslide-coarse-positive-preview-v1'
  AND research_only IS TRUE
  AND model_input_approved IS FALSE
  AND source_byte_persistence_authorized IS FALSE
  AND sample_sha256=encode(sha256(convert_to(sample_json::text,'UTF8')),'hex');
