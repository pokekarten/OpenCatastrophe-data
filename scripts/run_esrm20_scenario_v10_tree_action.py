# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Trusted-main wrapper for the fixed ESRM20 scenario-test v1.0 tree profile."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):  # pragma: no cover
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import profile_esrm20_scenario_v10_tree as profile
from scripts.prepare_agent_action_result import LedgerError, fetch_repository_comments

REQUEST_MARKER = "<!-- oc-eq1-esrm20-scenario-v10-tree-request-v1 -->"
RESULT_MARKER = "<!-- oc-eq1-esrm20-scenario-v10-tree-result-v1 -->"
REQUEST_SCHEMA_VERSION = "oc-esrm20-scenario-v10-tree-request-v1"
RESULT_SCHEMA_VERSION = "oc-esrm20-scenario-v10-tree-result-v1"
SOURCE_ISSUE = 285
TRUSTED_RESULT_LOGIN = "github-actions[bot]"
MAX_LEDGER_PAGES = 20
MAX_RESULT_UTF8_BYTES = 64_000

_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_REQUESTER_RE = re.compile(r"^[A-Za-z0-9_.:@/+ -]{1,96}$")
_REQUEST_FIELDS = {"schema_version", "issue", "target_sha", "requester"}
_PROFILE_FIELDS = {
    "schema_version",
    "source_issue",
    "project_id",
    "project_path",
    "release_tag",
    "commit_sha",
    "pages_read",
    "entry_count",
    "blob_count",
    "tree_count",
    "tree_identity_sha256",
    "top_level_entry_counts",
    "event_literal_candidates",
    "athens_present",
    "thessaloniki_present",
    "provider_file_bytes_read",
    "external_bytes_persisted",
    "scenario_selection_authorized",
    "publication_authorized",
    "model_use_authorized",
}
_RESULT_FIELDS = {
    "schema_version",
    "source_issue",
    "target_sha",
    "execution_sha",
    "status",
    "failure_class",
    "profile",
    "provider_file_bytes_read",
    "external_bytes_persisted",
    "scenario_selection_authorized",
    "publication_authorized",
    "model_use_authorized",
}

_PROFILE = profile.profile_v10_tree
_FETCH_COMMENTS = fetch_repository_comments


class ScenarioTreeExecutionError(RuntimeError):
    """Fail-closed error for the dedicated scenario metadata action."""


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScenarioTreeExecutionError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value: str) -> Any:
    raise ScenarioTreeExecutionError(f"non-finite JSON constant: {value}")


