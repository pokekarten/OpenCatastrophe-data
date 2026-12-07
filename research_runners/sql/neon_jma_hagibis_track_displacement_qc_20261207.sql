-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only JMA Hagibis sample #300: physical displacement and longitude-wrap diagnostic.
-- Coordinates are tenths of degrees; 180-360 longitude is valid east-positive.
-- Great-circle speed is a screening statistic, NOT a model-admission threshold.
WITH source AS (
 SELECT sample_json->'records' AS records
 FROM research.source_sample_v0
 WHERE sample_id=300 AND source_id='jp.jma.rsmc-tokyo.best-track'
), points AS (
 SELECT ordinality::int AS i, (r->>'analysis_utc')::timestamptz AS t,
 (r->>'center_lat_0_1deg')::double precision/10 AS lat,
 (r->>'center_longitude_0_1deg')::double precision/10 AS lon,
 (r->>'jma_landfall_or_japan_passage_flag')::boolean AS passage
 FROM source CROSS JOIN LATERAL jsonb_array_elements(records) WITH ORDINALITY AS x(r,ordinality)
), pairs AS (
 SELECT *,lag(t) OVER(ORDER BY i) AS prev_t,
 lag(lat) OVER(ORDER BY i) AS prev_lat,
 lag(lon) OVER(ORDER BY i) AS prev_lon FROM points
), distances AS (
 SELECT *,extract(epoch FROM t-prev_t)/3600 AS dt_h,
 CASE WHEN prev_lat IS NOT NULL THEN
 6371.0088*2*asin(sqrt(least(1.0,
 power(sin(radians(lat-prev_lat)/2),2)+
 cos(radians(prev_lat))*cos(radians(lat))*
 power(sin(radians(lon-prev_lon)/2),2)))) END AS km
 FROM pairs
), qc AS (
 SELECT count(*) n, count(*) FILTER(WHERE prev_t IS NOT NULL) legs,
 count(*) FILTER(WHERE dt_h NOT IN (3,6)) invalid_cadence,
 count(*) FILTER(WHERE lat NOT BETWEEN -90 AND 90 OR lon NOT BETWEEN 0 AND 360) invalid_coordinates,
 count(*) FILTER(WHERE prev_t IS NOT NULL AND km/dt_h > 150) extreme_speed_legs,
 round(max((km/dt_h)::numeric),2) AS max_kmh,
 round(sum(km)::numeric,2) AS total_km,
 count(*) FILTER(WHERE lon>180) longitude_over_180,
 count(*) FILTER(WHERE passage) passage_markers
 FROM distances
)
SELECT *, CASE WHEN n=48 AND legs=47 AND invalid_cadence=0 AND invalid_coordinates=0
 AND extreme_speed_legs=0 AND longitude_over_180=1 AND passage_markers=1
 THEN 'PASS_RESEARCH_ONLY' ELSE 'REVIEW_REQUIRED' END AS disposition FROM qc;
