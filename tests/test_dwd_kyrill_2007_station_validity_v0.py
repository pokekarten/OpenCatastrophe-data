# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Artificial ZIP fixtures verify date intersection; no original data claim."""
import hashlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.dwd_kyrill_2007_station_validity_v0 import (
 validate_station_metadata,DWDStationHistoryBlocked,_date,_on_window,CONTRACT,
 EXPECTED_2007,STATIONS,
)

def fake(station,*,geo=None,device=None,parameter=None):
 lat,lon,alt,height,model=EXPECTED_2007[station];sid=str(int(station))
 geo=geo if geo is not None else (
    f'Stations_id;Stationshoehe;Geogr.Breite;Geogr.Laenge;von_datum;bis_datum;Stationsname\n'
    f'{sid};{alt};{lat};{lon};20060101;20081231;TEST\n')
 device=device if device is not None else (
    f'Stations_ID;Stationsname;Geo. Laenge [Grad];Geo. Breite [Grad];Stationshoehe [m];Geberhoehe ueber Grund [m];Von_Datum;Bis_Datum;Geraetetyp Name;Messverfahren;eo\n'
    f'{sid};TEST;{lon};{lat};{alt};{height};20060101;20081231;{model};wind;eo;\n')
 parameter=parameter if parameter is not None else (
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    f'{sid};20060101;20081231;TEST;FX_10;Maxwind;m/s\n')
 mem={f'Metadaten_Geographie_{station}.txt':geo,
      f'Metadaten_Geraete_Windgeschwindigkeit_Maxwind_{station}.txt':device,
      f'Metadaten_Parameter_{station}.txt':parameter}
 z=io.BytesIO()
 with ZipFile(z,'w') as f:
  for k,v in mem.items():f.writestr(k,v)
 return z.getvalue()

