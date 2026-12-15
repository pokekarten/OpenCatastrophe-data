-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Research-only country-code view; execute on authorized insurance database.
-- Same provider workbook does not establish polygon equivalence or a physical
-- asset inventory. 2025/2030 are published projections, not observations.
-- No writes, no model-input admission, no inferred values for absent codes.
WITH
a AS (
    SELECT sample_json AS j FROM research.source_sample_v0
    WHERE sample_id = 446
      AND source_id = 'ec-jrc.ghsl.ghs-country-stats.r2024a'
      AND model_input_approved = false
),
b AS (
    SELECT sample_json AS j FROM research.source_sample_v0
    WHERE sample_id = 431
      AND source_id = 'ec-jrc.ghsl.ghs-country-stats.r2024a'
      AND model_input_approved = false
),
built AS (
    SELECT key AS code, (value->>0)::numeric AS area2020,
           (value->>1)::numeric AS area2025, (value->>2)::numeric AS area2030
    FROM a CROSS JOIN LATERAL jsonb_each(j->'rows')
),
pop AS (
    SELECT value->>0 AS code, (value->>1)::numeric AS population
    FROM b CROSS JOIN LATERAL jsonb_array_elements(j->'novel_areas')
),
missing AS (
    SELECT value AS code FROM a
    CROSS JOIN LATERAL jsonb_array_elements_text(j->'missing_atlas_areas')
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
            AND b.j->>'unit' = 'estimated residents'
            AND a.j->'missing_atlas_areas' = b.j->'atlas_without_exact_product_row'
        ) = 1
        AND (SELECT count(*) = 247 AND count(DISTINCT code) = 247 FROM built)
        AND (SELECT count(*) = 247 AND count(DISTINCT code) = 247 FROM pop)
        AND (SELECT count(*) = 2 AND count(DISTINCT code) = 2 FROM missing)
        AND NOT EXISTS (SELECT 1 FROM missing JOIN pairs USING (code))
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
