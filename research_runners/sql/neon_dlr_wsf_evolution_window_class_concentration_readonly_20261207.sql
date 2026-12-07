-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only DLR WSF Evolution v1 sample #291: year-class concentration.
-- Source DLR/EOC WSF Evolution CC BY 4.0, research only.
-- A raw zero is an unclassified/undetected pixel, NOT proven empty land.
-- Detection year is NOT construction year; percentages describe one 512x512 window.
WITH s AS (
 SELECT sample_json AS p FROM research.source_sample_v0
 WHERE sample_id=291 AND source_id='dlr.wsf.evolution.1985-2015'
), hist AS (
 SELECT key::int AS code,value::bigint AS n FROM s,
 jsonb_each_text(p->'quality'->'window_histogram_by_raw_code')
), aggregate AS (
 SELECT count(*) AS classes,sum(n) AS pixels,
 sum(n) FILTER(WHERE code=0) AS raw_zero,
 sum(n) FILTER(WHERE code BETWEEN 1985 AND 2015) AS detected,
 sum(n) FILTER(WHERE code=1985) AS first_1985,
 sum(n) FILTER(WHERE code BETWEEN 1986 AND 2000) AS first_1986_2000,
 sum(n) FILTER(WHERE code BETWEEN 2001 AND 2015) AS first_2001_2015,
 count(*) FILTER(WHERE code<>0 AND (code<1985 OR code>2015)) AS invalid_classes
 FROM hist
), rec AS (
 SELECT count(*) AS records,
 count(DISTINCT (r->>'row')||':'||(r->>'col')) AS unique_pixels,
 count(*) FILTER(WHERE (r->>'row')::int NOT BETWEEN 6694 AND 7205
 OR (r->>'col')::int NOT BETWEEN 5629 AND 6140
 OR (r->>'row')::int NOT BETWEEN 0 AND 7495
 OR (r->>'col')::int NOT BETWEEN 0 AND 7495
 OR (r->>'raw_code')::int NOT BETWEEN 1985 AND 2015
 AND (r->>'raw_code')::int<>0
 OR (r->>'raw_code')::int=0 AND r->'detection_year'<>'null'::jsonb
 OR (r->>'raw_code')::int<>0 AND r->>'detection_year'<>r->>'raw_code') AS bad
 FROM s CROSS JOIN LATERAL jsonb_array_elements(p->'records') r
)
SELECT a.*,r.*,round(100.0*a.raw_zero/a.pixels,4) AS zero_pct,
round(100.0*a.first_1985/a.detected,4) AS first_1985_share_of_detected_pct,
round(100.0*a.first_2001_2015/a.detected,4) AS post_2000_share_of_detected_pct,
CASE WHEN a.classes=32 AND a.pixels=262144 AND a.invalid_classes=0
 AND a.detected=a.first_1985+a.first_1986_2000+a.first_2001_2015
 AND r.records=20 AND r.unique_pixels=20 AND r.bad=0
 THEN 'PASS_WINDOW_CLASS_CONCENTRATION_RESEARCH_ONLY'
 ELSE 'FAIL_REVIEW_REQUIRED' END AS disposition
FROM aggregate a CROSS JOIN rec r;