class TestKyrill2007StationHistory(unittest.TestCase):
 def test_observation_metadata_comparison_does_not_promote_archive(self):
  from scripts.dwd_kyrill_2007_station_validity_v0 import compare_observation_archive_metadata
  station='00433'
  raw=fake(station)
  with ZipFile(io.BytesIO(raw)) as z:
   expected=hashlib.sha256(z.read(f'Metadaten_Geographie_{station}.txt')).hexdigest()
  receipt={'station_id':station,'source_geography_member_sha256':expected,
           'source_maxwind_device_member_sha256':'0'*64,'source_parameter_member_sha256':'0'*64}
  module='scripts.dwd_kyrill_2007_station_validity_v0.OBSERVATION_ARCHIVE_PINS'
  with patch(module,{station:(len(raw),hashlib.sha256(raw).hexdigest())}):
   result=compare_observation_archive_metadata(raw,station=station,receipt=receipt)
   self.assertEqual(result['historical_member_comparison'],
                    {'geography':'identical','device':'different','parameter':'different'})
   self.assertFalse(result['all_three_members_identical'])
   self.assertFalse(result['original_metadata_zip_recovered'])
   self.assertFalse(result['scientific_model_admitted'])
   with self.assertRaisesRegex(DWDStationHistoryBlocked,'identity drift'):
    compare_observation_archive_metadata(raw+b'x',station=station,receipt=receipt)

 def test_candidate_receipt_compares_interval_boundaries_without_promotion(self):
  from scripts.dwd_kyrill_2007_station_validity_v0 import (
      compare_candidate_receipt, REVIEWED_STATION_FIELDS, PINNED_SHA, CANDIDATE_20261207_SHA)
  station='00433'
  base={field:'reviewed' for field in REVIEWED_STATION_FIELDS}
  historical={**base,'station_id':station,
              'historical_2007_station_sensor_source_join_verified':True,
              'source_original_metadata_zip_sha256':PINNED_SHA[station]}
  candidate={**base,'station_id':station,
             'historical_2007_station_sensor_source_join_verified':False,
             'scientific_model_admitted':False,'candidate_fields_match_reviewed_2007':True,
             'candidate_version':'2026-12-07',
             'source_original_metadata_zip_sha256':CANDIDATE_20261207_SHA[station]}
  result=compare_candidate_receipt(candidate,historical)
  self.assertTrue(result['all_reviewed_fields_equal'])
  self.assertFalse(result['historical_archive_equivalence_verified'])
  candidate['FX_10_parameter_interval_end']='changed'
  result=compare_candidate_receipt(candidate,historical)
  self.assertEqual(result['changed_reviewed_fields'],['FX_10_parameter_interval_end'])
  self.assertFalse(result['all_reviewed_fields_equal'])
  self.assertFalse(result['scientific_model_admitted'])
  del candidate['geography_interval_start']
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'incomplete'):
   compare_candidate_receipt(candidate,historical)
  candidate['scientific_model_admitted']=True
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'unreviewed'):
   compare_candidate_receipt(candidate,historical)

 def test_fresh_unpinned_diagnostic_never_admits_even_if_all_fields_match(self):
  from scripts.dwd_kyrill_2007_station_validity_v0 import diagnose_current_station_metadata, PINNED_SHA
  station='00433'
  raw=fake(station)
  baseline=validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())
  baseline.update(source_original_metadata_zip_sha256=PINNED_SHA[station],
                  historical_2007_station_sensor_source_join_verified=True)
  def candidate(unit):
   return fake(station,parameter=(
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    f'433;20060101;20081231;TEST;FX_10;Maxwind;{unit}\n'))
  current=candidate('m/sec')
  result=diagnose_current_station_metadata(current,station=station,historical=baseline)
  self.assertTrue(result['all_reviewed_fields_equal'])
  self.assertEqual(result['observed_sha256'],hashlib.sha256(current).hexdigest())
  self.assertTrue(result['unreviewed_observation'])
  for key in ('historical_archive_equivalence_verified','scientific_model_admitted',
              'historical_2007_station_sensor_source_join_verified'):
   self.assertFalse(result[key])
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'SHA256'):
   validate_station_metadata(current,station=station)
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'source unit changed'):
   diagnose_current_station_metadata(candidate('km/h'),station=station,historical=baseline)
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'cannot be combined'):
   validate_station_metadata(current,station=station,_diagnostic_only=True,
                             override_digest=hashlib.sha256(current).hexdigest())

 def test_date_validation(self):
  self.assertEqual(_date('20070118'),'20070118')
  for x in ('20070230','2007111','abc10101','200701180','2007011x'):
   with self.subTest(x=x),self.assertRaises(DWDStationHistoryBlocked):_date(x)

 def test_all_three_fake_stations_no_provenance_promotion(self):
  for station in STATIONS:
   with self.subTest(station=station):
    raw=fake(station);r=validate_station_metadata(raw,station=station,
                              override_digest=hashlib.sha256(raw).hexdigest())
    self.assertEqual(r['contract'],CONTRACT)
    self.assertFalse(r['historical_2007_station_sensor_source_join_verified'])
    self.assertEqual(r['maxwind_instrument_sensor_height_over_ground_m'],EXPECTED_2007[station][3])
    self.assertTrue(r['valid_for_complete_2007_01_17_through_2007_01_20'])
    self.assertFalse(r['QN1_data_reclassified_as_QN3'])
    self.assertIsNone(r['annual_AEP'])

 def test_unpinned_fake_source_rejected(self):
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'SHA256'):
   validate_station_metadata(fake('03379'),station='03379')

 def test_missing_valid_date_gap_fails(self):
  station='03379';sid='3379'
  geo='Stations_id;Stationshoehe;Geogr.Breite;Geogr.Laenge;von_datum;bis_datum;Stationsname\n'
  geo+=f'{sid};515.37;48.1632;11.5429;20060101;20070117;TEST\n'
  geo+=f'{sid};515.37;48.1632;11.5429;20070119;20081231;TEST\n'
  raw=fake(station,geo=geo)
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'missing or multiple'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

 def test_overlapping_2007_instrument_rows_fail(self):
  station='00433';sid='433';lat,lon,alt,height,model=EXPECTED_2007[station]
  header='Stations_ID;Stationsname;Geo. Laenge [Grad];Geo. Breite [Grad];Stationshoehe [m];Geberhoehe ueber Grund [m];Von_Datum;Bis_Datum;Geraetetyp Name;Messverfahren;eo\n'
  row=f'{sid};TEST;{lon};{lat};{alt};{height};20060101;20081231;{model};wind;eo;\n'
  raw=fake(station,device=header+row+row)
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'missing or multiple'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

 def test_modified_sensor_height_fails(self):
  station='03379';raw=fake(station)
  with ZipFile(io.BytesIO(raw)) as f:
   members={n:f.read(n).decode() for n in f.namelist()}
  target=f'Metadaten_Geraete_Windgeschwindigkeit_Maxwind_{station}.txt'
  members[target]=members[target].replace(';29.28;',';10;')
  b=io.BytesIO()
  with ZipFile(b,'w') as f:
   for k,v in members.items():f.writestr(k,v)
  forged=b.getvalue()
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'height or type changed'):
   validate_station_metadata(forged,station=station,override_digest=hashlib.sha256(forged).hexdigest())

 def test_invalid_parameter_fx10_fails(self):
  station='01262';raw=fake(station,parameter='Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n1262;20060101;20081231;TEST;DX_10;Direction;deg\n')
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'missing or multiple'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

