# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline ACS B25024/B25034 selected-county table/label validation."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

TABLES = {"B25024": "Units in Structure", "B25034": "Year Structure Built"}
MAX_BYTES = 20_000_000


class SourceError(ValueError):
    pass


def _check(condition, label):
    if not condition:
        raise SourceError(label)


def _reader(raw, expected_hash):
    _check(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES, "source byte bound")
    _check(bool(re.fullmatch(r"[0-9a-f]{64}", expected_hash or "")), "expected SHA256")
    _check(hashlib.sha256(raw).hexdigest() == expected_hash, "source SHA256 mismatch")
    return csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="|", strict=True)


def _value(token):
    if re.fullmatch(r"[0-9]+", token):
        return int(token)
    # Preserve explicit nonnumeric suppression/annotation, never treat as zero.
    if token in ("", "N", "(X)", "-", "**", "***", "*****") or re.fullmatch(r"-(?:666666666|888888888|999999999|222222222|333333333|555555555)", token):
        return None
    raise SourceError("unexpected estimate or margin token")


def validate(data, shell, table, county_ids, expected_data_sha256, expected_shell_sha256):
    _check(table in TABLES, "unsupported table")
    _check(isinstance(county_ids, list) and 0 < len(county_ids) <= 4000 and all(isinstance(k, str) and re.fullmatch(r"[0-9]{5}", k) and k[-3:] != "000" for k in county_ids) and len(set(county_ids)) == len(county_ids), "county ID list")
    reader = _reader(shell, expected_shell_sha256)
    _check(next(reader, []) == ["Table ID","Line","Indent","Unique ID","Label","Title","Universe","Type"], "shell header")
    labels = {}
    for row in reader:
        if not row or row[0] != table:
            continue
        _check(len(row) == 8 and row[5:] == [TABLES[table], "Housing units", "int"], "table scope")
        _check(row[3] not in labels and row[4].strip() and row[2] in ("0","1"), "label identity")
        labels[row[3]] = (row[2], row[4])
    fields = [f"{table}_{i:03}" for i in range(1, 12)]
    _check(list(labels) == fields and labels[fields[0]] == ("0","Total:") and all(labels[k][0] == "1" for k in fields[1:]), "partition labels")
    reader = _reader(data, expected_data_sha256)
    expected = ["GEO_ID"] + [f"{table}_{kind}{i:03}" for i in range(1,12) for kind in ("E","M")]
    _check(next(reader, []) == expected, "exact table header")
    keys = {"0500000US" + k: k for k in county_ids}
    found = {}
    checks = 0
    for row in reader:
        _check(len(row) == len(expected), "row width")
        if row[0] not in keys:
            continue
        county = keys[row[0]]
        _check(county not in found, "duplicate literal county ID")
        estimates = [_value(v) for v in row[1::2]]
        moe = [_value(v) for v in row[2::2]]
        if all(v is not None for v in estimates):
            _check(estimates[0] == sum(estimates[1:]), "partition mismatch")
            checks += 1
        found[county] = {key: {"estimate": val, "moe90": margin} for key,val,margin in zip(fields,estimates,moe,strict=True)}
    return {"table": table, "data_sha256": expected_data_sha256, "shell_sha256": expected_shell_sha256,
            "labels": {k:v[1] for k,v in labels.items()}, "county_roles": {k:found.get(k) for k in sorted(county_ids)},
            "missing_counties":sorted(set(county_ids)-set(found)),
            "checked_complete_partitions":checks, "actual_affected_assets":None,
            "joint_age_structure_distribution":None,"model_input_approved":False,
            "scope":"Housing-unit marginal counts, not structure counts or joint distribution. Caller pins exact source bytes; effective year and product vintage must be established from original source retrieval metadata. Missing/suppressed values are unknown."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path);p.add_argument("shell",type=Path)
    p.add_argument("--table",choices=TABLES,required=True);p.add_argument("--county",action="append",required=True)
    p.add_argument("--data-sha256",required=True);p.add_argument("--shell-sha256",required=True)
    a=p.parse_args()
    with a.data.open("rb") as d, a.shell.open("rb") as s:
        result=validate(d.read(MAX_BYTES+1),s.read(MAX_BYTES+1),a.table,a.county,a.data_sha256,a.shell_sha256)
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main()
