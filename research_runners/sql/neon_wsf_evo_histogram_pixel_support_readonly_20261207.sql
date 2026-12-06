-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only DLR WSF Evolution v1 sample #291: class histogram vs actual pixel records.
-- Do not infer buildings, year built, or settlement absence from raw code zero.
WITH src AS (
 SELECT sample_json AS p FROM research.source_sample_v0
 WHERE sample_id=291 AND source_id='dlr.wsf.evolution.1985-2015'
), hist AS (
 SELECT key::int AS code, value::bigint AS pixels
 FROM src CROSS JOIN LATERAL jsonb_each_text(p->'quality'->'window_histogram_by_raw_code')
), rec AS (
 SELECT (r->>'row')::int AS row_idx,(r->>'col')::int AS col_idx,
 (r->>'raw_code')::int AS code,r->'detection_year' AS yr
 FROM src CROSS JOIN LATERAL jsonb_array_elements(p->'records') AS t(r)
), q AS (
 SELECT count(*) AS record_count,count(DISTINCT (row_idx,col_idx)) AS distinct_pixels,
 count(*) FILTER(WHERE row_idx NOT BETWEEN 6694 AND 7205
 OR col_idx NOT BETWEEN 5629 AND 6140 OR (code<>0 AND (code<1985 OR code>2015))
 OR (code=0 AND yr<>'null'::jsonb)
 OR (code<>0 AND yr<>to_jsonb(code))) AS invalid_records
 FROM rec
), h AS (
 SELECT count(*) AS histogram_classes,sum(pixels) AS histogram_pixels,
 count(*) FILTER(WHERE pixels<=0 OR (code<>0 AND code NOT BETWEEN 1985 AND 2015)) AS invalid_classes
 FROM hist
), support AS (
 SELECT count(*) AS absent_sample_classes FROM rec r LEFT JOIN hist h ON r.code=h.code
 WHERE h.code IS NULL
)
SELECT q.*,h.*,support.absent_sample_classes,
 CASE WHEN q.record_count=20 AND q.distinct_pixels=20 AND q.invalid_records=0
 AND h.histogram_classes=32 AND h.histogram_pixels=262144 AND h.invalid_classes=0
 AND support.absent_sample_classes=0
 THEN 'RESEARCH_SAMPLE_INTERNAL_QC_PASS'
 ELSE 'FAIL_CLOSED_REVIEW' END AS disposition
FROM q CROSS JOIN h CROSS JOIN support;
