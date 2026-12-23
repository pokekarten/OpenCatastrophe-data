# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Report possible URL aliases in the non-admission landscape source register.

This is a review aid only: URL similarity never merges source identities, release
versions, scientific scope, or rights. Query strings and fragments are preserved.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit


def _url_key(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("authoritative_url must be non-empty text")
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError("authoritative_url contains whitespace or control characters")
    parts = urlsplit(value)
    if (parts.scheme.lower() not in {"http", "https"} or not parts.hostname
            or parts.username is not None or parts.password is not None):
        raise ValueError("authoritative_url must be an absolute public HTTP(S) URL")
    # Only normalize transport-level aliases. Do not drop query parameters or
    # fragments because providers can use them to identify a distinct resource.
    host = parts.hostname.lower()
    if ":" in host:  # Preserve IPv6 URL brackets.
        host = "[" + host + "]"
    port = parts.port
    netloc = host if port is None or (parts.scheme.lower(), port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/")
    return urlunsplit((parts.scheme.lower(), netloc, path, parts.query, parts.fragment))


def audit(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("entries"), list):
        raise ValueError("source register must contain an entries array")
    groups = defaultdict(list)
    ids = set()
    for row in payload["entries"]:
        if not isinstance(row, dict):
            raise ValueError("source register entry must be an object")
        candidate_id = row.get("candidate_id")
        if not isinstance(candidate_id, str) or not candidate_id or candidate_id in ids:
            raise ValueError("candidate_id must be unique non-empty text")
        ids.add(candidate_id)
        groups[_url_key(row.get("authoritative_url"))].append(row)
    findings = []
    identity_fields = ("candidate_id", "name", "provider", "temporal_scope",
                       "resolution_or_granularity", "rights_review_status", "admission_status")
    for key, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        findings.append({
            "normalized_url": key,
            "candidate_ids": sorted(r["candidate_id"] for r in rows),
            "observed_urls": sorted({r["authoritative_url"] for r in rows}),
            "identity_or_rights_differences": {
                field: [json.loads(v) for v in sorted({json.dumps(r.get(field), sort_keys=True) for r in rows})]
                for field in identity_fields
                if len({json.dumps(r.get(field), sort_keys=True) for r in rows}) > 1
            },
            "review_required": True,
            "automatic_merge_authorized": False,
        })
    return {"schema": "landscape-source-alias-audit-v0", "entries_checked": len(ids),
            "possible_alias_groups": findings, "review_needed": bool(findings),
            "automatic_merge_authorized": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", nargs="?", type=Path,
                        default=Path("landscape/sources.json"))
    args = parser.parse_args(argv)
    try:
        payload = json.loads(args.register.read_text(encoding="utf-8"))
        result = audit(payload)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print("INVALID_SOURCE_REGISTER: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 2 if result["review_needed"] else 0


if __name__ == "__main__":
    sys.exit(main())
