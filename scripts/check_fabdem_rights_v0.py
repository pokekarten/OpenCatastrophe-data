#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Fail-closed commercial-use preflight for FABDEM-dependent candidates.

Inventory-only rights gate; not a source-byte check or admission.
"""
import argparse
import json
from pathlib import Path

FABDEM_ID = "uk.bristol.fabdem.v1-2"


def check(gis, upstream):
    g = {x["candidate_id"]: x for x in gis["entries"]}
    u = {x["candidate_id"]: x for x in upstream["entries"]}
    if FABDEM_ID not in g:
        raise ValueError("FABDEM canonical candidate missing")
    base = g[FABDEM_ID]
    if ("noncommercial" not in base["access_class_hint"].lower()
            and "noncommercial" not in base["note"].lower()):
        raise ValueError("FABDEM rights evidence changed: manual re-review required")
    derived = [x for x in u.values() if "fabdem" in (
        x.get("access_class_hint", "") + " " + x.get("note", "")).lower()]
    if not derived:
        raise ValueError("No FABDEM-dependent candidate found; recheck source mapping")
    return {
        "source_id": FABDEM_ID,
        "commercial_model_use": "BLOCKED_UNLESS_SEPARATE_LICENSE",
        "redistribution": "NOT_APPROVED",
        "original_sample_neon": "NOT_ATTEMPTED",
        "derivative_candidates": [
            {"candidate_id": x["candidate_id"],
             "commercial_model_use": "REVIEW_UPSTREAM_FABDEM_LICENSE"}
            for x in derived],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gis", type=Path)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = check(json.loads(args.gis.read_text()),
                   json.loads(args.upstream.read_text()))
    value = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.out:
        args.out.write_text(value)
    else:
        print(value, end="")


if __name__ == "__main__":
    main()
