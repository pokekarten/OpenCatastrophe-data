-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only QC: distinct NHSL archetype IDs can have identical value profiles.
-- One bounded layer-0 sample, not a population or insured exposure estimate.
-- Never delete or merge records based on numerical equality or shared centroid.
WITH sample AS (
 SELECT sample_json AS p FROM research.source_sample_v0
 WHERE sample_id=284 AND source_id='can.nrcan.nhsl.physical-exposure.2016-2020'
), rows AS (
 SELECT (r->>'OBJECTID')::bigint AS oid,r->>'csdname' AS municipality,
 (r->>'E_BldgNum')::numeric AS n,(r->>'E_BldgValue')::numeric AS b,
 (r->>'E_ContValue')::numeric AS c,(r->>'E_AssetValue')::numeric AS a
 FROM sample CROSS JOIN LATERAL jsonb_array_elements(p->'rows') AS t(r)
), profiles AS (
 SELECT municipality,n,b,c,a,count(*) AS multiplicity
 FROM rows GROUP BY municipality,n,b,c,a
), totals AS (
 SELECT count(*) AS nrows,count(DISTINCT oid) AS distinct_ids,
 count(*) FILTER(WHERE oid IS NULL OR municipality IS NULL OR n IS NULL OR b IS NULL
 OR c IS NULL OR a IS NULL OR n<0 OR b<0 OR c<0 OR a<0 OR abs(a-b-c)>0.02) AS bad_rows,
 sum(n) AS modeled_buildings,sum(a) AS modeled_asset_cad
 FROM rows
), profile_totals AS (
 SELECT count(*) AS distinct_profiles,count(*) FILTER(WHERE multiplicity>1) AS repeated_profiles,
 coalesce(sum(multiplicity) FILTER(WHERE multiplicity>1),0) AS rows_in_repeated_profiles,
 sum(n*(multiplicity-1)) AS buildings_lost_if_dedup,
 sum(a*(multiplicity-1)) AS cad_lost_if_dedup
 FROM profiles
)
SELECT t.*,p.*,round(100*p.cad_lost_if_dedup/nullif(t.modeled_asset_cad,0),4) AS percent_value_lost,
 CASE WHEN nrows=8 AND distinct_ids=8 AND bad_rows=0
 AND modeled_asset_cad>0 THEN 'PRESERVE_DISTINCT_ARCHETYPE_IDS_RESEARCH_ONLY'
 ELSE 'INCOMPLETE_OR_INVALID_SAMPLE_REVIEW' END AS disposition
FROM totals t CROSS JOIN profile_totals p;
