-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only cross-catalog screening of the two historical 3-event DWD prefixes.
-- Shared RADKLIM parent; timestamps are naive, not validated UTC.
-- Positive temporal overlap is not proof of spatial overlap or event identity.
-- Never use bare Event_ID as a global key or these prefixes for frequency calibration.
WITH expected(sample_id,source_id) AS (
 VALUES (26,'dwd.catrare.w3-eta.v2026.01'),(27,'dwd.catrare.t5-eta.v2026.01')
), events AS (
 SELECT e.sample_id,e.source_id,r->>'KEY_FIELD' AS event_key,
 r->>'Event_ID' AS event_id,(r->>'Date_START')::timestamp AS starts,
 (r->>'Date_END')::timestamp AS ends,
 (r->>'x_RRmax')::int AS x,(r->>'y_RRmax')::int AS y
 FROM expected e JOIN research.source_sample_v0 s USING(sample_id,source_id)
 CROSS JOIN LATERAL jsonb_array_elements(s.sample_json->'original_source_records') AS a(r)
), pairs AS (
 SELECT w.event_key AS w3_key,t.event_key AS t5_key,
 w.event_id=t.event_id AS bare_id_collision,
 w.event_key=t.event_key AS qualified_key_collision,
 greatest(0,extract(epoch FROM least(w.ends,t.ends)-greatest(w.starts,t.starts))/3600) AS overlap_hours,
 w.x=t.x AND w.y=t.y AS same_peak_grid_index
 FROM events w CROSS JOIN events t WHERE w.sample_id=26 AND t.sample_id=27
)
SELECT (SELECT count(*) FROM events WHERE sample_id=26) AS w3_events,
 (SELECT count(*) FROM events WHERE sample_id=27) AS t5_events,
 count(*) AS tested_pairs,
 count(*) FILTER(WHERE bare_id_collision) AS bare_id_collisions,
 count(*) FILTER(WHERE qualified_key_collision) AS qualified_key_collisions,
 count(*) FILTER(WHERE overlap_hours>0) AS positive_time_overlap_pairs,
 count(*) FILTER(WHERE same_peak_grid_index) AS same_peak_grid_index_pairs,
 count(*) FILTER(WHERE overlap_hours>0 AND same_peak_grid_index) AS overlap_and_same_peak_pairs,
 max(overlap_hours) AS max_overlap_hours,
 CASE WHEN (SELECT count(*) FROM events WHERE sample_id=26)=3
 AND (SELECT count(*) FROM events WHERE sample_id=27)=3
 AND count(*)=9 AND count(*) FILTER(WHERE qualified_key_collision)=0
 THEN 'PREFIX_SCREEN_ONLY_NO_INDEPENDENCE_INFERENCE'
 ELSE 'INCOMPLETE_OR_COLLIDING_PREFIX_REVIEW' END AS disposition
FROM pairs;
