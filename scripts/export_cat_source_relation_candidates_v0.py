# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Read-only, scoped source_relation candidate export from canonical registry evidence.

No provider-byte downloads, SQL execution, DB writes, model admission, raw rights
changes, physical identity or automatic sync. The four registry columns are
compatible with registry.source_relation; note carries structured candidate evidence.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
from scripts.audit_insurance_landscape_sync_v0 import load
from scripts.audit_cat_source_registry_three_way_v0 import _neon

REPO = "pokekarten/OpenCatastrophe-data"
KNOWLEDGE_AS_OF = "2026-12-26T03:36:14Z"
EVIDENCE_COMMIT = "6a60a34d3cea6321f3c0b87136545a24ece444f2"

def evidence_url(path):
    return f"https://github.com/{REPO}/blob/{EVIDENCE_COMMIT}/{path}"
# Public source-document identities, not a private database dump.
EXPECTED = json.loads(r'''{"access:noaa.ncei.ghcn-daily":{"source_key":"access:noaa.ncei.ghcn-daily","classification":"access_contract","source_id":"noaa.ncei.ghcn-daily","review_status":"documented_only","rights_status":"not_reviewed","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"access/noaa.ncei.ghcn-daily.json","git_blob_sha":"66f7c1684cfd1426445fd04569eb6a776aba954c","git_commit_sha":"2c9cfeeec62c81609e63e58465f7882622054b7e"},"access:noaa.ncei.ghcnd-central-park-gzip":{"source_key":"access:noaa.ncei.ghcnd-central-park-gzip","classification":"access_contract","source_id":"noaa.ncei.ghcnd-central-park-gzip","review_status":"probe_ready","rights_status":"verified","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"access/noaa.ncei.ghcnd-central-park-gzip.json","git_blob_sha":"ff806df00a57b11b9fc7ebf12e8b043c7ed638a0","git_commit_sha":"88e9062e464110fdb91f93fb7ceb412efcd1bcb8"},"access:noaa.nodd.ghcnd-central-park-complete":{"source_key":"access:noaa.nodd.ghcnd-central-park-complete","classification":"access_contract","source_id":"noaa.nodd.ghcnd-central-park-complete","review_status":"probe_ready","rights_status":"verified","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"access/noaa.nodd.ghcnd-central-park-complete.json","git_blob_sha":"cf573b4f8789d9c2f79a07d0684dc32180f0fc44","git_commit_sha":"88e9062e464110fdb91f93fb7ceb412efcd1bcb8"},"access:noaa.nodd.ghcnd-central-park-range":{"source_key":"access:noaa.nodd.ghcnd-central-park-range","classification":"access_contract","source_id":"noaa.nodd.ghcnd-central-park-range","review_status":"probe_ready","rights_status":"verified","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"access/noaa.nodd.ghcnd-central-park-range.json","git_blob_sha":"5708d1ddbee3d800d9586e8cb173ba9884d28c4f","git_commit_sha":"88e9062e464110fdb91f93fb7ceb412efcd1bcb8"},"landscape_file:sources-ghsl-built-s-2026":{"source_key":"landscape_file:sources-ghsl-built-s-2026","classification":"landscape_candidate","source_id":"sources-ghsl-built-s-2026","review_status":"non_admission_discovery_only","rights_status":"not_reviewed","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"landscape/sources-ghsl-built-s-2026.json","git_blob_sha":"aad045a82a577b1ed194f96e7675e235d89b72b1","git_commit_sha":"98c6391a05af0b5d622487aca3ff214a14d00695"},"landscape_file:sources-ghsl-built-v-2026":{"source_key":"landscape_file:sources-ghsl-built-v-2026","classification":"landscape_candidate","source_id":"sources-ghsl-built-v-2026","review_status":"non_admission_discovery_only","rights_status":"not_reviewed","admissible_for_raw":false,"repo":"pokekarten/OpenCatastrophe-data","git_path":"landscape/sources-ghsl-built-v-2026.json","git_blob_sha":"7775d69c08d6229a4de2dd2f973d61fbd87fe3eb","git_commit_sha":"98c6391a05af0b5d622487aca3ff214a14d00695"}}''')
EVIDENCE = json.loads(r'''{"access/noaa.ncei.ghcn-daily.json":"66f7c1684cfd1426445fd04569eb6a776aba954c","access/noaa.ncei.ghcnd-central-park-gzip.json":"ff806df00a57b11b9fc7ebf12e8b043c7ed638a0","access/noaa.nodd.ghcnd-central-park-complete.json":"cf573b4f8789d9c2f79a07d0684dc32180f0fc44","access/noaa.nodd.ghcnd-central-park-range.json":"5708d1ddbee3d800d9586e8cb173ba9884d28c4f","landscape/sources-ghsl-built-s-2026.json":"aad045a82a577b1ed194f96e7675e235d89b72b1","landscape/sources-ghsl-built-v-2026.json":"7775d69c08d6229a4de2dd2f973d61fbd87fe3eb","docs/research/ghsl-built-s-v-exact-native-block-execution-gate-20261112.md":"4b5dbc309afa027785134252784bc25361f725d6","docs/research/overture-2026-10-21-buildings-gers-identity-rights-boundary-20261103.md":"aade2727aa639001564dfb981c90e3aa9af13741","docs/research/ghcnd-ncei-us-cat-raw-quarantine-v0.md":"062775be31c231b31009fe5906b9a5c0a1fa5eae"}''')
GHCN = "access:noaa.ncei.ghcn-daily"
FULL = "access:noaa.nodd.ghcnd-central-park-complete"
RANGE = "access:noaa.nodd.ghcnd-central-park-range"
GZIP = "access:noaa.ncei.ghcnd-central-park-gzip"
SURFACE = "landscape_file:sources-ghsl-built-s-2026"
VOLUME = "landscape_file:sources-ghsl-built-v-2026"
GHSL_RECEIPT = "docs/research/ghsl-built-s-v-exact-native-block-execution-gate-20261112.md"
NOAA_RECEIPT = "docs/research/ghcnd-ncei-us-cat-raw-quarantine-v0.md"
OVERTURE_RECEIPT = "docs/research/overture-2026-10-21-buildings-gers-identity-rights-boundary-20261103.md"

