# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Join two historical wind contexts to one frozen fictional 10k NRW roster.

Outputs site/event hazard candidates only. Kyrill's XWS recalibrated 3-second
gust products and Ciara's 96-hour maximum of hourly ERA5 10fg values remain
separate measures. The 2022 physical-building roster is counterfactual for both
historical storms; no observed insurance or loss model is implied.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research_runners"))

import ciara2020_nrw_10k_era5_area_request_v0 as area
import ciara2020_nrw_hu22_10k_google_arco_wind_counterfactual_v0 as ciara
import xws_kyrill_2022_nrw_10k_source_gust_handoff_v0 as kyrill
import xws_kyrill_original_netcdf_hazard_receipt_v0 as xws_source

SCHEMA = "OC_NRW_HU22_KYRILL_CIARA_10K_SITE_EVENT_HAZARD_CANDIDATES_V0"
EXPECTED_SITES = 10_000
EXPECTED_ROWS = 20_000
EVENTS = {
    "KYRILL_2007-01-18": {
        "label": "Kyrill 2007-01-18",
        "event_date": "2007-01-18",
        "time_support": "one source storm footprint; exact event window not asserted",
    },
    "CIARA_2020-02-08_11": {
        "label": "Ciara 2020-02-08 through 2020-02-11",
        "event_date": "2020-02-08/2020-02-11",
        "time_support": "96 contiguous hourly fields, 2020-02-08T00:00Z through 2020-02-11T23:00Z",
    },
}
FIELDS = (
    "FictionalLocNumber", "KreisAGS2022", "EventContext", "EventDateOrWindow",
    "TemporalSupport", "HazardSource", "HazardMetric", "WindGustMS",
    "WindGustLower95MS", "WindGustUpper95MS", "RawGustMS",
    "SourceGridRow", "SourceGridColumn", "SpatialJoin",
    "ExposureIsCounterfactual2022Candidate", "ObservedInsuredSite",
    "LossComputed",
)


class HazardCandidateBlocked(ValueError):
    """The roster, event source, spatial join or nonadmission contract drifted."""


def _read_repacked_roster(path: Path) -> tuple[list[dict[str, str]], dict, dict]:
    contents, manifest, plan = area.content_verified_repacked_source(path)
    reader = csv.DictReader(io.StringIO(contents["location.csv"].decode("utf-8"), newline=""), strict=True)
    sites = list(reader)
    if (len(sites) != EXPECTED_SITES
        or len({site.get("LocNumber") for site in sites}) != EXPECTED_SITES
        or plan.get("public_building_candidates") != EXPECTED_SITES
        or plan.get("source_2022_NRW_counties") != 53
        or plan.get("occupied_grid_nodes_by_public_building_candidates") != 93
        or plan.get("occupied_nodes_count_sha256") != ciara.SOURCE_COUNT_SIGNATURE_SHA256
        or plan.get("historical_source_fictional_building_TIV_EUR") != kyrill.EXPECTED_SYNTH_TIV
        or manifest.get("model_input_approved") is not False
        or manifest.get("physical_building_footprints_are_actual_RV_insured_sites") is not False):
        raise HazardCandidateBlocked("content-verified roster or nonadmission contract drift")
    return sites, manifest, plan


