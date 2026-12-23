# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path
from typing import Any

import yaml
from yaml.nodes import MappingNode

ROOT = Path(__file__).resolve().parents[1]


class StrictWorkflowLoader(yaml.SafeLoader):
    """Safe workflow loader with fail-closed mapping semantics."""


# PyYAML's SafeLoader follows YAML 1.1 boolean resolution, where keys such as
# `on` can become booleans. GitHub workflow syntax treats those keys as strings.
# We only need structural/string semantics for action-pin validation, so disable
# implicit boolean coercion rather than silently changing workflow keys.
StrictWorkflowLoader.yaml_implicit_resolvers = {
    key: list(resolvers) for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
for resolver_key, resolvers in list(StrictWorkflowLoader.yaml_implicit_resolvers.items()):
    StrictWorkflowLoader.yaml_implicit_resolvers[resolver_key] = [
        (tag, regexp) for tag, regexp in resolvers if tag != "tag:yaml.org,2002:bool"
    ]


def _construct_strict_mapping(
    loader: StrictWorkflowLoader,
    node: MappingNode,
    deep: bool = False,
) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise ValueError("workflow mapping keys must be strings")
        if key in mapping:
            raise ValueError(f"workflow contains duplicate mapping key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


StrictWorkflowLoader.construct_mapping = _construct_strict_mapping  # type: ignore[method-assign]


def _workflow_uses(workflow: str) -> list[str]:
    try:
        document = yaml.load(workflow, Loader=StrictWorkflowLoader)
    except (yaml.YAMLError, ValueError) as exc:
        raise ValueError(f"workflow YAML is not safely parseable: {exc}") from exc

    uses: list[str] = []
    visited: set[int] = set()
    active: set[int] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            identity = id(node)
            if identity in active:
                raise ValueError("workflow YAML contains a recursive mapping alias")
            if identity in visited:
                return
            active.add(identity)
            for key, value in node.items():
                if not isinstance(key, str):
                    raise ValueError("workflow mapping keys must be strings")
                if key == "uses":
                    if not isinstance(value, str):
                        raise ValueError("workflow uses value must be a string")
                    uses.append(value)
                walk(value)
            active.remove(identity)
            visited.add(identity)
            return

        if isinstance(node, list):
            identity = id(node)
            if identity in active:
                raise ValueError("workflow YAML contains a recursive sequence alias")
            if identity in visited:
                return
            active.add(identity)
            for item in node:
                walk(item)
            active.remove(identity)
            visited.add(identity)
            return

        if node is None or isinstance(node, (str, int, float, bool)):
            return
        raise ValueError(f"unsupported workflow YAML node type: {type(node).__name__}")

    walk(document)
    return uses


class PublicSurfaceTests(unittest.TestCase):
    def test_no_private_or_retired_project_references_in_tracked_text(self) -> None:
        forbidden = ("private-archive", "FFBK", "Rim-", "OpenCAT-data")
        for path in self._text_files():
            if path == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8")
            for token in forbidden:
                with self.subTest(path=path, token=token):
                    self.assertNotIn(token, text)

    def test_workflow_actions_are_exactly_pinned(self) -> None:
        workflow_files = self._workflow_files()
        self.assertTrue(workflow_files, "at least one tracked GitHub Actions workflow is expected")
        uses = []
        for path in workflow_files:
            workflow = path.read_text(encoding="utf-8")
            for item in _workflow_uses(workflow):
                uses.append((path.relative_to(ROOT).as_posix(), item))

        checkout = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
        # Both entries are exact immutable SHAs, never mutable tags. Keep
        # the previous pin admitted while every workflow migrates to v7.1.0.
        setup_python_v7_0 = "actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97"
        setup_python_v7_1 = "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"
        dependency_review = "actions/dependency-review-action@bbc44d14a204704ccc493733616cd1e93a0321ec"
        allowed = {checkout, setup_python_v7_0, setup_python_v7_1, dependency_review}

        # Narrow, immutable same-repository replay approval for this gateway
        # only; third-party Actions and arbitrary reusable SHAs remain blocked.
        gateway = ".github/workflows/nrw-hu22-2022-manual-replay-gateway.yml"
        gateway_call = (
            "pokekarten/OpenCatastrophe-data/.github/workflows/"
            "rva-nrw-hu22-daria-fresh-independent-replay.yml"
            "@75dba089478927003d201032cb41303ebf587952"
        )
        # Narrow immutable upload-artifact v7.0.2 exceptions for TWO
        # explicitly identified manual source workflows only. NRW publishes
        # fictional OED, CDS publishes only the SHA/format metadata receipt.
        # Neither exception allows arbitrary upload Actions or raw CDS bytes.
        one_shot = ".github/workflows/rva-nrw-hu22-full-one-shot.yml"
        manual_cds = ".github/workflows/ciara2020-cds-original-source-manual.yml"
        upload_artifact = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
        self.assertNotIn(gateway_call, allowed)
        self.assertNotIn(upload_artifact, allowed)
        # A narrowly reviewed, path-specific exception for source-gated R+V
        # research artifacts. Never add upload-artifact to the global action
        # allowlist: each authorized workflow and output must stay immutable.
        research_upload_paths = {
            ".github/workflows/eiopa-2023-exposure-zip-index-one-shot.yml": (
                "${{ runner.temp }}/eiopa-2023-exposure-original-OOXML-members-NOT-CLAIMS.json",
            ),
            ".github/workflows/eiopa-2023-original-xlsx-provenance-one-shot.yml": (
                "${{ runner.temp }}/eiopa-official-two-original-workbooks-metadata-NOT-CLAIMS.json",
            ),
            ".github/workflows/rva-2025-oed-staging.yml": (
                "${{ runner.temp }}/rva-oed-research-matrix/",
                "${{ runner.temp }}/rva-nrw-53-oed-conditional-pilot/",
            ),
            ".github/workflows/rva-nrw-hu-2022-source-index.yml": (
                "${{ runner.temp }}/rva-nrw-hu2022-3-geocoded-test/",
            ),
            ".github/workflows/rva-nrw-hu22-daria-fresh-independent-replay.yml": (
                "${{ runner.temp }}/fresh-independent-replay-method-parity-NOT-RV-LOSS.json",
                "${{ runner.temp }}/fresh-daria-original-csv-rights-sha.json",
            ),
            ".github/workflows/rva-nrw-xws-daria-source.yml": (
                "${{ runner.temp }}/xws-daria-source-only-NOT-10k-NOT-CAT.json",
                "${{ runner.temp }}/xws-daria-1990-original-metadata-receipt.json",
            ),
        }
        # CLIMK-WINDS-v2: exact v7.0.2 pin and a single bounded, derived
        # six-cell research receipt; the original NetCDF must not be uploaded.
        climk_workflow = ".github/workflows/climk-original-oasis-footprint-v0.yml"
        climk_upload = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
        climk_paths = (
            "${{ runner.temp }}/climk-original-hazard-tile/research_receipt.json",
            "${{ runner.temp }}/climk-original-hazard-tile/footprint.csv",
            "${{ runner.temp }}/climk-original-hazard-tile/footprint.bin",
            "${{ runner.temp }}/climk-original-hazard-tile/footprint.idx",
            "${{ runner.temp }}/climk-original-hazard-tile/events.csv",
            "${{ runner.temp }}/climk-original-hazard-tile/areaperil_dict.csv",
            "${{ runner.temp }}/climk-original-hazard-tile/intensity_bin_dict.csv",
        )
        self.assertNotIn(climk_upload, allowed)
        allowed_uploads = []
        for workflow_path, item in uses:
            with self.subTest(workflow=workflow_path, uses=item):
                self.assertRegex(item, r"^[^@\s]+@[0-9a-f]{40}$")
                if workflow_path == gateway:
                    self.assertEqual(item, gateway_call)
                elif workflow_path == climk_workflow and item == climk_upload:
                    allowed_uploads.append((workflow_path, item))
                elif (workflow_path in (one_shot, manual_cds, *research_upload_paths)
                      and item == upload_artifact):
                    allowed_uploads.append((workflow_path, item))
                else:
                    self.assertIn(item, allowed)
        expected_uploads = [(climk_workflow, climk_upload),
                            (one_shot, upload_artifact),
                            (manual_cds, upload_artifact)]
        expected_uploads += [
            (workflow_path, upload_artifact)
            for workflow_path in research_upload_paths
            for _ in range(2 if workflow_path.endswith("/rva-2025-oed-staging.yml") else 1)
        ]
        self.assertCountEqual(allowed_uploads, expected_uploads)

        # Pin the exact payload path(s), read-only token, no silent
        # missing files, and a bounded lifetime for every exception.
        for workflow_path, expected_paths in research_upload_paths.items():
            with self.subTest(research_upload_scope=workflow_path):
                wf = yaml.load((ROOT / workflow_path).read_text(encoding="utf-8"),
                               Loader=StrictWorkflowLoader)
                self.assertEqual(wf["permissions"], {"contents": "read"})
                self.assertFalse(set(wf["on"]) & {"push", "schedule", "pull_request_target"})
                if workflow_path.startswith(".github/workflows/eiopa-2023-"):
                    self.assertEqual(set(wf["on"]), {"workflow_dispatch"})
                if "fresh-independent-replay" in workflow_path:
                    self.assertEqual(set(wf["on"]), {"workflow_dispatch", "workflow_call"})
                uploads = [
                    step for job in wf["jobs"].values()
                    for step in job.get("steps", [])
                    if step.get("uses") == upload_artifact
                ]
                self.assertEqual(
                    sorted(p.strip() for step in uploads
                           for p in step["with"]["path"].splitlines() if p.strip()),
                    sorted(expected_paths),
                )
                for step in uploads:
                    self.assertEqual(step["with"]["if-no-files-found"], "error")
                    self.assertEqual(step["with"]["retention-days"], 14)
                    self.assertIn("name", step["with"])

        # Do not silently broaden this source-specific artifact admission.
        climk = yaml.load((ROOT / climk_workflow).read_text(encoding="utf-8"),
                          Loader=StrictWorkflowLoader)
        self.assertEqual(climk["permissions"], {"contents": "read"})
        self.assertEqual(set(climk["on"]), {"workflow_dispatch", "pull_request"})
        self.assertEqual(set(climk["on"]["pull_request"]), {"paths"})
        climk_steps = [step for job in climk["jobs"].values()
                       for step in job.get("steps", [])
                       if step.get("uses") == climk_upload]
        self.assertEqual(len(climk_steps), 1)
        step = climk_steps[0]
        self.assertEqual(sorted(p.strip() for p in step["with"]["path"].splitlines()
                                if p.strip()), sorted(climk_paths))
        self.assertEqual(step["with"]["if-no-files-found"], "error")
        self.assertEqual(step["with"]["retention-days"], 7)
        self.assertEqual(step["with"]["name"], "climk-original-oasis-tile-proof")
        self.assertEqual(step["with"].get("archive", "true"), "true")

    def test_manual_cds_source_workflow_is_opt_in_metadata_only(self) -> None:
        manual = ROOT / ".github/workflows/ciara2020-cds-original-source-manual.yml"
        contents = manual.read_text(encoding="utf-8")
        wf = yaml.load(contents, Loader=StrictWorkflowLoader)
        self.assertEqual(set(wf["on"]), {"workflow_dispatch"})
        self.assertEqual(wf["permissions"], {"contents": "read"})
        self.assertEqual(wf["on"]["workflow_dispatch"]["inputs"]["terms_confirmed"]["default"],
                         "NOT_ACCEPTED")
        self.assertEqual(wf["on"]["workflow_dispatch"]["inputs"]["api_form_confirmed"]["default"],
                         "NOT_VERIFIED")
        job = wf["jobs"]["opt-in-original-CDS-source"]
        self.assertIn("inputs.terms_confirmed == 'I_ACCEPTED_DATASET_TERMS_ON_CDS_WEBSITE'",
                      job["if"])
        self.assertIn("inputs.api_form_confirmed == 'I_VERIFIED_THIS_DATASET_API_FORM'",
                      job["if"])
        steps = job["steps"]
        uploader = [x for x in steps if x.get("uses", "").startswith("actions/upload-artifact@")]
        self.assertEqual(len(uploader), 1)
        self.assertEqual(uploader[0]["with"]["path"],
                         "${{ runner.temp }}/ciara2020-original-CDS-SHA-and-format-ONLY.json")
        self.assertEqual(uploader[0]["if"], "success()")
        self.assertTrue(any("rm -f --" in x.get("run", "") and x.get("if") == "always()"
                            for x in steps))
        self.assertIn("persist-credentials: false", contents)
        self.assertNotIn("persist-credentials: true", contents)

    def test_workflow_action_scanner_covers_semantic_yaml_forms(self) -> None:
        untrusted = "example/action@main"
        cases = (
            f"      - uses: {untrusted}\n",
            f"      - uses : {untrusted}\n",
            f"      - 'uses': {untrusted}\n",
            f"      - {{name: example, uses: {untrusted}}}\n",
            f"      - &step uses: {untrusted}\n",
            f"      - {{&step uses: {untrusted}}}\n",
            f'      - {{"u\\u0073es": {untrusted}}}\n',
            f"      - {{ ? uses : {untrusted} }}\n",
        )
        for workflow in cases:
            with self.subTest(workflow=workflow):
                self.assertEqual(_workflow_uses(workflow), [untrusted])

    def test_workflow_action_scanner_handles_non_recursive_aliases(self) -> None:
        untrusted = "example/action@main"
        workflow = f"first: &step {{uses: {untrusted}}}\nsecond: *step\n"
        self.assertEqual(_workflow_uses(workflow), [untrusted])

    def test_workflow_action_scanner_rejects_unsafe_or_ambiguous_yaml(self) -> None:
        cases = (
            "uses: example/action@main\nuses: example/action@other\n",
            '"u\\u0073es": example/action@main\nuses: example/action@other\n',
            "1: value\n",
            "uses: !custom example/action@main\n",
            "defaults: &step {uses: example/action@main}\njob:\n  <<: *step\n",
            "recursive: &loop [*loop]\n",
            "uses:\n  nested: example/action@main\n",
        )
        for workflow in cases:
            with self.subTest(workflow=workflow):
                with self.assertRaises(ValueError):
                    _workflow_uses(workflow)

    def test_workflow_is_read_only_and_has_stable_required_job(self) -> None:
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("name: Required", workflow)
        parsed = yaml.load(workflow, Loader=StrictWorkflowLoader)
        jobs = parsed["jobs"]
        expected = {
            "check", "eu-flood-spatial", "glofas-acquisition", "luxembourg-lidar-inset-spatial",
            "cems-geotiff-profile", "reuse", "dependency-review",
        }
        self.assertEqual(set(jobs["required"]["needs"]), expected)
        self.assertTrue(expected.issubset(jobs))
        self.assertEqual(jobs["required"]["if"], "always()")
        required_step = jobs["required"]["steps"][0]
        self.assertEqual(
            required_step["env"]["LUX_LIDAR_INSET_RESULT"],
            "${{ needs.luxembourg-lidar-inset-spatial.result }}",
        )
        self.assertEqual(
            required_step["env"]["EU_FLOOD_SPATIAL_RESULT"],
            "${{ needs.eu-flood-spatial.result }}",
        )
        self.assertIn('test "$EU_FLOOD_SPATIAL_RESULT" = "success"', required_step["run"])
        self.assertNotIn("eu-flood-spatial", jobs["check"].get("needs", []))
        self.assertIn('test "$LUX_LIDAR_INSET_RESULT" = "success"', required_step["run"])
        self.assertIn("GLOFAS_ACQUISITION_RESULT", workflow)
        self.assertIn("CEMS_GEOTIFF_PROFILE_RESULT", workflow)
        self.assertNotIn("PR_FILE_COLLISIONS_RESULT", workflow)
        self.assertNotIn("pull_request_target", workflow)
        self.assertNotIn("GITHUB_TOKEN", workflow)
        self.assertNotIn("check_pr_file_collisions.py", workflow)
        self.assertNotRegex(workflow, r"(?m)^\s*(?:contents|pull-requests|issues|actions):\s*write\s*$")

    def test_pr_collision_workflow_is_metadata_only_base_trusted_and_least_privilege(self) -> None:
        workflow = (ROOT / ".github/workflows/pr-file-collision.yml").read_text(encoding="utf-8")
        self.assertIn("pull_request_target:", workflow)
        self.assertIn("permissions:\n  contents: read\n  pull-requests: read", workflow)
        self.assertIn("name: PR file collision check", workflow)
        trusted_checkout = """      - name: Checkout trusted default branch
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          ref: ${{ github.event.repository.default_branch }}
          fetch-depth: 1
          persist-credentials: false
"""
        self.assertIn(trusted_checkout, workflow)
        self.assertIn("GITHUB_TOKEN: ${{ github.token }}", workflow)
        self.assertEqual(
            re.findall(r"^\s*run:\s*(.+)$", workflow, flags=re.MULTILINE),
            ["python scripts/check_pr_file_collisions.py"],
        )
        for forbidden in (
            "github.event.pull_request.head",
            "github.head_ref",
            "refs/pull/",
            "allow-unsafe-pr-checkout",
            "github.workflow_sha",
            "secrets.",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, workflow)
        self.assertNotRegex(workflow, r"(?m)^\s*(?:contents|pull-requests|issues|actions):\s*write\s*$")

    def _workflow_files(self) -> list[Path]:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--", ".github/workflows"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            check=True,
        )
        paths = []
        for raw in result.stdout.split(b"\0"):
            if not raw:
                continue
            relative = Path(raw.decode("utf-8"))
            if relative.suffix.lower() in {".yml", ".yaml"}:
                paths.append(ROOT / relative)
        return sorted(paths)

    def _text_files(self) -> list[Path]:
        result = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, stdout=subprocess.PIPE, check=True)
        paths = []
        for raw in result.stdout.split(b"\0"):
            if not raw:
                continue
            path = ROOT / raw.decode("utf-8")
            if path.suffix.lower() not in {".txt"} and path.name in {"LICENSE"}:
                continue
            try:
                path.read_text(encoding="utf-8")
            except UnicodeError:
                continue
            paths.append(path)
        return paths


if __name__ == "__main__":
    unittest.main()
