-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only JMA Hagibis 1919 track support QC; never convert 000 to calm.
-- Longitude is 0.1 degree east and can exceed 180 at dateline crossing.
WITH s AS (
 SELECT sample_json p FROM research.source_sample_v0
 WHERE sample_id=300 AND source_id='jp.jma.rsmc-tokyo.best-track'
), r AS (
 SELECT ord, x, (x->>'analysis_utc')::timestamptz t,
 (x->>'center_lat_0_1deg')::numeric/10 lat,
 (x->>'center_longitude_0_1deg')::numeric/10 lon,
 (x->>'minimum_central_pressure_hpa')::numeric pressure,
 (x->>'max_sustained_wind_knots')::numeric wind,
 (x->>'raw_wind_000')::boolean marker,
 (x->>'official_grade')::int grade,
 (x->>'jma_landfall_or_japan_passage_flag')::boolean passage
 FROM s CROSS JOIN LATERAL jsonb_array_elements(p->'records') WITH ORDINALITY AS a(x,ord)
), lagged AS (
 SELECT *,lag(t) OVER(ORDER BY ord) prior FROM r
), checks AS (
 SELECT count(*) n,count(*) FILTER(WHERE prior IS NOT NULL AND t<=prior) nonincreasing,
 count(*) FILTER(WHERE prior IS NOT NULL AND extract(epoch FROM t-prior)/3600 NOT IN (3,6)) unexpected_cadence,
 count(*) FILTER(WHERE lat NOT BETWEEN -90 AND 90 OR lon NOT BETWEEN 0 AND 360 OR pressure NOT BETWEEN 800 AND 1100) invalid_coordinates_pressure,
 count(*) FILTER(WHERE marker IS DISTINCT FROM (wind IS NULL) OR (wind IS NOT NULL AND (wind<0 OR wind>200)) OR (grade=6 AND NOT marker)) invalid_wind_semantics,
 count(*) FILTER(WHERE lon>180) east_of_dateline,
 count(*) FILTER(WHERE marker) missing_wind_markers,
 count(*) FILTER(WHERE passage) passage_flags,
 min(t) first_utc,max(t) last_utc,min(pressure) min_pressure_hpa,max(wind) max_wind_knots
 FROM lagged
)
SELECT *,CASE WHEN n=48 AND nonincreasing=0 AND unexpected_cadence=0 AND invalid_coordinates_pressure=0 AND invalid_wind_semantics=0 AND missing_wind_markers=12 AND passage_flags=1 THEN 'TRACK_QC_PASS_RESEARCH_ONLY' ELSE 'REVIEW_REQUIRED' END disposition FROM checks;
