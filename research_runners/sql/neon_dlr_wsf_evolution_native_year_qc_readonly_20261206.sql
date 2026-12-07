-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only DLR WSF Evolution v1 native-year sample consistency QC.
-- Year is satellite detection class, NOT building construction year.
WITH s AS (
 SELECT sample_json p, source_id, model_input_approved
 FROM research.source_sample_v0 WHERE sample_id=291 AND source_id='dlr.wsf.evolution.1985-2015'
), hist AS (
 SELECT key::int code,value::int n FROM s,
 jsonb_each_text(p->'quality'->'window_histogram_by_raw_code')
), rec AS (
 SELECT (r->>'col')::int col,(r->>'row')::int row,
 (r->>'raw_code')::int code,r->'detection_year' AS yr
 FROM s,jsonb_array_elements(p->'records') r
), checks AS (
 SELECT (SELECT count(*) FROM hist) classes,
 (SELECT sum(n) FROM hist) histogram_pixels,
 (SELECT count(*) FROM rec) records,
 (SELECT count(*) FROM rec WHERE col BETWEEN 5629 AND 6140
 AND row BETWEEN 6694 AND 7205 AND (code=0 OR code BETWEEN 1985 AND 2015)
 AND ((code=0 AND yr='null'::jsonb) OR
 (code BETWEEN 1985 AND 2015 AND yr=to_jsonb(code)))) valid_records,
 (SELECT count(DISTINCT (col,row)) FROM rec) unique_pixels,
 (SELECT count(*) FROM hist WHERE n<=0 OR (code<>0 AND (code<1985 OR code>2015))) bad_classes,
 (SELECT n FROM hist WHERE code=0) zero_pixels,
 (SELECT model_input_approved FROM s) approved
)
SELECT *, CASE WHEN classes=32 AND histogram_pixels=262144 AND records=20
 AND valid_records=20 AND unique_pixels=20 AND bad_classes=0 AND zero_pixels>0
 AND approved IS FALSE THEN 'RESEARCH_ONLY_WSF_NATIVE_CLASS_QC_PASS'
 ELSE 'WSF_QC_REVIEW_REQUIRED' END AS disposition FROM checks;
