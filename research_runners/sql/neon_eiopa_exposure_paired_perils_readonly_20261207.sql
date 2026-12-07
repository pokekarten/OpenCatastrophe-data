-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only EIOPA exposure sample #298: paired peril exposure is NOT additive TIV.
-- Research-only EIOPA attribution. No loss, policy or full-market inference.
-- Per-region min/max are descriptive only, NOT mathematically established overlap/union bounds.
WITH src AS (
 SELECT sample_json AS j FROM research.source_sample_v0
 WHERE sample_id=298 AND source_id='eiopa.catastrophe-data-hub.exposure.2023-12-05'
), rec AS (
 SELECT r->>'nuts' AS nuts,r->>'peril' AS peril,r->>'region' AS region,
 r->>'country' AS country,r->>'year' AS yr,
 CASE WHEN (r->>'sum_insured_eur') ~ '^[0-9]+(\.[0-9]+)?$'
 THEN (r->>'sum_insured_eur')::numeric END AS eur
 FROM src CROSS JOIN LATERAL jsonb_array_elements(j->'records') AS a(r)
), grouped AS (
 SELECT nuts,count(*) AS n,count(DISTINCT peril) AS perils,
 count(DISTINCT region) AS regions,count(DISTINCT country) AS countries,
 count(DISTINCT yr) AS years,count(*) FILTER (WHERE eur IS NULL OR eur<0) AS invalid,
 max(eur) FILTER (WHERE peril='Flood') AS flood,
 max(eur) FILTER (WHERE peril='Windstorm') AS wind
 FROM rec GROUP BY nuts
), totals AS (
 SELECT count(*) AS rows,count(DISTINCT nuts) AS nuts2,
 count(*) FILTER(WHERE peril NOT IN ('Flood','Windstorm') OR country<>'Austria' OR yr<>'2020') AS bad_semantics,
 count(*) FILTER(WHERE eur IS NULL OR eur<0) AS bad_values,
 sum(eur) FILTER(WHERE peril='Flood') AS flood_total,
 sum(eur) FILTER(WHERE peril='Windstorm') AS wind_total
 FROM rec
), pairs AS (
 SELECT count(*) AS complete_pairs,count(*) FILTER(WHERE n<>2 OR perils<>2 OR regions<>1 OR countries<>1 OR years<>1 OR invalid<>0 OR flood IS NULL OR wind IS NULL) AS bad_pairs,
 sum(least(flood,wind)) AS sum_of_smaller_peril_eur,
 sum(greatest(flood,wind)) AS sum_of_larger_peril_eur
 FROM grouped
)
SELECT t.*,p.*,
 t.flood_total+t.wind_total AS naive_peril_sum_eur,
 CASE WHEN t.rows=18 AND t.nuts2=9 AND t.bad_semantics=0 AND t.bad_values=0
 AND p.complete_pairs=9 AND p.bad_pairs=0
 THEN 'PAIRED_PERIL_TOTALS_NOT_DISJOINT_RESEARCH_ONLY'
 ELSE 'INVALID_OR_INCOMPLETE_SAMPLE' END AS disposition
FROM totals t CROSS JOIN pairs p;
