#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Source-locked valid-on-Kyrill 2007 DWD geography + MAX gust sensor histories.

Strictly time-join ORIGINAL station metadata ZIPs for 17-20 January 2007.
The records prove reported station/instrument fields, not measurement accuracy,
wind-field representativeness, measured building losses or annual CAT risk.
"""
from __future__ import annotations

import argparse
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from scripts.dwd_kyrill_2007_station_metadata_probe_v0 import (
    STATIONS, inspect_original_metadata, MetadataProbeBlocked,
)

CONTRACT = 'OC_DWD_KYRILL_2007_THREE_STATION_TIME_VALID_SOURCE_HISTORY_V0'
PINNED_SHA = {
    '00433':'8c683f7d01de4461f731bb07837818a1a87ba9c9bbff2f3c4a3774e2730c51f6',
    '01262':'a6c3e4bd40b37f26422a6cda5c0be1ebd760d2f1e3343a368953af44dea2684e',
    '03379':'5525ce5656d1231c5eb0ecbe1b4b482f60b84d41262fa0ff22a1f46643da5da3',
}
# Separate non-admitting candidate version observed 2026-12-04 in
# GitHub run 47237664820, job 144720810312. Do not replace historical pins.
CANDIDATE_20261204_SHA = {
    '00433':'5c176b6f913d5e99f69cd9af6770325f0526839c8b5074e1dc04ef99dc2e60fd',
    '01262':'cc2bc59c99d3b24a48bcd97ca1032902a921a01e68569c61cd3a3e36e6388aa2',
    '03379':'5e4cc86ccbf0e9d7effcea35736e0ee1fa12a21bf45e85276c4f0284f8671504',
}
# New independent observation: run 47942441280 / job 147059152913.
CANDIDATE_20261207_SHA = {
    '00433':'4abb74ac7d58ce3410bb4b24af57c1ced9c17093fd586b258be204d5c92b6155',
    '01262':'d30211158ca287c6f8499c5f31f150d035577ef1d28a92fd986a7d93e3d9da94',
    '03379':'ec320473abf755690ac1a316464ad47273a7ac620dce41419ec15ab5050da415',
}

# Original response identities observed in run 48085717048/job 147545523503.
# Candidate field comparison has not yet been executed for these exact bytes.
CANDIDATE_20261208_SHA = {
    '00433':'2acabd0f1a13f98e068e949f43100a7a4a7195be6015c3903acaf9facdf5858b',
    '01262':'db24cb244dce75366348bbb97c2ae9c5ff17aa4c1d65581b852efb92e47270cf',
    '03379':'7de7515aed2222b3d81c96ffe0c5bf01a7da9acac0876fa79cdf0a44e9bd8266',
}

def observed_candidate_versions() -> dict:
    return {'2026-12-04': CANDIDATE_20261204_SHA,
            '2026-12-07': CANDIDATE_20261207_SHA,
            '2026-12-08': CANDIDATE_20261208_SHA}

EXPECTED_2007 = {
    '00433':('52.4675','13.4021','47.72','10','Windsensor Classic 4.3303'),
    '01262':('48.3574','11.8078','443.60','10','Windsensor Classic 4.3303 (DWDSYN)'),
    '03379':('48.1632','11.5429','515.37','29.28','Windsensor Classic 4.3303'),
}
START='20070117'
END='20070120'

class DWDStationHistoryBlocked(ValueError):
    pass


def _date(value: str) -> str:
    if type(value) is not str or len(value)!=8 or not value.isascii() or not value.isdigit():
        raise DWDStationHistoryBlocked('provider date must be 8-digit YYYYMMDD')
    try: datetime.strptime(value,'%Y%m%d')
    except ValueError as e: raise DWDStationHistoryBlocked('unphysical provider date') from e
    return value


def _number(value: str, low: str, high: str) -> str:
    try: d=Decimal(value.strip())
    except InvalidOperation as e: raise DWDStationHistoryBlocked('invalid station geography or instrument number') from e
    if not d.is_finite() or not Decimal(low)<=d<=Decimal(high):
        raise DWDStationHistoryBlocked('station geography or sensor height out of bound')
    return str(d)


def _rows(z: ZipFile, member: str, header_prefix: tuple[str,...]) -> list[list[str]]:
    try: raw=z.read(member)
    except KeyError as e: raise DWDStationHistoryBlocked('required exact historical metadata TXT member absent') from e
    try: lines=raw.decode('utf-8-sig').splitlines()
    except UnicodeDecodeError: lines=raw.decode('cp1252').splitlines()
    useful=[x for x in lines if x.strip() and not x.startswith(('Legende:', 'generiert:'))]
    if not useful or len(useful)>1000:
        raise DWDStationHistoryBlocked('metadata TXT empty or unbounded')
    hdr=tuple(x.strip() for x in useful[0].split(';'))
    if hdr[:len(header_prefix)] != header_prefix:
        raise DWDStationHistoryBlocked('actual metadata header deviates from reviewed original')
    result=[]
    for line in useful[1:]:
        parts=[x.strip() for x in line.split(';')]
        if len(parts)<len(header_prefix):
            raise DWDStationHistoryBlocked('short metadata row')
        result.append(parts)
    return result


def _on_window(rows: list[list[str]], station: str, idx_from: int, idx_until: int,
               *, subset: str | None = None) -> list[list[str]]:
    chosen=[]
    for r in rows:
        if r[0].zfill(5)!=station:
            raise DWDStationHistoryBlocked('wrong station ID inside original source metadata')
        if subset is not None and r[4]!=subset:
            continue
        first=_date(r[idx_from]);last=_date(r[idx_until]) if r[idx_until] else '99991231'
        if first>last: raise DWDStationHistoryBlocked('reversed DWD station validity interval')
        if first<=START and END<=last:
            chosen.append(r)
    if len(chosen)!=1:
        raise DWDStationHistoryBlocked('missing or multiple full-Kyrill-window source interval rows')
    return chosen


def validate_station_metadata(raw: bytes, *, station: str, override_digest: str | None=None,
                              candidate_version: str | None=None,
                              _diagnostic_only: bool=False) -> dict:
    if station not in STATIONS: raise DWDStationHistoryBlocked('unknown source station')
    shape=inspect_original_metadata(raw,station=station)
    digest=sha256(raw).hexdigest()
    if _diagnostic_only:
        if candidate_version is not None or override_digest is not None:
            raise DWDStationHistoryBlocked('diagnostic cannot be combined with source pins')
    elif candidate_version is not None:
        versions = observed_candidate_versions()
        if (candidate_version not in versions or override_digest is not None
                or digest != versions[candidate_version][station]):
            raise DWDStationHistoryBlocked('unreviewed candidate version SHA256')
    elif digest!=(override_digest if override_digest is not None else PINNED_SHA[station]):
        raise DWDStationHistoryBlocked('original station metadata ZIP SHA256 differs from reviewed provider proof')
    prefix=f'Metadaten_Geographie_{station}.txt'
    sensor=f'Metadaten_Geraete_Windgeschwindigkeit_Maxwind_{station}.txt'
    parameter=f'Metadaten_Parameter_{station}.txt'
    with ZipFile(BytesIO(raw)) as z:
        geo=_on_window(_rows(z,prefix,('Stations_id','Stationshoehe','Geogr.Breite','Geogr.Laenge','von_datum','bis_datum','Stationsname')),
                       station,4,5)[0]
        inst=_on_window(_rows(z,sensor,('Stations_ID','Stationsname','Geo. Laenge [Grad]','Geo. Breite [Grad]',
                                         'Stationshoehe [m]','Geberhoehe ueber Grund [m]','Von_Datum','Bis_Datum','Geraetetyp Name','Messverfahren')),
                       station,6,7)[0]
        param=_on_window(_rows(z,parameter,('Stations_ID','Von_Datum','Bis_Datum','Stationsname','Parameter','Parameterbeschreibung','Einheit')),
                        station,1,2,subset='FX_10')[0]
        # Matching the FX_10 identifier is insufficient if its physical unit drifts.
        # Candidate-only replay must fail closed before any source qualification.
        if param[6] != ('m/sec' if candidate_version is not None or _diagnostic_only else 'm/s'):
            raise DWDStationHistoryBlocked('FX_10 source unit changed from m/s')
        if not param[5].strip() or not inst[9].strip():
            raise DWDStationHistoryBlocked('missing FX_10 description or instrument measurement method')
        got=(_number(geo[2],'-90','90'),_number(geo[3],'-180','180'),
             _number(geo[1],'-500','9000'),_number(inst[5],'0.01','300'),inst[8])
        want=EXPECTED_2007[station]
        if got!=want:
            raise DWDStationHistoryBlocked('reviewed 2007 source geography, sensor height or type changed')
        if (abs(Decimal(inst[2])-Decimal(geo[3]))>Decimal('0.02') or
            abs(Decimal(inst[3])-Decimal(geo[2]))>Decimal('0.02') or
            abs(Decimal(inst[4])-Decimal(geo[1]))>Decimal('0.1')):
            raise DWDStationHistoryBlocked('source instrument and geography inconsistent')
        return {
          'contract':CONTRACT,'station_id':station,
          'source_original_metadata_zip_sha256':digest,
          'source_original_zip_byte_length':len(raw),
          'source_geography_member_sha256':sha256(z.read(prefix)).hexdigest(),
          'source_maxwind_device_member_sha256':sha256(z.read(sensor)).hexdigest(),
          'source_parameter_member_sha256':sha256(z.read(parameter)).hexdigest(),
          'geography_latitude_deg':got[0],'geography_longitude_deg':got[1],
          'geography_station_altitude_m':got[2],
          'maxwind_instrument_sensor_height_over_ground_m':got[3],
          'maxwind_instrument_model':got[4],
          'geography_interval_start':geo[4],'geography_interval_end':geo[5] or None,
          'maxwind_instrument_interval_start':inst[6],'maxwind_instrument_interval_end':inst[7] or None,
          'FX_10_parameter_interval_start':param[1],'FX_10_parameter_interval_end':param[2] or None,
          'valid_for_complete_2007_01_17_through_2007_01_20':True,
          'historical_2007_station_sensor_source_join_verified':override_digest is None and candidate_version is None and not _diagnostic_only,
          **({'candidate_version':candidate_version, 'candidate_fields_match_reviewed_2007':True,
              'candidate_unit_spelling_review_required':True, 'scientific_model_admitted':False}
             if candidate_version is not None else {}),
          **({'unreviewed_observation':True, 'scientific_model_admitted':False}
             if _diagnostic_only else {}),
          'QN1_data_reclassified_as_QN3':False,
          'historical_DWD_observation_QN1_or_QN3_independently_rechecked_here':False,
          'station_point_identical_to_CLIMK_fictional_marker':False,
          'physical_wind_calibrated':False,'vulnerability_calibrated':False,
          'annual_AAL':None,'annual_AEP':None,'annual_OEP':None,
        }


# Field-wise comparison of reviewed station metadata, NOT archive equivalence.
REVIEWED_STATION_FIELDS = (
    'geography_latitude_deg', 'geography_longitude_deg',
    'geography_station_altitude_m', 'maxwind_instrument_sensor_height_over_ground_m',
    'maxwind_instrument_model', 'geography_interval_start', 'geography_interval_end',
    'maxwind_instrument_interval_start', 'maxwind_instrument_interval_end',
    'FX_10_parameter_interval_start', 'FX_10_parameter_interval_end',
    'valid_for_complete_2007_01_17_through_2007_01_20',
)


def compare_candidate_receipt(candidate: dict, historical: dict) -> dict:
    """Compare only allowlisted historical fields; never promote new bytes."""
    station = candidate.get('station_id')
    if (station not in STATIONS or historical.get('station_id') != station
            or historical.get('source_original_metadata_zip_sha256') != PINNED_SHA[station]
            or historical.get('historical_2007_station_sensor_source_join_verified') is not True
            or candidate.get('historical_2007_station_sensor_source_join_verified') is not False
            or candidate.get('scientific_model_admitted') is not False
            or candidate.get('candidate_fields_match_reviewed_2007') is not True):
        raise DWDStationHistoryBlocked('unreviewed candidate or historical receipt')
    version = candidate.get('candidate_version')
    versions = observed_candidate_versions()
    if (version not in versions
            or candidate.get('source_original_metadata_zip_sha256') != versions[version][station]):
        raise DWDStationHistoryBlocked('unreviewed candidate receipt version')
    if any(field not in candidate or field not in historical for field in REVIEWED_STATION_FIELDS):
        raise DWDStationHistoryBlocked('incomplete historical comparison fields')
    changed = [field for field in REVIEWED_STATION_FIELDS if candidate[field] != historical[field]]
    return {'station_id': station, 'candidate_version': version,
            'historical_sha256': PINNED_SHA[station],
            'candidate_sha256': versions[version][station],
            'reviewed_fields_compared': len(REVIEWED_STATION_FIELDS),
            'changed_reviewed_fields': changed,
            'all_reviewed_fields_equal': not changed,
            'historical_archive_equivalence_verified': False,
            'scientific_model_admitted': False}


def diagnose_current_station_metadata(raw: bytes, *, station: str, historical: dict) -> dict:
    """Compare fresh mutable source bytes; unknown hashes are NEVER admitted."""
    if (station not in STATIONS or historical.get('station_id') != station
            or historical.get('source_original_metadata_zip_sha256') != PINNED_SHA[station]
            or historical.get('historical_2007_station_sensor_source_join_verified') is not True):
        raise DWDStationHistoryBlocked('unreviewed historical receipt')
    current = validate_station_metadata(raw, station=station, _diagnostic_only=True)
    if any(field not in current or field not in historical for field in REVIEWED_STATION_FIELDS):
        raise DWDStationHistoryBlocked('incomplete historical comparison fields')
    changed = [field for field in REVIEWED_STATION_FIELDS if current[field] != historical[field]]
    return {'station_id': station, 'observed_sha256': sha256(raw).hexdigest(),
            'observed_bytes': len(raw), 'reviewed_fields_compared': len(REVIEWED_STATION_FIELDS),
            'changed_reviewed_fields': changed, 'all_reviewed_fields_equal': not changed,
            'historical_archive_equivalence_verified': False,
            'historical_2007_station_sensor_source_join_verified': False,
            'unreviewed_observation': True, 'scientific_model_admitted': False}


# Already replayed observation archives, separate from mutable metadata ZIPs.
OBSERVATION_ARCHIVE_PINS = {
    '00433': (2292326, '56d4e4d64958ca1dc926af58dabed796c550e2ff4969f81868cfb797b1ed891e'),
    '01262': (2293243, 'ca273211d92b48449c1e92e140a3b6c5b4c99999307aa1ef2fad4fcb6c486fca'),
    '03379': (2643542, '4a5abf0fdfbf073cee91179f018863e871a496e23199d8c9476d96ff934f0ff7'),
}


def compare_observation_archive_metadata(raw: bytes, *, station: str, receipt: dict) -> dict:
    """Check exact historical member identities without reading measurement rows."""
    if station not in OBSERVATION_ARCHIVE_PINS or receipt.get('station_id') != station:
        raise DWDStationHistoryBlocked('unreviewed observation archive station')
    size, digest = OBSERVATION_ARCHIVE_PINS[station]
    if type(raw) is not bytes or len(raw) != size or sha256(raw).hexdigest() != digest:
        raise DWDStationHistoryBlocked('observation archive identity drift')
    targets = (
        ('geography', f'Metadaten_Geographie_{station}.txt', 'source_geography_member_sha256'),
        ('device', f'Metadaten_Geraete_Windgeschwindigkeit_Maxwind_{station}.txt', 'source_maxwind_device_member_sha256'),
        ('parameter', f'Metadaten_Parameter_{station}.txt', 'source_parameter_member_sha256'),
    )
    members = {}
    with ZipFile(BytesIO(raw)) as archive:
        if len(archive.infolist()) > 128:
            raise DWDStationHistoryBlocked('unbounded observation archive directory')
        for label, name, key in targets:
            matches = [info for info in archive.infolist() if info.filename == name]
            if not matches:
                members[label] = 'absent'
                continue
            if len(matches) != 1 or not 0 < matches[0].file_size <= 200000:
                raise DWDStationHistoryBlocked('ambiguous or unbounded metadata member')
            with archive.open(matches[0]) as member:
                content = member.read(200001)
            if len(content) != matches[0].file_size:
                raise DWDStationHistoryBlocked('metadata member size mismatch')
            members[label] = ('identical' if sha256(content).hexdigest() == receipt[key] else 'different')
    return {'station_id': station, 'observation_archive_sha256': digest,
            'historical_member_comparison': members,
            'all_three_members_identical': all(v == 'identical' for v in members.values()),
            'original_metadata_zip_recovered': False, 'scientific_model_admitted': False}


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    for station in STATIONS:p.add_argument('--zip-'+station,required=True,type=Path)
    args=p.parse_args()
    results=[]
    for station in STATIONS:
        path=getattr(args,'zip_'+station)
        if path.is_symlink() or not path.is_file():
            p.error('original metadata must be a regular downloaded ZIP')
        results.append(validate_station_metadata(path.read_bytes(),station=station))
    print(json.dumps({'contract':CONTRACT,'stations':results,'scientific_model_admitted':False},sort_keys=True,indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())
