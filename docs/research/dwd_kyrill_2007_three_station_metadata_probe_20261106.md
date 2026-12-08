<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Kyrill 2007: original DWD station geography and instrument metadata preflight

**Research-only, never science admission or calibration.** The three original historical DWD FX_10 gust archives were replayed in PR #1361 for stations 00433 (Berlin-Tempelhof), 01262 (Munich Airport), 03379 (Munich City). Their historical QN distributions are unequal: 00433/01262 are QN1, 03379 QN3 in the Jan 17–20, 2007 holdout. Source-specific station settings, location and measurement-height **valid on 2007-01-18** have not yet been proven, and no station is identical to the fictional CLIMK model marker.

## Primary DWD documentation and quality meanings

Official 10-minute extreme wind description: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/DESCRIPTION_obsgermany_climate_10min_extreme_wind_en.pdf

- QN=1 is **formal checking only**, QN=2 is individual criteria, and QN=3 is **automated checking and correction**. DWD warns that QN1 ten-minute values can have significant errors. A file living under `historical/` does **not** turn a QN1 observation into QN3.
- FX_10 is the 10-minute maximum gust of the **preceding interval**, with the time label at interval end, UTC after year 2000. It is not automatically the same temporal/statistical operator as the CLIMK event-wide ERA5 grid maximum.
- DWD describes `Meta_Daten_zehn_min_fx_<STATION>.zip` archives per station in `meta_data/` containing station geography, instruments, sensor height, parameters and station-name history: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/meta_data/

## Implemented original metadata-shape probe

The runnable `scripts/dwd_kyrill_2007_station_metadata_probe_v0.py` processes **three original station metadata ZIPs** (00433, 01262 and 03379). It bounds ZIP and expanded sizes, rejects path traversal, symlinks, duplicate or missing geography/device/parameter sources, reads CRC, records ZIP/member SHA-256 hashes, checks encoding, and emits **only short public metadata line previews**. It does **not** export raw wind observations or original ZIPs. Corresponding isolated adversarial tests cover malformed and manipulated archive cases. GitHub Actions workflow `.github/workflows/dwd-kyrill-2007-three-station-metadata-shapes.yml` downloads the three original files to an ephemeral temporary directory and removes them after the run.

This first, **schema-discovery** execution cannot prove a time-valid 2007 instrument or geographic observation point: archive content and relevant temporal interval fields must be inspected before building a strict valid-on-2007-01-18 join. Therefore `source_2007_instrument_validity_resolved`, `source_2007_station_geography_resolved` and `source_2007_sensor_height_resolved` stay **false**. QN1 stays QN1; all vulnerability calibration, spatial dependence fitting, annual event rates, AAL/AEP/OEP and SCR remain out of scope. Next step: use exact authentic metadata schema to implement a source-locked, conflict-aware 2007 temporal validity join and independently check against CLIMK model grid semantics.

## Original-source valid-on-2007 follow-up — successfully replayed

The initial schema probe confirmed the real provider layout: there are multiple instrument metadata files (.txt plus .html), not precisely one `Metadaten_Geraete` file per station. Therefore the first one-of-each assumption was correctly removed as a **discovery-only** classification check; incomplete or ambiguous shape remains explicitly not science-admitted.

The separate `scripts/dwd_kyrill_2007_station_validity_v0.py` now uses exactly three `*.txt` sources per station, including `Metadaten_Geographie`, `Metadaten_Geraete_Windgeschwindigkeit_Maxwind` and `Metadaten_Parameter` for **FX_10**, and requires one and only one interval covering the entire 2007-01-17 through 2007-01-20 window for each. All original ZIP SHA-256 hashes are frozen. Exact source geography, station altitude, instrument class and sensor height must match the independently reviewed DWD result, with a small bounded check of device-versus-geography rounding.

[Original provider source execution](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/42246305755) proved three distinct historical locations and sensors; the later [strict source-evidence replay](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/42246731206) completed **success**. The pinned machine-readable output, three archive SHA-256 values, individual member hashes and time validity intervals are retained in `docs/research/evidence/dwd-kyrill-2007-three-station-history-source-receipt-20261106.md`. A new workflow step checks the exact full JSON against this receipt each time original metadata bytes are fetched. Original ZIPs and raw gust observations remain outside Git.

Scientific interpretation: **Berlin-Tempelhof 10 m/QN1**, **Munich Airport 10 m/QN1**, **Munich City 29.28 m/QN3**. These QN flags originate from the **separate, earlier original FX_10 observation archives**, not the metadata ZIP; the latter establishes historical sensor/geography validity only. Geographic distance from our deliberately fictional CLIMK points is approximately 5.84/29.84/4.26 km respectively. Thus source history is verified, but a matched-grid wind-model performance estimate or adjustment for 29.28 m is not. No observed building loss, frequency, insurer expected loss or annual EP is implied.


## Mutable archive versions: 2026-12-04 and 2026-12-07

The historical 2026-11-06 pins are unchanged. The later original runs
[47237664820](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47237664820)
and [47942441280](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47942441280)
returned distinct ZIPs for all three stations. The historical geography
member SHA-256 remained equal for all three; each instrument and parameter
member changed. The latter run passed 23 focused offline tests but rejected
all three archives as the earlier December candidate. The original November
and December 4 bytes are not recoverable from the listed artifacts (none).

