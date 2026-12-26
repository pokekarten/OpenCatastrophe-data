# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded, offline geographic-region × peril evidence matrix (research only).

An explicitly declared target grid is authoritative for the *questions*, NOT
for the real geography, scientific source quality, licence, or exposure. Empty
targets remain visible. Never infer worldwide coverage from a selected grid.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from scripts.region_peril_readiness_v0 import (ROLES, RegionPerilError, assess, region_key,
                                               DEU_NUTS2021_SYSTEM, DEU_NUTS2021_CODES)

VERSION = "OC_REGION_PERIL_MATRIX_V0"
MAX_REGIONS = 200
MAX_PERILS = 24
MAX_CELLS = 512
MAX_EVIDENCE = 512
REGION_FIELDS = {"country_iso3", "admin_system", "admin_level",
                 "admin_id", "boundary_year"}


def _load_json(original: bytes):
    if type(original) is not bytes or not 0 < len(original) <= 1_000_000:
        raise RegionPerilError("matrix JSON byte budget exceeded")

    def no_duplicate_properties(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RegionPerilError("duplicate matrix JSON property")
            result[key] = value
        return result

    def no_nonfinite(value):
        raise RegionPerilError("non-finite matrix JSON number")

    try:
        return json.loads(original.decode("utf-8"),
                          object_pairs_hook=no_duplicate_properties,
                          parse_constant=no_nonfinite)
    except (UnicodeError, ValueError) as exc:
        if isinstance(exc, RegionPerilError):
            raise
        raise RegionPerilError("invalid UTF-8 / matrix JSON") from exc


def build_matrix(payload):
    if type(payload) is not dict or set(payload) != {
            "schema_version", "regions", "perils", "evidence"}:
        raise RegionPerilError("matrix root must declare exact fields")
    if payload["schema_version"] != VERSION:
        raise RegionPerilError("unsupported region-peril matrix version")
    regions, perils, evidence = (payload["regions"], payload["perils"],
                                 payload["evidence"])
    if (type(regions) is not list or not 1 <= len(regions) <= MAX_REGIONS
            or type(perils) is not list or not 1 <= len(perils) <= MAX_PERILS
            or type(evidence) is not list or len(evidence) > MAX_EVIDENCE
            or len(regions) * len(perils) > MAX_CELLS):
        raise RegionPerilError("matrix dimensions exceed explicit bounded scope")

    validated_perils = []
    for peril in perils:
        if type(peril) is not str or peril == "all":
            raise RegionPerilError("matrix requires individually named perils")
        # The v0 single-region validator is the shared identity authority.
        if peril in validated_perils:
            raise RegionPerilError("duplicate peril in target grid")
        validated_perils.append(peril)

    region_keys = {}
    for region in regions:
        if type(region) is not dict or set(region) != REGION_FIELDS:
            raise RegionPerilError("matrix regions must have exact geographic fields")
        key = region_key({**region, "peril": perils[0]})
        if key in region_keys:
            raise RegionPerilError("duplicate geographic target identity")
        region_keys[key] = region

    reports = {}
    for doc in evidence:
        report = assess(doc)
        target = (report["region_key"], report["peril"])
        if target[0] not in region_keys or target[1] not in validated_perils:
            raise RegionPerilError("evidence outside explicit region/peril target grid")
        if target in reports:
            raise RegionPerilError("duplicate evidence document for one target cell")
        reports[target] = report

    cells = []
    for key in sorted(region_keys):
        for peril in sorted(validated_perils):
            target = (key, peril)
            report = reports.get(target)
            if report is None:
                report = assess({
                    "schema_version": "OC_REGION_PERIL_EVIDENCE_V0",
                    "scope": {**region_keys[key], "peril": peril},
                    "evidence": [],
                })
            cells.append({
                "region_key": key,
                "peril": peril,
                "evidence_document_supplied": target in reports,
                "source_receipt_count": report["source_receipt_count"],
                "catalogued_roles": report["catalogued_roles"],
                "claimed_original_qc_roles": report["claimed_original_qc_roles"],
                "missing_catalogued_roles": report["missing_catalogued_roles"],
                "missing_original_qc_roles": report["missing_original_qc_roles"],
                "automatic_model_admission_allowed": False,
            })
    return {
        "schema_version": VERSION,
        "status": "RESEARCH_DECLARED_TARGET_GRID_ONLY_NOT_WORLDWIDE_COMPLETENESS",
        "target_region_count": len(region_keys),
        "target_peril_count": len(validated_perils),
        "target_cell_count": len(cells),
        "evidence_supplied_cell_count": len(reports),
        "no_evidence_cell_count": len(cells) - len(reports),
        "all_eight_roles_catalogued_cell_count": sum(
            not c["missing_catalogued_roles"] for c in cells),
        "all_eight_roles_claimed_original_qc_cell_count": sum(
            not c["missing_original_qc_roles"] for c in cells),
        "cells": cells,
        "independent_provider_bytes_or_licences_verified": False,
        "true_global_geography_or_peril_coverage_proven": False,
        "automatic_model_admission_allowed": False,
    }


# Historical original-source job aggregate, not original provider geometry.
DEU_CROSSWALK_RECEIPT = (Path(__file__).resolve().parents[1] /
    "fixtures/geoboundaries_deu_nuts2021_partial_cat3/aggregate-receipt.json")
DEU_CROSSWALK_RECEIPT_SHA256 = "90da8a755f07552b78c284624898493d9508ccd2318841e007c58057241de66f"
DEU_CROSSWALK_RUN_URL = "https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/41317970802/job/124881953045"
DEU_CROSSWALK_GEO_SHA256 = "56e069593595c5006e7044d46b023c2afc6b4a109a669b570ee229e758c00682"
DEU_CROSSWALK_NUTS_SHA256 = "1cacacf29694f518f6446ec286b5f251f3fea109d84874eb317c50b7300419b1"


def build_deu_nuts2021_questions(original: bytes):
    """Consume only the frozen public aggregate; no source row or coverage reuse."""
    if (type(original) is not bytes or not 0 < len(original) <= 8192 or
            hashlib.sha256(original).hexdigest() != DEU_CROSSWALK_RECEIPT_SHA256):
        raise RegionPerilError("independent retained CAT3 aggregate receipt pin required")
    r = _load_json(original)
    if (r.get("schema_version"),r.get("nuts_vintage"),r.get("eurostat_cartographic_scale"),
        r.get("area_crs"),r.get("original_geoboundaries_sha256"),
        r.get("original_eurostat_nuts2021_sha256")) != (
        "deu-adm1-nuts2021-provisional-14-state-withhold-2-v0","2021","20M_simplified",
        "EPSG3035",DEU_CROSSWALK_GEO_SHA256,DEU_CROSSWALK_NUTS_SHA256):
        raise RegionPerilError("CAT3 source identity or statistical vintage changed")
    provisional = r.get("polygon_supported_provisional_nuts_codes")
    blocked = r.get("withheld_diagnostic")
    if (r.get("original_de_admin1_states")!=16 or r.get("polygon_supported_provisional_count")!=14
            or r.get("withheld_count")!=2 or type(provisional) is not list or len(provisional)!=14
            or type(blocked) is not list or len(blocked)!=2
            or set(provisional)!=DEU_NUTS2021_CODES-{"DE3","DE5"}
            or {x.get("nuts1_code") for x in blocked}!={"DE3","DE5"}
            or any(x.get("reason")!="ambiguous_runner_up_ge_10pct" or
                   x.get("runner_up_share_rounded",0)<.10 for x in blocked)):
        raise RegionPerilError("CAT3 exact provisional/withheld roster mismatch")
    if any(r.get(k) is not False for k in (
        "all_16_crosswalk_admitted","insurance_model_input_admitted",
        "building_or_insurer_records_joined","source_geometry_or_provider_shape_ids_emitted",
        "source_bytes_or_original_shape_ids_exported","withheld_berlin_and_bremen_automatically_joinable",
        "source_family_independence_implies_legal_boundary_equivalence")):
        raise RegionPerilError("CAT3 source-only research boundaries changed")
    # The target code is an actual NUTS statistical question, not an ADM1 identity.
    regions=[dict(country_iso3="DEU",admin_system=DEU_NUTS2021_SYSTEM,admin_level="NUTS1",
                  admin_id=code,boundary_year=2021) for code in sorted(DEU_NUTS2021_CODES)]
    matrix=build_matrix(dict(schema_version=VERSION,regions=regions,
                             perils=["windstorm","flood_river"],evidence=[]))
    lookup={region_key({**region,"peril":"windstorm"}):region["admin_id"] for region in regions}
    held={x["nuts1_code"]:x for x in blocked}
    for cell in matrix["cells"]:
        code=lookup[cell["region_key"]]
        is_candidate=code in provisional
        cell.update(target_statistical_region_code=code,
                    geographic_scope_kind="statistical_NUTS1_2021_not_administrative_ADM1",
                    crosswalk_status=("provisional_polygon_supported_candidate_only" if is_candidate
                                      else "unresolved_withheld_competing_overlap"),
                    candidate_nuts1_code=code if is_candidate else None,
                    withheld_best_nuts1_code=code if not is_candidate else None,
                    withheld_diagnostic=held.get(code),
                    geoboundaries_source_shape_id=None,
                    legal_admin_equivalence_verified=False,
                    risk_estimate=None,peril_coverage=None,insured_exposure=None)
    matrix.update(source_crosswalk_schema=r["schema_version"],
                  original_crosswalk_run=DEU_CROSSWALK_RUN_URL,
                  aggregate_receipt_sha256=DEU_CROSSWALK_RECEIPT_SHA256,
                  source_original_geo_sha256=DEU_CROSSWALK_GEO_SHA256,
                  source_original_nuts_sha256=DEU_CROSSWALK_NUTS_SHA256,
                  source_crosswalk_direction="geoBoundaries DEU ADM1 (2021) → Eurostat NUTS1 (2021,20M simplified)",
                  historical_provisional_region_count=14,historical_withheld_region_count=2,
                  candidate_question_count=28,unresolved_question_count=4,
                  original_geometry_revalidated_this_run=False,
                  source_rights_for_economic_or_model_use_verified=False,
                  geographic_equivalence_verified=False,
                  coverage_or_risk_measured=False)
    return matrix


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix_json", type=Path, nargs="?")
    parser.add_argument("--deu-nuts2021-questions", action="store_true", help="Replay exact historical aggregate only")
    args = parser.parse_args(argv)
    if bool(args.matrix_json) == args.deu_nuts2021_questions:
        parser.error("choose a matrix JSON input or --deu-nuts2021-questions")
    if args.deu_nuts2021_questions:
        with DEU_CROSSWALK_RECEIPT.open("rb") as source:
            result=build_deu_nuts2021_questions(source.read(8193))
    else:
        result = build_matrix(_load_json(args.matrix_json.read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