def _ciara_site_rows(
    sites: list[dict[str, str]], matrix: object, plan: dict
) -> list[dict[str, str]]:
    if (not isinstance(matrix, list) or len(matrix) != 10
        or any(not isinstance(row, list) or len(row) != 16 for row in matrix)):
        raise HazardCandidateBlocked("Ciara original 10x16 source grid required")
    counts: dict[tuple[int, int], int] = {}
    tiv_by_cell: dict[tuple[int, int], int] = {}
    selected = []
    for site in sites:
        try:
            lat = area._coordinate(site["Latitude"], "50", "52.8") / area.STEP
            lon = area._coordinate(site["Longitude"], "5.5", "10") / area.STEP
            lat_idx = int(lat.to_integral_value(rounding=area.ROUND_HALF_UP))
            lon_idx = int(lon.to_integral_value(rounding=area.ROUND_HALF_UP))
            row, col = 210 - lat_idx, lon_idx - 23
            value = float(matrix[row][col])
            tiv = int(site["BuildingTIV"])
            site_id = site["LocNumber"]
            kreis = site["LocGroup"][6:]
        except (KeyError, ValueError, TypeError, IndexError, OverflowError) as exc:
            raise HazardCandidateBlocked("Ciara site-to-grid join input invalid or outside grid") from exc
        if (not (0 <= row < 10 and 0 <= col < 16)
            or not (0 <= value <= 150)
            or not (site_id.startswith("SYN-NRW-") and len(kreis) == 5 and kreis.isdecimal())
            or tiv <= 0 or str(tiv) != site["BuildingTIV"]):
            raise HazardCandidateBlocked("Ciara source grid support or fictional roster changed")
        # The frozen 93-cell signature is in source lat/lon grid-step indices,
        # whereas `row`/`col` address the cropped 10x16 matrix.
        source_cell = (lat_idx, lon_idx)
        counts[source_cell] = counts.get(source_cell, 0) + 1
        tiv_by_cell[source_cell] = tiv_by_cell.get(source_cell, 0) + tiv
        selected.append((site_id, kreis, row, col, value))
    if (len(selected) != EXPECTED_SITES or len(counts) != 93
        or sum(tiv_by_cell.values()) != kyrill.EXPECTED_SYNTH_TIV):
        raise HazardCandidateBlocked("Ciara site-level coverage or fictional TIV conservation failed")
    signature = "".join(
        f"{lat_idx}:{lon_idx}:{counts[(lat_idx, lon_idx)]}\n"
        for lat_idx, lon_idx in sorted(counts)
    ).encode("ascii")
    if (hashlib.sha256(signature).hexdigest() != ciara.SOURCE_COUNT_SIGNATURE_SHA256
        or len(counts) != plan.get("occupied_grid_nodes_by_public_building_candidates")):
        raise HazardCandidateBlocked("Ciara site-level joins do not reproduce the frozen 93-cell profile")
    return [
        {
            "FictionalLocNumber": sid,
            "KreisAGS2022": kreis,
            "EventContext": "CIARA_2020-02-08_11",
            "EventDateOrWindow": "2020-02-08/2020-02-11",
            "TemporalSupport": EVENTS["CIARA_2020-02-08_11"]["time_support"],
            "HazardSource": "Google Research ARCO ERA5 / C3S",
            "HazardMetric": "96h maximum of hourly ERA5 10fg gust at nearest 0.25-degree grid centre",
            "WindGustMS": format(value, ".9g"),
            "WindGustLower95MS": "",
            "WindGustUpper95MS": "",
            "RawGustMS": "",
            "SourceGridRow": str(row),
            "SourceGridColumn": str(col),
            "SpatialJoin": "nearest regular 0.25-degree ERA5 grid centre",
            "ExposureIsCounterfactual2022Candidate": "true",
            "ObservedInsuredSite": "false",
            "LossComputed": "false",
        }
        for sid, kreis, row, col, value in selected
    ]


def build_two_event_rows(
    xws_rows: list[dict], ciara_rows: list[dict[str, str]], sites: list[dict[str, str]]
) -> list[dict[str, str]]:
    if (len(xws_rows) != EXPECTED_SITES
        or len(ciara_rows) != EXPECTED_SITES
        or len(sites) != EXPECTED_SITES):
        raise HazardCandidateBlocked("expected one input row per site in each roster")
    xws_by_site = {row.get("FictionalLocNumber"): row for row in xws_rows}
    ciara_by_site = {row.get("FictionalLocNumber"): row for row in ciara_rows}
    site_ids = {row.get("LocNumber") for row in sites}
    if (len(xws_by_site) != EXPECTED_SITES or len(ciara_by_site) != EXPECTED_SITES
        or len(site_ids) != EXPECTED_SITES
        or set(xws_by_site) != site_ids or set(ciara_by_site) != site_ids):
        raise HazardCandidateBlocked("Kyrill, Ciara and canonical site ID rosters differ")
    rows = []
    for site_id in sorted(site_ids):
        k = xws_by_site[site_id]
        rows.append({
            "FictionalLocNumber": site_id,
            "KreisAGS2022": k["KreisAGS2022"],
            "EventContext": "KYRILL_2007-01-18",
            "EventDateOrWindow": "2007-01-18",
            "TemporalSupport": EVENTS["KYRILL_2007-01-18"]["time_support"],
            "HazardSource": "European Windstorm service XWS",
            "HazardMetric": "recalibrated mean 3-second 10m gust; lower/upper fields are source recalibration 95% bounds",
            "WindGustMS": k["KyrillRecalMeanGustMS"],
            "WindGustLower95MS": k["KyrillLower95GustMS"],
            "WindGustUpper95MS": k["KyrillUpper95GustMS"],
            "RawGustMS": k["KyrillRawUncontaminatedGustMS"],
            "SourceGridRow": k["SourceXWSRotatedCellRow"],
            "SourceGridColumn": k["SourceXWSRotatedCellColumn"],
            "SpatialJoin": "WGS84 site transformed to nearest original rotated XWS grid centre",
            "ExposureIsCounterfactual2022Candidate": "true",
            "ObservedInsuredSite": "false",
            "LossComputed": "false",
        })
        rows.append(ciara_by_site[site_id])
    if len(rows) != EXPECTED_ROWS:
        raise HazardCandidateBlocked("expected exactly two event-context rows per fictional site")
    return rows