The validator now selects an independently observed candidate by exact
station-specific archive digest and observation date (both December sets
retained). The candidate path checks the historical field values and
separately marks unit-spelling review required, never asserts original
historical byte equivalence or model admission. Unknown new versions are
reported as unreviewed. The strict historical source gate still fails when
its exact archive is unavailable. The December 7 candidate field checks subsequently completed against the
original bytes in [run 47943023406, job 147061162042](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47943023406/job/147061162042)
at 23:18 UTC on 2026-12-07. All three station-specific candidate digests
matched and all three returned fields_match=True, source_admitted=False.

| Station | ZIP bytes | Geography member vs November | Device member vs November | Parameter member vs November |
|---|---:|---|---|---|
| 00433 | 10047 | identical | changed | changed |
| 01262 | 9419 | identical | changed | changed |
| 03379 | 9116 | identical | changed | changed |

The unit-token diagnostic for each station reported an identical five-character
token hash (ffc4b76c4dcde61acf84be9a0903060ddd8e382ca85d3a8d4c5a8b57647ea137).
This is not a new independent unit-conversion proof. The final strict historical
replay still failed. The candidate results must not be used to replace the
November receipt, infer complete historical-byte equivalence, or calibrate wind
losses. Next step: recover the exact November archives from an authorized
versioned archive, or establish a separately reviewed new source contract.
No raw bytes or admission.


## Historical recovery audit (2026-12-08, Europe/Berlin)

The [historical observation archive member comparison](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47945345414/job/147069263198)
revalidated the three pinned 2000–2009 observation archive hashes; all nine
required exact metadata member names were absent. This route did not recover
the November metadata archives. The December 7 candidate field checks again
passed for all three stations without source admission.

The independently inspected [sister-repository acquisition receipt](https://github.com/pokekarten/OpenCatastrophe/blob/8580ba36f85658ecad50e412948c8409ac8c8852/research/ruv_reference_evidence_v1/wind_additional_acquisition_v3.json)
(blob a3a46ea6edf74faa37c1e0e27d1b618c31f392b9) corroborates station
00433's original 10049-byte archive identity. It is not a copy of the ZIP.
Complete recursive main trees of OpenCatastrophe (8580ba36) and
OpenCatastrophe-data (7b82bfaf) contained no ZIP paths. Historical
workflow runs 42246305755, 42246731206, 47237664820, 47945345414 returned
zero artifacts; no data-repository releases were listed. This is not an
exhaustive search of every Git object or external archive.

An independent HTTPS acquisition from the alternate DWD host
`opendatat.dwd.de` at the same extreme_wind/meta_data relative paths
returned these ZIP-byte identities, none equal to the November pins.
SHA-256 was computed from decoded response bytes (implementation checked
against the standard abc test vector):

| Station | Bytes | SHA-256 |
|---|---:|---|
| 00433 | 10047 | f0c299f6454d109208912c3e29c415f845bae76fadf697b0d898fd462a3863cb |
| 01262 | 9148 | 393ab0e6b606906a543542fbf33b1cb5f4954fdc889c775ddc6b5bb259356700 |
| 03379 | 9137 | 15a7e4f00820003933e23434d4c2b792f293adbbe0b00d0fdab6d96b81dfb039 |

Alternate-host bytes are unreviewed candidates, not a substitute for the
historical pins. No semantic comparison of these alternate-host ZIPs is
claimed here. No raw bytes committed, no model admission. The strict replay
remains blocked; seek an authorized versioned archive or separately qualify
a current source contract. Do not silently replace the frozen receipt.


## December 8 field comparison and provider update policy

[Exact-head source run 48094545218, job 147576971404](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/48094545218/job/147576971404)
at 15:31 UTC on 2026-12-08 passed 27 focused synthetic tests (11 + 16).
It downloaded the three exact December 8 candidate ZIPs and compared 12
reviewed fields per station against the frozen November source receipt.

| Station | Archive bytes | Observed SHA-256 | Equal fields | Changed field |
|---|---:|---|---:|---|
| 00433 | 10042 | 2acabd0f1a13f98e068e949f43100a7a4a7195be6015c3903acaf9facdf5858b | 12/12 | none |
| 01262 | 9420 | db24cb244dce75366348bbb97c2ae9c5ff17aa4c1d65581b852efb92e47270cf | 12/12 | none |
| 03379 | 9112 | 7de7515aed2222b3d81c96ffe0c5bf01a7da9acac0876fa79cdf0a44e9bd8266 | 11/12 | FX_10_parameter_interval_end |

All three current candidates cover the complete January 17–20, 2007
window. All three geography-member hashes match the frozen receipt; all
six device/parameter member hashes differ. The current unit token is
`m/sec`, whereas the November validator requires `m/s`. The 35/36
comparison is an unweighted count of twelve selected fields per station,
not an archive identity score, measurement-quality statistic, or validation
of calibrated wind losses. The strict November replay fails.

The [DWD dataset description v24.03, issued 2024-03-29, pp. 1–2](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/BESCHREIBUNG_obsgermany_climate_10min_extreme_wind_de.pdf)
explicitly distinguishes daily updates of station metadata from versioned
historical measurements, defines FX_10 in m/s, and describes the geography,
instrument and parameter history members. Its dataset-level CC BY 4.0
statement (p. 4) is relevant to future retention review, not a blanket
authorization of all assets or a model approval.

Future unknown versions can now be diagnosed without a reviewed hash, but
only with explicit non-admission flags. Current source evidence must not
overwrite the frozen November receipt. For byte-exact November recovery
the unresolved next action is an authorized versioned copy from DWD's
published CDC contact (klima.vertrieb@dwd.de) or another verified historical
archive. No request has been sent and no original ZIP bytes have been
persisted or added to Git by this audit.
