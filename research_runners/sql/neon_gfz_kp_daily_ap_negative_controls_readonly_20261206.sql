-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- GFZ Kp stored sample #1: adversarial, read-only temporal/shape/quality gate.
-- All mutated cases are transient SQL expressions, not inserted samples.
-- Source GFZ Potsdam, CC BY 4.0, DOI 10.5880/Kp.0001.
WITH source AS (
 SELECT sample_json AS p FROM research.source_sample_v0
 WHERE sample_id=1 AND source_id='gfz.geomagnetic-kp'
), variants AS (
 SELECT 'original' AS case_id,p,true AS expected FROM source
 UNION ALL SELECT 'missing_slot',jsonb_set(p,'{Kp}',(p->'Kp')-7),false FROM source
 UNION ALL SELECT 'non_definitive',jsonb_set(p,'{status,0}','"nowcast"'::jsonb),false FROM source
 UNION ALL SELECT 'shifted_time',jsonb_set(p,'{datetime,1}','"2024-01-01T04:00:00Z"'::jsonb),false FROM source
 UNION ALL SELECT 'out_of_range',jsonb_set(p,'{Kp,0}','9.333'::jsonb),false FROM source
 UNION ALL SELECT 'invalid_class',jsonb_set(p,'{Kp,0}','1.2'::jsonb),false FROM source
 UNION ALL SELECT 'duplicate_time',jsonb_set(p,'{datetime,1}',p->'datetime'->0),false FROM source
 UNION ALL SELECT 'non_numeric',jsonb_set(p,'{Kp,0}','"bad"'::jsonb),false FROM source
), inspected AS (
 SELECT case_id,expected,p,
 jsonb_typeof(p->'Kp')='array' AND jsonb_typeof(p->'datetime')='array'
 AND jsonb_typeof(p->'status')='array' AS arrays_ok,
 CASE WHEN jsonb_typeof(p->'Kp')='array' AND jsonb_typeof(p->'datetime')='array'
 AND jsonb_typeof(p->'status')='array'
 THEN jsonb_array_length(p->'Kp')=8 AND jsonb_array_length(p->'datetime')=8
 AND jsonb_array_length(p->'status')=8 ELSE false END AS lengths_ok
 FROM variants
), evaluated AS (
 SELECT case_id,expected,arrays_ok,lengths_ok,
 CASE WHEN arrays_ok AND lengths_ok THEN
 (SELECT count(*)=8 FROM generate_series(0,7) AS g(i)
 WHERE p->'status'->>i='def'
 AND p->'datetime'->>i=to_char(timestamp '2024-01-01 00:00:00'+i*interval '3 hours','YYYY-MM-DD"T"HH24:MI:SS"Z"')
 AND jsonb_typeof(p->'Kp'->i)='number'
 AND CASE WHEN jsonb_typeof(p->'Kp'->i)='number' THEN
 (p->'Kp'->>i)::numeric BETWEEN 0 AND 9
 AND abs((p->'Kp'->>i)::numeric*3-round((p->'Kp'->>i)::numeric*3))<=0.002
 ELSE false END) ELSE false END AS valid
 FROM inspected
)
SELECT case_id,expected,valid,expected=valid AS assertion_pass
FROM evaluated ORDER BY case_id;
