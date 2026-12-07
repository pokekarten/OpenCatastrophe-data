-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only QC for the two persisted native WSF2019 windows (not WMS previews).
-- The stored transform is affine order [a,b,c,d,e,f], not GDAL order.
-- Recounts stored bits and checks bbox against the native pixel grid.
-- Does not authenticate original TIFF bytes or infer buildings, TIV or model admission.
WITH expected(sample_id) AS (VALUES (28),(29)),
s AS (
 SELECT e.sample_id,s.source_id,s.sample_json::jsonb AS p
 FROM expected e LEFT JOIN research.source_sample_v0 s
 ON s.sample_id=e.sample_id AND s.source_id='dlr.wsf.2019'
), decoded AS (
 SELECT s.*,p->'geotransform' AS t,p->'window_bbox_lonlat' AS bbox,
  coalesce(p->'window_counts',p->'window_class_counts') AS counts,
  coalesce(p->>'window_global_col',p->>'window_native_global_col')::int AS col,
  coalesce(p->>'window_global_row',p->>'window_native_global_row')::int AS r,
  (p->>'window_width')::int AS w,(p->>'window_height')::int AS h,
  q.nrows,q.bad_rows,q.ones
 FROM s CROSS JOIN LATERAL (
  SELECT count(*) AS nrows,
    count(*) FILTER(WHERE jsonb_typeof(v)<>'string' OR (v#>>'{}') !~ '^[01]{32}$') AS bad_rows,
    coalesce(sum(length(replace(v#>>'{}','0',''))),0) AS ones
  FROM jsonb_array_elements(CASE WHEN jsonb_typeof(p->'window_raster_rows_binary_1_is_255')='array'
    THEN p->'window_raster_rows_binary_1_is_255' ELSE '[]'::jsonb END) AS a(v)
 ) q
), checks AS (
 SELECT *,coalesce((p->>'epsg')::int=4326 AND jsonb_array_length(t)=6
    AND (t->>0)::double precision>0 AND (t->>4)::double precision<0
    AND (t->>1)::double precision=0 AND (t->>3)::double precision=0
    AND col>=0 AND r>=0 AND jsonb_array_length(bbox)=4
    AND abs((bbox->>0)::double precision-((t->>2)::double precision+col*(t->>0)::double precision))<1e-8
    AND abs((bbox->>2)::double precision-((t->>2)::double precision+(col+w)*(t->>0)::double precision))<1e-8
    AND abs((bbox->>3)::double precision-((t->>5)::double precision+r*(t->>4)::double precision))<1e-8
    AND abs((bbox->>1)::double precision-((t->>5)::double precision+(r+h)*(t->>4)::double precision))<1e-8
    AND (bbox->>0)::double precision>=-180 AND (bbox->>2)::double precision<=180
    AND (bbox->>1)::double precision>=-90 AND (bbox->>3)::double precision<=90,false) AS grid_ok,
  coalesce(w=32 AND h=32 AND nrows=h AND bad_rows=0
    AND ones=(counts->>'255')::int AND w*h-ones=(counts->>'0')::int,false) AS pixels_ok
 FROM decoded
)
SELECT sample_id,source_id,nrows,bad_rows,ones AS class_255_pixels,
 w*h-ones AS class_0_pixels,grid_ok,pixels_ok,
 CASE WHEN grid_ok AND pixels_ok THEN 'STORED_NATIVE_WINDOW_QC_PASS'
 ELSE 'STORED_NATIVE_WINDOW_QC_FAIL' END AS qc_result
FROM checks ORDER BY sample_id;