def require_same_roster_coordinates(
    canonical_sites: list[dict[str, str]],
    kyrill_sites: list[dict[str, str]],
) -> None:
    """Fail closed unless both historical joins use the same IDs and coordinates."""
    canonical_by_id = {site.get("LocNumber"): site for site in canonical_sites}
    kyrill_by_id = {site.get("LocNumber"): site for site in kyrill_sites}
    if (len(canonical_by_id) != len(canonical_sites)
        or len(kyrill_by_id) != len(kyrill_sites)
        or set(canonical_by_id) != set(kyrill_by_id)):
        raise HazardCandidateBlocked("Ciara content roster differs from Kyrill exact-wrapper roster")
    for site_id, site in canonical_by_id.items():
        other = kyrill_by_id[site_id]
        if (site.get("Longitude") != other.get("Longitude")
            or site.get("Latitude") != other.get("Latitude")):
            raise HazardCandidateBlocked("Ciara content roster coordinates differ from Kyrill exact-wrapper roster")


def run(source_zip: Path) -> tuple[bytes, dict]:
    sites, source_manifest, plan = _read_repacked_roster(source_zip)
    # Kyrill's existing strict loader remains pinned to the exact current d472
    # wrapper. It performs another SHA, manifest, member, CRC and roster check.
    kyrill_sites, _ = kyrill.original_fictional_oed(source_zip)
    require_same_roster_coordinates(sites, kyrill_sites)
    source_bytes = {name: xws_source.download(xws_source.ROOT + filename)
                    for name, filename in xws_source.PRODUCTS.items()}
    kyrill_rows, kyrill_receipt = kyrill.join(kyrill_sites, source_bytes)
    kyrill_stream = io.StringIO(newline="")
    kyrill_writer = csv.DictWriter(
        kyrill_stream, fieldnames=kyrill.FIELDS, lineterminator="\n"
    )
    kyrill_writer.writeheader()
    kyrill_writer.writerows(kyrill_rows)
    kyrill_csv_sha256 = hashlib.sha256(
        kyrill_stream.getvalue().encode("utf-8")
    ).hexdigest()
    ciara_receipt = ciara.run_live_counterfactual(include_internal_grid=True)
    matrix = ciara_receipt.pop("_internal_public_10x16_event_peak_gust_mps", None)
    ciara_rows = _ciara_site_rows(sites, matrix, plan)
    rows = build_two_event_rows(kyrill_rows, ciara_rows, sites)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n", extrasaction="raise")
    writer.writeheader()
    writer.writerows(rows)
    payload = stream.getvalue().encode("utf-8")
    manifest = {
        "schema_version": SCHEMA,
        "status": "RESEARCH_ONLY_COUNTERFACTUAL_HAZARD_CANDIDATES_NOT_LOSS",
        "input": {
            "archive_wrapper_sha256": plan["source_derived_10k_wrapper_sha256"],
            "frozen_manifest_sha256": area.REPACKED_MANIFEST_SHA256,
            "account_csv_sha256": area.SOURCE_CSV_SHA256["account.csv"],
            "location_csv_sha256": area.SOURCE_CSV_SHA256["location.csv"],
            "physical_candidate_evidence_sha256": area.SOURCE_CSV_SHA256["physical_candidate_evidence.csv"],
            "original_2022_HU_archive_sha256_from_frozen_manifest": kyrill.EXPECTED_HU_ORIGINAL_SHA,
            "original_HU_archive_downloaded_this_run": False,
        },
        "exposure": {
            "fictional_public_2022_physical_candidates": EXPECTED_SITES,
            "NRW_counties": 53,
            "Ciara_native_0p25_degree_cells": 93,
            "fictional_building_TIV_eur": kyrill.EXPECTED_SYNTH_TIV,
            "actual_RV_insured_sites_observed": False,
            "input_model_admission": False,
        },
        "event_contexts": [
            {
                **EVENTS["KYRILL_2007-01-18"],
                "event_id": "KYRILL_2007-01-18",
                "original_source_product_count": 4,
                "products_are_independent_events": False,
                "wind_source_sha256": dict(xws_source.ORIGINAL_SHA256),
                "source_license": xws_source.EXPECTED_LICENSE,
                "source_attribution": "European Windstorm service; XWS method documentation",
            },
            {
                **EVENTS["CIARA_2020-02-08_11"],
                "event_id": "CIARA_2020-02-08_11",
                "original_hourly_steps": 96,
                "native_grid_values": 160,
                "decoded_grid_sha256": ciara.ORIGINAL_ERA5_MATRIX_SHA256,
                "source": "Google Research ARCO ERA5; underlying C3S/ECMWF",
                "source_license": "Copernicus Licence with C3S attribution",
                "source_attribution": "Copernicus Climate Change Service (C3S), Google Research ARCO-ERA5",
                "raw_GCS_chunk_sha256_verified": False,
            },
        ],
        "hazard_rows": len(rows),
        "unique_site_count": len({row["FictionalLocNumber"] for row in rows}),
        "event_context_count": 2,
        "event_metric_compatibility": False,
        "same_metric_or_time_support_assumed": False,
        "historical_storms_mapped_to_2022_roster_are_counterfactual": True,
        "vulnerability_model_admitted": False,
        "losses_computed": False,
        "policy_terms_are_real_or_insurer_verified": False,
        "actual_RV_insured_site_identity_or_TIV_observed": False,
        "annual_frequency_or_EP_metrics_authorized": False,
        "gross_net_OEP_AEP_authorized": False,
        "native_GUL_IL_CAT_XL_or_retro_executed": False,
        "external_original_provider_bytes_persisted": False,
        "raw_site_hazard_rows_committed_or_published": False,
        "hazard_csv_sha256": hashlib.sha256(payload).hexdigest(),
        "kyrill_summary": {
            "site_count": kyrill_receipt["fictional_geocoded_source_physical_site_count"],
            "occupied_rotated_cells": len({(row["SourceXWSRotatedCellRow"],
                                              row["SourceXWSRotatedCellColumn"])
                                             for row in kyrill_rows}),
            "output_csv_sha256": kyrill_csv_sha256,
            "annual_EP_authorized": False,
        },
        "ciara_summary": {
            "candidate_weighted_96h_peak_gust_mps": ciara_receipt["candidate_weighted_2020_ciara_96h_peak_wind_mps"],
            "fictional_TIV_weighted_96h_peak_gust_mps": ciara_receipt["fictional_tiv_weighted_2020_ciara_96h_peak_wind_mps"],
            "occupied_cells": ciara_receipt["source_occupied_original_2022_building_grid_cells"],
            "source_join_receipt_sha256": ciara.SOURCE_CELL_CSV_SHA256,
        },
        "receipt_source_manifest_status": source_manifest["status"],
        "receipt_frozen_roster_count_signature": plan["occupied_nodes_count_sha256"],
    }
    return payload, manifest