def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def required(ok, message):
    if not ok:
        raise ValueError(message)

def candidates(rows, read_evidence):
    """The caller independently exports source_record metadata and supplies pinned docs.
    No inferred aliases: a missing canonical key blocks the export.
    """
    required(type(rows) is list and 0 < len(rows) <= 500, "bounded source_record list")
    required(all(type(r) is dict and type(r.get("source_key")) is str for r in rows), "source keys")
    keys = [r["source_key"] for r in rows]
    required(len(keys) == len(set(keys)), "duplicate source key")
    lookup = {r["source_key"]: r for r in rows}
    required(set(EXPECTED) <= set(lookup), "missing canonical registered source key")
    selected = [lookup[k] for k in EXPECTED]
    _neon(selected, "source relation registry export")
    for key, expected in EXPECTED.items():
        required(all(lookup[key].get(k) == v and type(lookup[key].get(k)) is type(v)
                     for k, v in expected.items()), "changed source record pin: " + key)
    checked = {}
    for path, sha in EVIDENCE.items():
        raw = read_evidence(path)
        required(type(raw) is bytes and len(raw) <= 65536, "bounded public evidence")
        required(git_blob(raw) == sha, "changed evidence blob: " + path)
        checked[path] = hashlib.sha256(raw).hexdigest()

    def make(origin, target, relation_type, scope, family, versions, observed, rights, docs):
        required(origin != target and origin in EXPECTED and target in EXPECTED, "relation identity")
        # Registry schema has no dedicated timestamps or proof columns: explicitly
        # preserve them in note; null valid interval is unknown, never eternity.
        note = dict(schema="cat-source-relation-candidate-v0", status="candidate_not_admitted",
                    source_family=family, scope=scope, source_versions=versions,
                    observed_source_utc=observed, knowledge_as_of=KNOWLEDGE_AS_OF,
                    valid_from=None, valid_to=None, validity_note="exact historical scope only; no version-valid interval established",
                    rights_scope=rights, source_endpoint_pins={k: EXPECTED[k]["git_blob_sha"] for k in (origin,target)},
                    evidence=[dict(path=p,url=evidence_url(p),git_blob_sha=EVIDENCE[p],sha256=checked[p]) for p in docs],
                    physical_identity=False, independence_claim=False, raw_admission=False,
                    model_input_approved=False)
        return dict(origin_key=origin,target_key=target,relation_type=relation_type,
                    note=json.dumps(note,sort_keys=True,separators=(",",":"),allow_nan=False))

    noaa_family = "NOAA GHCN-Daily"
    noaa_rights = "Existing endpoint-specific contract review only. General GHCN documented/unreviewed; no cross-endpoint rights transfer."
    out=[]
    for source in (FULL,RANGE,GZIP):
        out.append(make(source,GHCN,"source_family_member",
            "Same GHCN-Daily product family; actual source contracts refer to same source_id. No equality, independent station evidence, or universal rights.",
            noaa_family,["rolling GHCN-Daily 3.x","general contract 3.34-upd-2026080518 (historical, not a bound station-file release)"],
            ["2026-11-02 (day precision; source contract review)"],noaa_rights,
            [EXPECTED[source]["git_path"],EXPECTED[GHCN]["git_path"]]))
    out.append(make(RANGE,FULL,"same_object_different_retrieval_scope",
        "Same fixed NODD station CSV path; range is only first 65536 bytes, full contract is bounded whole-object. Mutable retrieval dates/hash can differ. Never treat prefix hash as full hash or infer file equality.",
        noaa_family,["rolling GHCN-Daily 3.x; exact release unbound"],
        ["2026-11-02 (day precision; documented prefix observation)"],noaa_rights,
        [EXPECTED[RANGE]["git_path"],EXPECTED[FULL]["git_path"]]))
    out.append(make(GZIP,FULL,"alternative_distribution_same_station",
        "Same station identity (USW00094728), NCEI GZIP and NODD CSV are different representations and rolling vintages. Documented comparison does not establish byte equality or independent station series.",
        noaa_family,["rolling GHCN-Daily; NCEI source object dated through 2026-10-28, not a release ID"],
        ["2026-11-02 (day precision; exact source retrieval documented)"],noaa_rights,
        [EXPECTED[GZIP]["git_path"],EXPECTED[FULL]["git_path"],NOAA_RECEIPT]))
    out.append(make(VOLUME,SURFACE,"complementary_dependent_discovery_shards",
        "Registered keys refer to catalogue shards, not independently registered products. Single E2020 matched 32x32 native window, 30 arcsec EPSG:4326: m3 modelled volume vs m2 surface, dependent estimates; not independent building observations or a building identity match.",
        "EC JRC GHSL",["GHS-BUILT-V R2023A E2020","GHS-BUILT-S R2023A E2020"],
        ["2026-11-12T21:23:21Z (surface)","2026-11-12T21:23:22Z (volume)"],
        "Catalogue keys remain rights not reviewed. Prior CC BY 4.0 review limited to one observed aggregate window; no propagation to raw, full products or model inputs.",
        [EXPECTED[VOLUME]["git_path"],EXPECTED[SURFACE]["git_path"],GHSL_RECEIPT]))
    check = [(r["origin_key"],r["target_key"],r["relation_type"]) for r in out]
    required(len(check)==len(set(check)), "duplicate relation")
    # All types are fixed informational relationships, not derivation edges.
    # No caller-defined aliases, transitive identity, or derivation graph admitted.
    return dict(schema="cat-source-relation-candidate-export-v0",
                status="review_only_not_registry_admission", knowledge_as_of=KNOWLEDGE_AS_OF,
                relation_candidates=sorted(out,key=lambda r:(r["origin_key"],r["target_key"],r["relation_type"])),
                unmatched_product_keys=[
                    dict(source="GHS-BUILT-S/V R2023A",reason="product-level key not established by the selected registry records; only discovery shard candidates exported"),
                    dict(source="Overture buildings release 2026-10-21.0",reason="no independently verified product-level key in this reviewed snapshot; mixed landscape shard not an interchangeable product identity; no Google/Microsoft/OSM/Esri alias or contributor edge",
                         evidence=dict(path=OVERTURE_RECEIPT,url=evidence_url(OVERTURE_RECEIPT),git_blob_sha=EVIDENCE[OVERTURE_RECEIPT],sha256=checked[OVERTURE_RECEIPT]))],
                registry_write_authorized=False, model_input_approved=False,
                raw_data_downloaded=False, physical_asset_matches_created=False)

def read_bounded(root, path):
    with (root/path).open("rb") as source:
        return source.read(65537)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-record-export",type=Path,required=True)
    p.add_argument("--repository-root",type=Path,default=Path("."))
    args=p.parse_args(argv)
    try:
        report=candidates(load(args.source_record_export),
                          lambda path:read_bounded(args.repository_root,path))
    except (ValueError,OSError,UnicodeError) as exc:
        print("BLOCKED: "+str(exc),file=sys.stderr)
        return 1
    print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
