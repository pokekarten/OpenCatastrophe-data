-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- EIOPA historical loss sample #297: do not sum overlapping COM/RES and ALL.
-- Read-only numerical conservation, not proof of market-wide completeness.
WITH source AS (
 SELECT sample_json p FROM research.source_sample_v0
 WHERE sample_id=297 AND source_id='eiopa.catastrophe-data-hub.historical-loss.2023-12-05'
), r AS (
 SELECT x->>'country_label' country,x->>'flag_as_published' flag,
 x->>'line_of_business_as_published' lob,
 (x->>'reported_eur')::numeric amount
 FROM source CROSS JOIN LATERAL jsonb_array_elements(p->'records') x
), agg AS (
 SELECT country,
 sum(amount) FILTER (WHERE lob='ALL') AS all_amount,
 sum(amount) FILTER (WHERE lob IN ('COM','RES')) AS components,
 count(*) n,count(*) FILTER (WHERE lob='ALL') n_all,
 count(*) FILTER (WHERE lob IN ('COM','RES')) n_components,
 count(*) FILTER (WHERE amount<0 OR amount IS NULL OR flag NOT IN ('ALL','EEA')
 OR lob NOT IN ('ALL','COM','RES')) bad
 FROM r GROUP BY country
), summary AS (
 SELECT sum(n) n,sum(bad) bad,
 count(*) FILTER (WHERE n_all=1 AND n_components=2 AND abs(all_amount-components)<0.01) countries_reconciled,
 count(*) countries,
 sum(all_amount) total_all,
 sum(components) total_components,
 sum(all_amount+components) naive_double_counted
 FROM agg
)
SELECT *,round(naive_double_counted/nullif(total_all,0),6) AS naive_multiplier,
 CASE WHEN n=12 AND bad=0 AND countries=4 AND countries_reconciled=4
 AND abs(total_all-total_components)<0.01 THEN 'PASS_OVERLAPPING_AGGREGATES_RESEARCH_ONLY'
 ELSE 'FAIL_REVIEW_SOURCE_SEMANTICS' END AS disposition FROM summary;