def write_new_file(path: Path, payload: bytes) -> None:
    if path.is_symlink() or path.exists() or not path.parent.is_dir():
        raise HazardCandidateBlocked("new output paths in existing directories required")
    with path.open("xb") as stream:
        stream.write(payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_oed_zip", type=Path)
    parser.add_argument("hazard_csv", type=Path)
    parser.add_argument("manifest_json", type=Path)
    args = parser.parse_args(argv)
    try:
        payload, manifest = run(args.source_oed_zip)
        receipt = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode("utf-8")
        write_new_file(args.hazard_csv, payload)
        try:
            write_new_file(args.manifest_json, receipt)
        except Exception:
            # Never remove a pre-existing path if a concurrent writer won the race.
            if args.hazard_csv.is_file() and not args.hazard_csv.is_symlink():
                try:
                    if hashlib.sha256(args.hazard_csv.read_bytes()).hexdigest() == manifest["hazard_csv_sha256"]:
                        args.hazard_csv.unlink()
                except OSError:
                    pass
            raise
        print(json.dumps({
            "schema_version": manifest["schema_version"],
            "status": manifest["status"],
            "hazard_rows": manifest["hazard_rows"],
            "unique_site_count": manifest["unique_site_count"],
            "event_context_count": manifest["event_context_count"],
            "hazard_csv_sha256": manifest["hazard_csv_sha256"],
            "vulnerability_model_admitted": False,
            "losses_computed": False,
            "annual_frequency_or_EP_metrics_authorized": False,
        }, sort_keys=True))
        return 0
    except (HazardCandidateBlocked, area.CiaraAreaBlocked,
            ciara.CiaraCounterfactualBlocked, ciara.area.CiaraAreaBlocked,
            ciara.wind.RealGridBlocked, xws_source.SourceBlocked,
            OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, "NRW_TWO_STORM_HAZARD_CANDIDATES_NO_GO: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
