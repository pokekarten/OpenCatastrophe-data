# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Fail closed when canonical JSON escapes a registered projection family."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ProjectionFamily:
    name: str
    checker: tuple[str, ...]

    def matches(self, relative: PurePosixPath) -> bool:
        parts = relative.parts
        if self.name == "access":
            return len(parts) == 2 and parts[0] == "access" and relative.suffix == ".json"
        if self.name == "manifests":
            return len(parts) == 2 and parts[0] == "manifests" and relative.suffix == ".json"
        if self.name == "landscape":
            return (
                len(parts) == 2
                and parts[0] == "landscape"
                and relative.name.startswith("sources")
                and relative.suffix == ".json"
            )
        if self.name == "schemas":
            return (
                len(parts) == 2
                and parts[0] == "schemas"
                and relative.name.endswith(".schema.json")
            )
        if self.name == "research_receipts":
            return (
                len(parts) == 3
                and parts[0] == "docs"
                and parts[1] == "research"
                and relative.name == "insurer-directory-original-page-receipt-20261101.json"
            )
        raise RuntimeError(f"unknown projection-family implementation: {self.name}")


# Explicitly named standalone research JSON artifacts with exact schema IDs.
# Unknown research JSON stays rejected.
RESEARCH_ONLY_STANDALONE_JSON_SCHEMAS = {
    PurePosixPath("research/observations/ciara2020_dwd_10min_peak_crosscheck_v0.json"):
        "CIARA2020_DWD_10MIN_STATION_PEAK_CROSSCHECK_V0",
    PurePosixPath("research/observations/knmi_historical_downloads.json"):
        "KNMI_HISTORICAL_ACQUISITION_V1",
    PurePosixPath("research/observations/knmi_wind_metadata_review.json"):
        "KNMI_WIND_METADATA_REVIEW_V1",
    PurePosixPath("research/source_screening/windstorm_whole_chain.json"):
        "WINDSTORM_WHOLE_CHAIN_SCREEN_V1",
    PurePosixPath("research/observations/climk_gunter_date_resolution_reference.json"):
        "CLIMK_GUNTER_DATE_RESOLUTION_REFERENCE_V1",
    PurePosixPath("research/observations/wind_sources_downloads_20261115.json"):
        "__SOURCE_DOWNLOAD_RECEIPT_ROWS__",
    PurePosixPath("research/observations/xws_downloads_20261115.json"):
        "__SOURCE_DOWNLOAD_RECEIPT_ROWS__",
}


# Exact immutable research-source aggregate, not a canonical generated view.
# The original geometry and shape identifiers are not contained in this receipt.
RESEARCH_ONLY_IMMUTABLE_AGGREGATE_SHA256 = {
    PurePosixPath("research/receipts/cologne_kgg_native_gpkg_receipt.json"):
        "838c05acccc092904b615d6b34d910544e009f99dc2d24a5ced2201c012d055e",
    PurePosixPath("research_runners/cologne_kgg_native_original_pins.json"):
        "8a2e199b2266e6efc395bd7f25c2aad0eed2c191393d81392fa2dd160dea47f9",
    PurePosixPath("research/receipts/dwd_lightning_2025_native_grid_receipt.json"):
        "2af9ca43a6259f2d6e6705a7becb76c49dc4c93ba7753a3b554cc139e8451416",
    PurePosixPath("research_runners/dwd_lightning_2025_original_pins.json"):
        "8badbfac40557fc58500ca66e7447dcf290550a4b616be7ddeffb1506068112c",
    PurePosixPath("docs/research/cwfis-firem3-daily-receipt-20270101.json"):
        "c3436bbe3a1b97fdd24839536005c4eb1b6c6676abe8c57f3cbf8254f4140a1e",
    PurePosixPath("research/receipts/noaa-storm-events-time-audit-2026.json"):
        "c63bca298ec774369fd1ac3f9671be62239380eb5ab7c8e0d8e25a83b1491660",
    PurePosixPath("research/receipts/globus-riskmap-transport-20261215.json"):
        "a7917df5fff9008c9f13ddd9e2fb0532ebb4c8decbfee585b45043f8baa37046",
    PurePosixPath("research/observations/cwon_produced_capital_2020_current_usd_v0.json"):
        "38870d475607f7ecf25173af4816cf607e7d56b069b0aa07081a59bcc7a9b741",
    PurePosixPath("research_runners/undata_brazil_urban_rural_2020_v0.json"):
        "85276e961c16108b5e78681b7cef8c9765b062ac064f5ad05977b26c588e24a0",
    PurePosixPath("research_runners/undata_india_urban_rural_2020_v0.json"):
        "5ff262211bf9d1b0ffe366c54734b14acb1c3155b74661fc976f03e1717872a1",
    PurePosixPath("research_runners/wdi_global_gdp_2020_v0.json"):
        "1aae874f05346d52bd6343d478725fd1f03346825f17357110d4c1816c40a32d",
    PurePosixPath("research_runners/wdi_global_population_2020_v0.json"):
        "8ed419546099279cb8ebdd5dbc8bf48456e1e27d50900c0aaf0694d3f1817973",
    PurePosixPath("research_runners/kenya_wdi_reference_2020.json"):
        "e42e9774e08bdd2b273d6284ef5311829fc8217c7a8b148251e21ef5c5f074d3",
    PurePosixPath("fixtures/geoboundaries_deu_nuts2021_partial_cat3/aggregate-receipt.json"):
        "90da8a755f07552b78c284624898493d9508ccd2318841e007c58057241de66f",
}


