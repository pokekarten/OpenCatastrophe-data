-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only derived-index diagnostic from the stored GFZ definitive Kp day.
-- Attribution: GFZ Potsdam, Kp DOI 10.5880/Kp.0001, CC BY 4.0.
-- GFZ definition: https://www.gfz.de/sektion/geomagnetismus/daten-produkte-dienste/kp-index/abgeleitete-indices
-- Conversion table: https://www.ncei.noaa.gov/products/geomagnetic-indices
-- ap is a nonlinear lookup from Kp, Ap is mean of eight ap values.
-- No claim of independent provider Ap observation, local field, damage or admission.
WITH s AS (
 SELECT sample_json AS p FROM research.source_sample_v0
 WHERE sample_id=1 AND source_id='gfz.geomagnetic-kp'
), slots AS (
 SELECT i, p, p->'Kp'->i AS kp, p->'status'->>i AS status,
 p->'datetime'->>i AS stamp FROM s CROSS JOIN generate_series(0,7) AS g(i)
), steps AS (
 SELECT *,CASE WHEN jsonb_typeof(kp)='number' THEN (kp#>>'{}')::numeric END AS k
 FROM slots
), converted AS (
 SELECT *,CASE WHEN k BETWEEN 0 AND 9 AND abs(k*3-round(k*3))<=0.002
 THEN (ARRAY[0,2,3,4,5,6,7,9,12,15,18,22,27,32,39,48,56,67,80,94,111,132,154,179,207,236,300,400])[round(k*3)::int+1] END AS ap
 FROM steps
), summary AS (
 SELECT count(*) AS slots,count(*) FILTER(WHERE ap IS NOT NULL AND status='def'
 AND stamp=to_char(timestamp '2024-01-01 00:00:00'+i*interval '3 hours','YYYY-MM-DD"T"HH24:MI:SS"Z"')
 AND jsonb_array_length(p->'Kp')=8 AND jsonb_array_length(p->'status')=8
 AND jsonb_array_length(p->'datetime')=8) AS valid_slots,
 min(k) AS kp_min,max(k) AS kp_max,sum(ap) AS ap_sum,avg(ap) AS derived_ap_daily
 FROM converted
)
SELECT slots,valid_slots,kp_min,kp_max,
 CASE WHEN slots=8 AND valid_slots=8 THEN ap_sum END AS ap_sum,
 CASE WHEN slots=8 AND valid_slots=8 THEN derived_ap_daily END AS derived_ap_daily,
 CASE WHEN slots=8 AND valid_slots=8 THEN 'DERIVED_AP_RESEARCH_ONLY'
 ELSE 'INCOMPLETE_OR_INVALID_KP_DAY' END AS disposition FROM summary;
