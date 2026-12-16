-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Research-only country-code view; execute on authorized insurance database.
-- Same provider workbook does not establish polygon equivalence or a physical
-- asset inventory. 2025/2030 are published projections, not observations.
-- No writes, no model-input admission, no inferred values for absent codes.
-- Select eligible packets by identity, workbook, units and role, never by a
-- database-local row ID. Multiple qualifying packets fail closed below.
WITH
a AS (
    SELECT sample_json AS j FROM research.source_sample_v0
    WHERE source_id = 'ec-jrc.ghsl.ghs-country-stats.r2024a'
      AND research_only = true AND model_input_approved = false
      AND sample_json->>'workbook_sha256' = '6c16eef8c3b09be372bab2dcb05bd0f0f611e75266345ac6f8184e9bb65b8682'
      AND sample_json->'epochs' = '[2020,2025,2030]'::jsonb
      AND sample_json->>'unit' = 'km²'
      AND jsonb_typeof(sample_json->'rows') = 'object'
),
b AS (
    SELECT sample_json AS j FROM research.source_sample_v0
    WHERE source_id = 'ec-jrc.ghsl.ghs-country-stats.r2024a'
      AND research_only = true AND model_input_approved = false
      AND sample_json->>'book_sha256' = '6c16eef8c3b09be372bab2dcb05bd0f0f611e75266345ac6f8184e9bb65b8682'
      AND sample_json->>'epoch' = '2020'
      AND sample_json->>'unit' = 'estimated residents'
      AND jsonb_typeof(sample_json->'novel_areas') = 'array'
),
built AS (
    SELECT key AS code, CASE WHEN jsonb_typeof(value) = 'array' THEN
         CASE WHEN jsonb_array_length(value) = 3 AND length(value->>0) <= 64
                   AND (value->>0) ~ '^[0-9]+([.][0-9]+)?$'
              THEN (value->>0)::numeric END END AS area2020,
           CASE WHEN jsonb_typeof(value) = 'array' THEN
         CASE WHEN jsonb_array_length(value) = 3 AND length(value->>1) <= 64
                   AND (value->>1) ~ '^[0-9]+([.][0-9]+)?$'
              THEN (value->>1)::numeric END END AS area2025, CASE WHEN jsonb_typeof(value) = 'array' THEN
         CASE WHEN jsonb_array_length(value) = 3 AND length(value->>2) <= 64
                   AND (value->>2) ~ '^[0-9]+([.][0-9]+)?$'
              THEN (value->>2)::numeric END END AS area2030
    FROM a CROSS JOIN LATERAL jsonb_each(CASE WHEN jsonb_typeof(j->'rows') = 'object' THEN j->'rows' ELSE '{}'::jsonb END)
),
pop AS (
    SELECT value->>0 AS code, CASE WHEN jsonb_typeof(value) = 'array' THEN
         CASE WHEN jsonb_array_length(value) = 2 AND length(value->>1) <= 64
                   AND (value->>1) ~ '^[0-9]+([.][0-9]+)?$'
              THEN (value->>1)::numeric END END AS population
    FROM b CROSS JOIN LATERAL jsonb_array_elements(CASE WHEN jsonb_typeof(j->'novel_areas') = 'array' THEN j->'novel_areas' ELSE '[]'::jsonb END)
),
missing AS (
    SELECT value AS code FROM a
    CROSS JOIN LATERAL jsonb_array_elements_text(CASE WHEN jsonb_typeof(j->'missing_atlas_areas') = 'array' THEN j->'missing_atlas_areas' ELSE '[]'::jsonb END)
),
pairs AS (
    SELECT * FROM built FULL JOIN pop USING (code)
),
checks AS (
    SELECT
        (SELECT count(*) FROM a,b WHERE
            a.j->>'workbook_sha256' = b.j->>'book_sha256'
            AND a.j->>'workbook_sha256' =
                '6c16eef8c3b09be372bab2dcb05bd0f0f611e75266345ac6f8184e9bb65b8682'
            AND a.j->'epochs' = '[2020,2025,2030]'::jsonb
            AND a.j->'epoch_status'->>'2020' = 'historical model estimate'
            AND a.j->'epoch_status'->>'2025' = 'published projection'
            AND a.j->'epoch_status'->>'2030' = 'published projection'
            AND b.j->>'epoch' = '2020'
            AND a.j->>'unit' = 'km²'
            AND b.j->>'unit' = 'estimated residents'
            AND a.j->'missing_atlas_areas' = b.j->'atlas_without_exact_product_row'
            AND a.j->'missing_atlas_areas' @> '["HKG","MAC"]'::jsonb
        ) = 1
        AND (SELECT count(*) = 247 AND count(DISTINCT code) = 247 FROM built)
        AND (SELECT count(*) = 247 AND count(DISTINCT code) = 247 FROM pop)
        AND (SELECT count(*) = 2 AND count(DISTINCT code) = 2 FROM missing)
        AND NOT EXISTS (SELECT 1 FROM missing JOIN pairs USING (code))
        -- Match the agreed ISO 3166-1 alpha-3 roster, not just two packets
        -- that may contain the same typo. Canonical bytes: C-ordered codes
        -- joined with literal commas, UTF-8, no ending newline.
        AND (
            SELECT encode(sha256(convert_to(
                string_agg(code, ',' ORDER BY code COLLATE "C"), 'UTF8'
            )), 'hex')
            FROM (SELECT code FROM pairs UNION ALL SELECT code FROM missing) roster
        ) = '4abac41ca1c7a1e337a3c01e92ca539603090b9f46990f162ecbc66932d236d6'
        AND NOT EXISTS (SELECT 1 FROM pairs WHERE
            code IS NULL OR code !~ '^[A-Z]{3}$'
            OR area2020 IS NULL OR area2025 IS NULL OR area2030 IS NULL
            OR population IS NULL OR area2020 < 0 OR area2025 < 0
            OR area2030 < 0 OR population < 0)
        AS source_checks_pass
),
atlas AS (
    SELECT code, area2020, population, area2025, area2030 FROM pairs
    UNION ALL
    SELECT code, NULL::numeric, NULL::numeric, NULL::numeric, NULL::numeric
    FROM missing
)
SELECT code, area2020 AS built_km2_2020_model_estimate,
       population AS residents_2020_model_estimate,
       CASE WHEN population > 0 THEN round(area2020*1000000/population, 2)
            ELSE NULL END AS same_code_m2_per_estimated_resident,
       area2025 AS built_km2_2025_projection,
       area2030 AS built_km2_2030_projection,
       CASE WHEN NOT source_checks_pass THEN 'SOURCE_CHECK_FAILED'
            WHEN area2020 IS NULL THEN 'NO_EXACT_PRODUCT_ROW'
            ELSE 'RESEARCH_CODE_MATCH_ONLY' END AS status,
       false AS geometry_equivalence_verified,
       false AS model_input_approved
FROM atlas CROSS JOIN checks
WHERE source_checks_pass
ORDER BY code;