class TestSourceUnitDrift(unittest.TestCase):
 def test_fx10_unit_changed_to_kmh_is_rejected_even_when_dates_match(self):
  station='00433'
  raw=fake(station,parameter=(
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    '433;20060101;20081231;TEST;FX_10;Maxwind;km/h\n'))
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'source unit changed'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

 def test_current_dwd_m_per_sec_spelling_stays_blocked_without_source_review(self):
  # Observed in the exact-head source diagnostic for all three stations.
  # A physically plausible spelling is not an authenticated source revision.
  for station in STATIONS:
   with self.subTest(station=station):
    sid=str(int(station))
    raw=fake(station,parameter=(
      'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
      f'{sid};20060101;20081231;TEST;FX_10;Maxwind;m/sec\n'))
    with self.assertRaisesRegex(DWDStationHistoryBlocked,'source unit changed'):
     validate_station_metadata(raw,station=station,
                               override_digest=hashlib.sha256(raw).hexdigest())
    # The source pin must independently reject the same synthetic archive.
    with self.assertRaisesRegex(DWDStationHistoryBlocked,'SHA256'):
     validate_station_metadata(raw,station=station)

 def test_separate_candidate_pin_never_promotes_historical_join(self):
  station='00433'
  raw=fake(station,parameter=(
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    '433;20060101;20081231;TEST;FX_10;Maxwind;m/sec\n'))
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'candidate version SHA256'):
   validate_station_metadata(raw,station=station,candidate_version='2026-12-04')
  module='scripts.dwd_kyrill_2007_station_validity_v0.CANDIDATE_20261204_SHA'
  with patch(module,{station:hashlib.sha256(raw).hexdigest()}):
   result=validate_station_metadata(raw,station=station,candidate_version='2026-12-04')
   self.assertTrue(result['candidate_fields_match_reviewed_2007'])
   self.assertTrue(result['candidate_unit_spelling_review_required'])
   self.assertFalse(result['historical_2007_station_sensor_source_join_verified'])
   self.assertFalse(result['scientific_model_admitted'])
   with self.assertRaisesRegex(DWDStationHistoryBlocked,'candidate version SHA256'):
    validate_station_metadata(raw,station=station,candidate_version='2026-12-04',
                              override_digest=hashlib.sha256(raw).hexdigest())
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'SHA256'):
   validate_station_metadata(raw,station=station)

 def test_candidate_versions_are_distinct_and_not_interchangeable(self):
  from scripts.dwd_kyrill_2007_station_validity_v0 import observed_candidate_versions, PINNED_SHA
  versions=observed_candidate_versions()
  self.assertEqual(set(versions),{'2026-12-04','2026-12-07','2026-12-08'})
  for station in STATIONS:
   self.assertEqual(len({PINNED_SHA[station],*(x[station] for x in versions.values())}),4)
  raw=fake('00433',parameter=(
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    '433;20060101;20081231;TEST;FX_10;Maxwind;m/sec\n'))
  module='scripts.dwd_kyrill_2007_station_validity_v0.CANDIDATE_20261207_SHA'
  with patch(module,{'00433':hashlib.sha256(raw).hexdigest()}):
   result=validate_station_metadata(raw,station='00433',candidate_version='2026-12-07')
   self.assertEqual(result['candidate_version'],'2026-12-07')
   self.assertFalse(result['historical_2007_station_sensor_source_join_verified'])
   for wrong in ('2026-12-04','unknown'):
    with self.assertRaisesRegex(DWDStationHistoryBlocked,'candidate version SHA256'):
     validate_station_metadata(raw,station='00433',candidate_version=wrong)

 def test_missing_parameter_description_rejected(self):
  station='01262'
  raw=fake(station,parameter=(
    'Stations_ID;Von_Datum;Bis_Datum;Stationsname;Parameter;Parameterbeschreibung;Einheit\n'
    '1262;20060101;20081231;TEST;FX_10;;m/s\n'))
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'missing FX_10 description'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

 def test_missing_instrument_method_rejected(self):
  station='03379';sid='3379';lat,lon,alt,height,model=EXPECTED_2007[station]
  device=('Stations_ID;Stationsname;Geo. Laenge [Grad];Geo. Breite [Grad];Stationshoehe [m];Geberhoehe ueber Grund [m];Von_Datum;Bis_Datum;Geraetetyp Name;Messverfahren;eo\n'
          f'{sid};TEST;{lon};{lat};{alt};{height};20060101;20081231;{model};;eo;\n')
  raw=fake(station,device=device)
  with self.assertRaisesRegex(DWDStationHistoryBlocked,'instrument measurement method'):
   validate_station_metadata(raw,station=station,override_digest=hashlib.sha256(raw).hexdigest())

if __name__=='__main__':unittest.main()