FAMILIES = (
    ProjectionFamily("access", ("scripts/render_public_views.py", "--check")),
    ProjectionFamily("manifests", ("scripts/render_public_views.py", "--check")),
    ProjectionFamily("landscape", ("scripts/render_public_views.py", "--check")),
    ProjectionFamily("schemas", ("scripts/schema_reference.py", "--check")),
    ProjectionFamily("research_receipts", ("scripts/insurer_directory_receipt_projection.py", "--check")),
)


def _json_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*.json")
        if ".git" not in path.relative_to(root).parts and path.is_file()
    )


def check_inventory(root: Path = ROOT) -> tuple[list[str], int]:
    errors: list[str] = []
    json_files = _json_files(root)

    for family in FAMILIES:
        checker_path = root / family.checker[0]
        if not checker_path.is_file():
            errors.append(
                f"registered projection family {family.name!r} has no checker: "
                f"{family.checker[0]}"
            )

    for path in json_files:
        relative = PurePosixPath(path.relative_to(root).as_posix())
        aggregate_sha = RESEARCH_ONLY_IMMUTABLE_AGGREGATE_SHA256.get(relative)
        if aggregate_sha is not None:
            try:
                observed_sha = hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError:
                errors.append(f"unreadable standalone research aggregate: {relative}")
                continue
            if observed_sha != aggregate_sha:
                errors.append(f"standalone research aggregate digest mismatch: {relative}")
            continue
        required_research_schema = RESEARCH_ONLY_STANDALONE_JSON_SCHEMAS.get(relative)
        if required_research_schema is not None:
            try:
                research_record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                errors.append(f"invalid standalone research JSON: {relative}")
                continue
            if required_research_schema == "__SOURCE_DOWNLOAD_RECEIPT_ROWS__":
                # These two older receipts are JSON arrays, not canonical JSON/MD
                # projection families. Demand exact nonempty receipt row shape.
                if not (
                    isinstance(research_record, list)
                    and research_record
                    and all(
                        isinstance(row, dict)
                        and isinstance(row.get("file"), str)
                        and bool(row["file"])
                        and isinstance(row.get("url"), str)
                        and row["url"].startswith("https://")
                        and isinstance(row.get("sha256"), str)
                        and len(row["sha256"]) == 64
                        and all(c in "0123456789abcdef" for c in row["sha256"])
                        and type(row.get("bytes")) is int
                        and row["bytes"] > 0
                        and row.get("status") == "downloaded"
                        for row in research_record
                    )
                ):
                    errors.append(f"standalone research download receipt mismatch: {relative}")
                continue
            if (
                not isinstance(research_record, dict)
                or research_record.get("schema") != required_research_schema
            ):
                errors.append(f"standalone research JSON schema mismatch: {relative}")
            continue
        matches = [family for family in FAMILIES if family.matches(relative)]
        if len(matches) != 1:
            if not matches:
                errors.append(f"unregistered JSON projection family: {relative}")
            else:
                names = ", ".join(family.name for family in matches)
                errors.append(f"JSON belongs to multiple projection families ({names}): {relative}")
            continue

        markdown = path.with_suffix(".md")
        if not markdown.is_file():
            errors.append(
                f"registered canonical JSON lacks same-basename Markdown projection: {relative}"
            )

    return errors, len(json_files)


def checker_commands() -> tuple[tuple[str, ...], ...]:
    """Return each registered checker command once, preserving registry order."""
    commands: list[tuple[str, ...]] = []
    for family in FAMILIES:
        if family.checker not in commands:
            commands.append(family.checker)
    return tuple(commands)


def run_registered_checkers(root: Path = ROOT) -> bool:
    for command in checker_commands():
        full = [sys.executable, *command]
        print(f"==> {' '.join(full)}", flush=True)
        result = subprocess.run(full, cwd=root, check=False)
        if result.returncode:
            print(f"FAILED ({result.returncode}): {' '.join(full)}")
            return False
    return True


def main() -> int:
    errors, count = check_inventory(ROOT)
    if errors:
        print("BLOCKED: JSON projection registry check failed")
        for error in errors:
            print(f"- {error}")
        return 1

    if not run_registered_checkers(ROOT):
        return 1

    print(f"PASS: {count} canonical JSON files belong to registered projection families")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