def validate_request(body: object, *, expected_issue: int, execution_sha: str) -> dict[str, Any]:
    if type(expected_issue) is not int or expected_issue != SOURCE_ISSUE:
        raise ScenarioTreeExecutionError("wrong scenario metadata issue")
    if type(execution_sha) is not str or _SHA_RE.fullmatch(execution_sha) is None:
        raise ScenarioTreeExecutionError("invalid execution SHA")
    if type(body) is not str or body.count(REQUEST_MARKER) != 1:
        raise ScenarioTreeExecutionError("invalid scenario request marker")
    before, after = body.split(REQUEST_MARKER, 1)
    if before.strip() or not after.strip():
        raise ScenarioTreeExecutionError("scenario request envelope is not canonical")
    try:
        request = json.loads(after.strip(), object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except ScenarioTreeExecutionError:
        raise
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ScenarioTreeExecutionError("invalid scenario request JSON") from exc
    if type(request) is not dict or set(request) != _REQUEST_FIELDS:
        raise ScenarioTreeExecutionError("scenario request fields drifted")
    if request["schema_version"] != REQUEST_SCHEMA_VERSION:
        raise ScenarioTreeExecutionError("scenario request schema drifted")
    if type(request["issue"]) is not int or request["issue"] != SOURCE_ISSUE:
        raise ScenarioTreeExecutionError("scenario request issue drifted")
    if request["target_sha"] != execution_sha:
        raise ScenarioTreeExecutionError("scenario request target is not trusted main")
    requester = request["requester"]
    if type(requester) is not str or requester != requester.strip() or _REQUESTER_RE.fullmatch(requester) is None:
        raise ScenarioTreeExecutionError("invalid requester identity")
    return request


def _bounded_text(value: object, *, field: str) -> str:
    if type(value) is not str or not value or value != value.strip():
        raise ScenarioTreeExecutionError(f"{field} must be bounded text")
    if len(value.encode("utf-8")) > profile.MAX_PATH_UTF8_BYTES:
        raise ScenarioTreeExecutionError(f"{field} exceeds bounded policy")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise ScenarioTreeExecutionError(f"{field} contains control characters")
    return value


def validate_profile(value: object) -> dict[str, Any]:
    if type(value) is not dict or set(value) != _PROFILE_FIELDS:
        raise ScenarioTreeExecutionError("scenario profile fields drifted")
    exact = (
        ("schema_version", profile.SCHEMA_VERSION),
        ("source_issue", SOURCE_ISSUE),
        ("project_id", profile.PROJECT_ID),
        ("project_path", profile.PROJECT_PATH),
        ("release_tag", profile.RELEASE_TAG),
        ("provider_file_bytes_read", False),
        ("external_bytes_persisted", False),
        ("scenario_selection_authorized", False),
        ("publication_authorized", False),
        ("model_use_authorized", False),
    )
    for field, expected in exact:
        observed = value.get(field)
        if type(observed) is not type(expected) or observed != expected:
            raise ScenarioTreeExecutionError(f"scenario profile drifted at {field}")
    if type(value["commit_sha"]) is not str or _SHA_RE.fullmatch(value["commit_sha"]) is None:
        raise ScenarioTreeExecutionError("scenario profile commit SHA is invalid")
    if type(value["tree_identity_sha256"]) is not str or _SHA256_RE.fullmatch(value["tree_identity_sha256"]) is None:
        raise ScenarioTreeExecutionError("scenario tree identity SHA-256 is invalid")
    for field in ("pages_read", "entry_count", "blob_count", "tree_count"):
        observed = value[field]
        if type(observed) is not int or isinstance(observed, bool) or observed < 0:
            raise ScenarioTreeExecutionError(f"scenario {field} is invalid")
    if not (1 <= value["pages_read"] <= profile.MAX_PAGES):
        raise ScenarioTreeExecutionError("scenario page count is invalid")
    if not (1 <= value["entry_count"] <= profile.MAX_ENTRIES):
        raise ScenarioTreeExecutionError("scenario entry count is invalid")
    if value["entry_count"] != value["blob_count"] + value["tree_count"]:
        raise ScenarioTreeExecutionError("scenario entry counts disagree")

    top = value["top_level_entry_counts"]
    if type(top) is not dict:
        raise ScenarioTreeExecutionError("scenario top-level counts are invalid")
    if list(top) != sorted(top):
        raise ScenarioTreeExecutionError("scenario top-level counts are not canonical")
    for key, count in top.items():
        _bounded_text(key, field="scenario top-level name")
        if type(count) is not int or isinstance(count, bool) or count < 1:
            raise ScenarioTreeExecutionError("scenario top-level count is invalid")
    if sum(top.values()) != value["entry_count"]:
        raise ScenarioTreeExecutionError("scenario top-level counts do not cover inventory")

    candidates = value["event_literal_candidates"]
    if type(candidates) is not list or len(candidates) > profile.MAX_EVENT_CANDIDATES:
        raise ScenarioTreeExecutionError("scenario event candidates exceed policy")
    identities: list[tuple[str, str, str]] = []
    observed_presence = {literal: False for literal in profile.EVENT_LITERALS}
    for item in candidates:
        if type(item) is not dict or set(item) != {"event_literal", "path", "type", "object_sha1"}:
            raise ScenarioTreeExecutionError("scenario candidate shape drifted")
        literal = item["event_literal"]
        if literal not in profile.EVENT_LITERALS:
            raise ScenarioTreeExecutionError("scenario candidate event literal drifted")
        path = _bounded_text(item["path"], field="scenario candidate path")
        if literal not in path.casefold():
            raise ScenarioTreeExecutionError("scenario candidate literal/path binding drifted")
        if item["type"] not in ("blob", "tree"):
            raise ScenarioTreeExecutionError("scenario candidate type is invalid")
        if type(item["object_sha1"]) is not str or _SHA_RE.fullmatch(item["object_sha1"]) is None:
            raise ScenarioTreeExecutionError("scenario candidate object SHA is invalid")
        identities.append((literal, path, item["type"]))
        observed_presence[literal] = True
    if identities != sorted(identities):
        raise ScenarioTreeExecutionError("scenario candidates are not canonical")
    if len(set(identities)) != len(identities):
        raise ScenarioTreeExecutionError("scenario candidates contain duplicates")
    for literal, field in (("athens", "athens_present"), ("thessaloniki", "thessaloniki_present")):
        if type(value[field]) is not bool or value[field] is not observed_presence[literal]:
            raise ScenarioTreeExecutionError(f"scenario {field} disagrees with candidates")
    return value


def _base_result(*, execution_sha: str) -> dict[str, Any]:
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "source_issue": SOURCE_ISSUE,
        "target_sha": execution_sha,
        "execution_sha": execution_sha,
        "provider_file_bytes_read": False,
        "external_bytes_persisted": False,
        "scenario_selection_authorized": False,
        "publication_authorized": False,
        "model_use_authorized": False,
    }


