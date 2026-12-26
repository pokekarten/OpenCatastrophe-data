# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Export reviewed building-source metadata as explicitly incomplete RDLS 1.0 drafts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

if __package__:
    from . import validate_manifest as vm
    from .manifest_identity import manifest_sha256
else:
    import validate_manifest as vm
    from manifest_identity import manifest_sha256

RDLS_URL = "https://docs.riskdatalibrary.org/en/1__0__0/rdls_schema.json"
RDLS_UPSTREAM_COMMIT = "a19e8f8e459440155ee6bf59af9073ad89f03834"
RDLS_UPSTREAM_BLOB = "3bc34c8a044db79aa4bcba50ec225a4aa3f8d7f1"
RDLS_UPSTREAM_SHA256 = "85584d8d39c9c4525f3d64c2a8734df7ddc8d40d9d7c3fb1842f55fbb759302d"
RDLS_REQUIRED = ("id", "title", "description", "risk_data_type", "publisher",
                 "contact_point", "creator", "spatial", "license", "resources")
# The two reviewed provider/source roles, not a generic provider=creator assumption.
SOURCE_ROLES = {
    "google.open-buildings.v3": (
        "Google Research", "https://sites.research.google/gr/open-buildings/",
    ),
    "microsoft.globalml-building-footprints": (
        "Microsoft", "https://github.com/microsoft/GlobalMLBuildingFootprints",
    ),
}


def project_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    vm.assert_public_asset_allowed(manifest, "metadata")
    source_id = manifest["dataset_id"]
    if (
        SOURCE_ROLES.get(source_id) != (manifest["provider"], manifest["canonical_source"])
        or manifest["modelling_layer"] != "exposure"
        or manifest["review"]["status"] != "approved_metadata_only"
        or manifest.get("raw_artifact") is not None
        or manifest.get("derived_artifact") is not None
    ):
        raise vm.ManifestError("source outside reviewed building metadata crosswalk scope")
    licensing = manifest["licensing"]
    licence = licensing.get("spdx_expression") or licensing.get("licence_name")
    if not licence:
        raise vm.ManifestError("source license identity missing")
    draft = {
        "id": source_id,  # existing local registry ID, not a provider-assigned ID
        "title": manifest["product_name"],
        "description": manifest["intended_use"],
        "risk_data_type": ["exposure"],
        "publisher": {"name": manifest["provider"], "url": manifest["canonical_source"]},
        "license": licence,
        "rights": manifest["redistribution"].get("conditions") or
                  f"Source redistribution scope: {manifest['redistribution']['scope']}.",
        "links": [{"href": RDLS_URL, "rel": "describedby"},
                  {"href": manifest["canonical_source"], "rel": "alternate"}],
    }
    if manifest.get("version_or_release") is not None:
        draft["version"] = manifest["version_or_release"]
    return {
        "schema": "OCRD_RDLS_1_0_PARTIAL_METADATA_V0",
        "rdls_schema": {"url": RDLS_URL, "upstream_commit": RDLS_UPSTREAM_COMMIT,
                        "upstream_blob": RDLS_UPSTREAM_BLOB, "sha256": RDLS_UPSTREAM_SHA256},
        "source_manifest_sha256": manifest_sha256(manifest),
        "rdls_partial": draft,
        "missing_required": [key for key in RDLS_REQUIRED if key not in draft],
        "unmapped_source_metadata": {
            "retrieved_at": manifest["retrieved_at"],
            "spatial": manifest.get("spatial"),
            "temporal": manifest.get("temporal"),
            "variables_and_units": manifest.get("variables_and_units"),
            "licensing": licensing,
            "redistribution": manifest["redistribution"],
            "review_status": manifest["review"]["status"],
            "version_or_release": manifest.get("version_or_release"),
        },
        "rdls_schema_validation": "not_run",
        "rdls_conformant": False,
        "raw_or_derived_admission": False,
        "model_input_admitted": False,
    }


def check_against_pinned_schema(result: dict[str, Any], schema_bytes: bytes) -> None:
    """Optional offline independent schema check; expected errors are missing required fields."""
    if hashlib.sha256(schema_bytes).hexdigest() != RDLS_UPSTREAM_SHA256:
        raise ValueError("RDLS upstream schema digest mismatch")
    schema = json.loads(schema_bytes)
    if schema.get("$id") != RDLS_URL or tuple(schema.get("required", ())) != RDLS_REQUIRED:
        raise ValueError("RDLS schema identity or required fields mismatch")
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise ValueError("optional schema validation requires installed jsonschema") from exc
    Draft202012Validator.check_schema(schema)
    draft = result["rdls_partial"]
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(draft))
    expected = [key for key in schema["required"] if key not in draft]
    if expected != result["missing_required"] or len(errors) != len(expected) or any(
        err.validator != "required" or err.absolute_path for err in errors
    ):
        raise ValueError("RDLS partial projection has unexpected schema violations")
    if not expected:
        raise ValueError("partial crosswalk cannot certify a complete RDLS record")
    result["rdls_schema_validation"] = "expected_missing_required_only"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--rdls-schema", type=Path, help="optional exact upstream schema bytes (offline)")
    args = parser.parse_args()
    try:
        result = project_manifest(vm.load_manifest(args.manifest))
        if args.rdls_schema:
            with args.rdls_schema.open("rb") as source:
                check_against_pinned_schema(result, source.read(128 * 1024 + 1))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"BLOCKED: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
