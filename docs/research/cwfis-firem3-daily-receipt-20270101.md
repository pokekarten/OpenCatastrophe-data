# CWFIS FireM3 dated satellite detection source receipt

Canadian Forest Service, Canadian Wildland Fire Information System (CWFIS), Natural Resources Canada, Northern Forestry Centre, Edmonton, Alberta. [Data licence](https://cwfis.cfs.nrcan.gc.ca/downloads/licence.txt), Open Government Licence Canada with attribution. This is an aggregate transformation; no coordinates or original CSV stored.

Existing discovery ID `ca.nrcan.cwfis-operational`; actual original files retrieved 2027-01-01:

- [2026-01-13](https://cwfis.cfs.nrcan.gc.ca/downloads/hotspots/20260113.csv), exact earlier Neon sample307 response SHA; 166 detections / 19 distinct times.
- [2026-01-14](https://cwfis.cfs.nrcan.gc.ca/downloads/hotspots/20260114.csv), new original SHA, 948 detections / 62 distinct times.
- Jan12 2026, Jan13 2025 and Jan13 2024 direct date URLs returned 404; coverage unknown, not a zero-fire day or an assertion that historic archive is absent.

The parser uses explicit supplied day and original SHA, validates the 13 fields, time and coordinate ranges, reports exact sensor/time/coordinate key count without retaining coordinates. No distinct event, regional exposure, country-specific count, no-fire coverage, modeled fire intensity or insured loss inferred. Duplicate keys would remain distinct source records but separate key count. Two tests normal and optimized against actual originals, independent SQLite per-date sensor/time/key aggregation and invalid hash/date/empty rejected. CLI SHA256 for Jan14 aggregate is 6dc1862ba30851433da1d809407106fd89f8f37bf06b515a164567a758ec988f. No full repository suite rerun for this standalone adapter; no private CI.

    CWFIS_RAW_DIR=/path/to/archives python -B -m unittest discover -s tests -p test_cwfis_firem3_daily_receipt.py
    python -B scripts/cwfis_firem3_daily_receipt.py /path/to/20260114.csv --day 2026-01-14 --sha256 453f73c328c413afbda1825d5aaaee37e12b9ab981c814bf7a50ec9ac7185688

NextGen #3416 existing consumer and prior retained sample used; subsequent dates can be consumed without changing parser. Next actual historical provider archive/version and independently validated perimeter join.