def parse_terminal_result(body: object, *, execution_sha: str) -> bool:
    if type(body) is not str or RESULT_MARKER not in body:
        return False
    if body.count(RESULT_MARKER) != 1:
        raise ScenarioTreeExecutionError("scenario result marker is malformed")
    before, after = body.split(RESULT_MARKER, 1)
    if before.strip() or not after.strip():
        raise ScenarioTreeExecutionError("scenario result envelope is malformed")
    try:
        result = json.loads(after.strip(), object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except ScenarioTreeExecutionError:
        raise
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ScenarioTreeExecutionError("scenario result JSON is malformed") from exc
    if type(result) is not dict or set(result) != _RESULT_FIELDS:
        raise ScenarioTreeExecutionError("scenario result fields drifted")
    base = _base_result(execution_sha=execution_sha)
    for field, expected in base.items():
        if field in {"target_sha", "execution_sha"}:
            continue
        observed = result.get(field)
        if type(observed) is not type(expected) or observed != expected:
            raise ScenarioTreeExecutionError(f"scenario result drifted at {field}")
    target_sha = result.get("target_sha")
    observed_execution_sha = result.get("execution_sha")
    if (
        type(target_sha) is not str
        or _SHA_RE.fullmatch(target_sha) is None
        or type(observed_execution_sha) is not str
        or _SHA_RE.fullmatch(observed_execution_sha) is None
        or target_sha != observed_execution_sha
    ):
        raise ScenarioTreeExecutionError("scenario result execution identity is invalid")
    if result["status"] == "pass":
        if result["failure_class"] is not None:
            raise ScenarioTreeExecutionError("scenario PASS result carries failure class")
        validate_profile(result["profile"])
        return target_sha == execution_sha
    if result["status"] == "blocked":
        if result["failure_class"] != "metadata_acquisition_failure" or result["profile"] is not None:
            raise ScenarioTreeExecutionError("scenario blocked result widened evidence")
        return target_sha == execution_sha
    if result["status"] == "duplicate":
        if result["failure_class"] is not None or result["profile"] is not None:
            raise ScenarioTreeExecutionError("scenario duplicate result carries evidence")
        return target_sha == execution_sha
    raise ScenarioTreeExecutionError("scenario result has non-terminal status")


def has_terminal_result(*, repository: str, token: str, execution_sha: str) -> bool:
    try:
        comments = _FETCH_COMMENTS(repository, token, issue=SOURCE_ISSUE, max_pages=MAX_LEDGER_PAGES)
    except LedgerError as exc:
        raise ScenarioTreeExecutionError("scenario result ledger is incomplete") from exc
    for comment in comments:
        if type(comment) is not dict:
            raise ScenarioTreeExecutionError("scenario ledger contains non-object")
        user = comment.get("user")
        login = user.get("login") if type(user) is dict else None
        if login != TRUSTED_RESULT_LOGIN:
            continue
        if parse_terminal_result(comment.get("body"), execution_sha=execution_sha):
            return True
    return False


def execute_profile(*, repository: str, token: str, execution_sha: str) -> dict[str, Any]:
    if profile.profile_v10_tree is not _PROFILE or fetch_repository_comments is not _FETCH_COMMENTS:
        raise ScenarioTreeExecutionError("trusted scenario execution authority drifted")
    if has_terminal_result(repository=repository, token=token, execution_sha=execution_sha):
        return {
            **_base_result(execution_sha=execution_sha),
            "status": "duplicate",
            "failure_class": None,
            "profile": None,
        }
    try:
        tree_profile = _PROFILE()
        validate_profile(tree_profile)
        result = {
            **_base_result(execution_sha=execution_sha),
            "status": "pass",
            "failure_class": None,
            "profile": tree_profile,
        }
    except profile.ScenarioTreeProfileError:
        result = {
            **_base_result(execution_sha=execution_sha),
            "status": "blocked",
            "failure_class": "metadata_acquisition_failure",
            "profile": None,
        }
    encoded = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(encoded) > MAX_RESULT_UTF8_BYTES:
        raise ScenarioTreeExecutionError("scenario result exceeds publication limit")
    parse_terminal_result(RESULT_MARKER + "\n" + encoded.decode("utf-8"), execution_sha=execution_sha)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--comment-body-env", required=True)
    parser.add_argument("--expected-issue", type=int, required=True)
    parser.add_argument("--execution-sha", required=True)
    parser.add_argument("--repository")
    parser.add_argument("--token-env")
    parser.add_argument("--output")
    parser.add_argument("--validate-request-only", action="store_true")
    args = parser.parse_args(argv)

    validate_request(
        os.environ.get(args.comment_body_env),
        expected_issue=args.expected_issue,
        execution_sha=args.execution_sha,
    )
    if args.validate_request_only:
        return 0
    if not args.repository or not args.token_env or not args.output:
        parser.error("--repository, --token-env and --output are required for execution")
    token = os.environ.get(args.token_env)
    if not token:
        raise ScenarioTreeExecutionError("GitHub ledger token is absent")
    result = execute_profile(repository=args.repository, token=token, execution_sha=args.execution_sha)
    Path(args.output).write_text(
        json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
