-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only regression gate for the exact Charleston normalized original sample.
-- Execute with psql -v ON_ERROR_STOP=1 -f neon_qc.sql against the authorized
-- insurance / research database. Failed checks (including NULL) raise SQL errors even with plpgsql.check_asserts off.
-- Does not mistake a valid research observation for model admission.
DO $$
DECLARE
  s record;
  n integer;
  distinct_n integer;
  missing_n integer;
  bad_n integer;
  expected_n integer;
  rights_n integer;
  audit_pass boolean;
  flags text[];
BEGIN
  SELECT * INTO STRICT s FROM research.source_sample_v0
  WHERE source_id='noaa.coops.water-levels'
    AND sample_sha256='32b65656a02f8dd5e5f30fac9d4551812bcf22816fccb87ecc827e738b29330e';
  IF (s.sample_kind='observed_values') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'wrong kind';
  END IF;
  IF (s.provider_response_sha256='a8fa45bc4417feb222355506ba87d856b30989643b495354fe1eaf79cc6209b6') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'wrong original hash';
  END IF;
  IF (s.sample_sha256=encode(sha256(convert_to(s.sample_json::text,'UTF8')),'hex')) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'JSONB hash mismatch';
  END IF;
  IF (s.research_only AND NOT s.model_input_approved AND NOT s.source_byte_persistence_authorized) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'rights/admission boundary changed';
  END IF;
  IF (s.sample_json->>'station_id'='8665530') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'wrong station';
  END IF;
  IF (s.sample_json->>'datum'='MLLW' AND s.sample_json->>'unit'='m' AND s.sample_json->>'timezone'='GMT') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'unit/datum/timezone mismatch';
  END IF;
  IF (s.sample_json->>'original_day'='2024-09-27' AND (s.sample_json->>'original_records')::integer=240) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'wrong original coverage';
  END IF;
  IF (s.sample_json->>'horizontal_crs' LIKE 'EPSG:4326 assumed%') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'CRS uncertainty lost';
  END IF;
  IF (s.sample_json->>'scientific_warning' LIKE '%not surge residual%') IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'science warning missing';
  END IF;
  WITH vals AS (
    SELECT r,ord FROM jsonb_array_elements(s.sample_json->'records') WITH ORDINALITY AS x(r,ord)
  )
  SELECT count(*),count(DISTINCT r->>'t'),
    count(*) FILTER(WHERE r->>'t' IS NULL OR r->>'v' IS NULL OR r->>'s' IS NULL),
    count(*) FILTER(WHERE r->>'t' IS DISTINCT FROM
        to_char(timestamp '2024-09-27' + (ord-1)*interval '120 minutes','YYYY-MM-DD HH24:MI')
      OR r->>'q' IS DISTINCT FROM 'v' OR r->>'f' IS DISTINCT FROM '0,0,0,0'
      OR (r->>'v')::numeric NOT BETWEEN -20 AND 30
      OR (r->>'s')::numeric NOT BETWEEN 0 AND 10),
    count(*) FILTER(WHERE r->>'t' IS NOT NULL)
  INTO n,distinct_n,missing_n,bad_n,expected_n FROM vals;
  IF (n=12 AND distinct_n=12 AND missing_n=0 AND bad_n=0 AND expected_n=12) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'record count, cadence, missingness, duplicate, quality or range failure';
  END IF;
  SELECT count(*) INTO rights_n FROM research.source_usage_rights_v0
  WHERE source_id='noaa.coops.water-levels'
    AND product_scope=s.rights_scope
    AND use_case IN ('internal_research','internal_neon_source_sample')
    AND rights_result='allowed' AND NOT scientific_model_admission AND NOT original_asset_admitted;
  IF (rights_n=2) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'missing exact scoped rights records';
  END IF;
  SELECT structural_checks_pass,review_flags INTO STRICT audit_pass,flags
  FROM research.source_sample_quality_audit_v1 WHERE sample_id=s.sample_id;
  IF (audit_pass) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'structural QC failed';
  END IF;
  IF ('ORIGINAL_BYTE_PERSISTENCE_NOT_MARKED_AUTHORIZED'=ANY(flags)) IS NOT TRUE THEN
    RAISE EXCEPTION '%', 'expected raw-persistence review flag absent';
  END IF;
  RAISE NOTICE 'PASS sample_id %, 12 unique original observations, rights=2, hash, cadence, ranges, quality, provenance and research-only gate',s.sample_id;
END $$;
