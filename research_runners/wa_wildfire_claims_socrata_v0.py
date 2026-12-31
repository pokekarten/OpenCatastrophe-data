# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline paired-representation QA for official WA OIC dataset 4iha-unm9.

Visible ZIP cohorts only; source suppresses counts below ten. No raw rows
are emitted, and no ZIP-to-event, insured exposure or statewide inference.
"""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import re

FIELDS = ("claims_reported_asofdate", "line_of_business", "zip_code",
          "total_claims_reported", "total_incurred_loss", "total_paid_loss")


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def amount(v):
    if not isinstance(v, str) or not re.fullmatch(r"\d{1,16}(?:\.\d{1,2})?", v):
        raise ValueError("invalid monetary token")
    return Decimal(v)


def normal(rows):
    result = {}
    for row in rows:
        if set(row) != set(FIELDS):
            raise ValueError("unexpected schema")
        date, lob, zip_code, count, incurred, paid = (row[f] for f in FIELDS)
        if not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T00:00:00\.000", date):
            raise ValueError("invalid accounting date")
        datetime.fromisoformat(date)
        if lob != "Residential Property" or not isinstance(zip_code, str) or not re.fullmatch(r"[0-9]{5}", zip_code):
            raise ValueError("unexpected scope or ZIP")
        if not isinstance(count, str) or not re.fullmatch(r"[0-9]{1,9}", count) or int(count) < 10:
            raise ValueError("invalid or suppressed count")
        key = (date[:10], lob, zip_code)
        if key in result:
            raise ValueError("duplicate cohort")
        result[key] = (int(count), amount(incurred), amount(paid))
    return result


def audit(json_bytes, csv_bytes, metadata_bytes):
    if max(map(len, (json_bytes, csv_bytes, metadata_bytes))) > 8_000_000:
        raise ValueError("input exceeds bounded diagnostic")
    metadata = json.loads(metadata_bytes, object_pairs_hook=unique)
    if metadata.get("id") != "4iha-unm9" or {c["fieldName"] for c in metadata["columns"]} != set(FIELDS):
        raise ValueError("wrong dataset")
    desc = metadata.get("description", "").lower()
    if not all(x in desc for x in ("at least 10 wildfire claims", "residential property", "june 1, 2026")):
        raise ValueError("source scope changed")
    reader = csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != list(FIELDS):
        raise ValueError("CSV columns changed")
    lhs = normal(json.loads(json_bytes, object_pairs_hook=unique))
    rhs = normal(reader)
    if not lhs or lhs != rhs:
        raise ValueError("pair mismatch")
    dates = sorted({k[0] for k in lhs})
    return {
        "contract": "WA_OIC_WILDFIRE_CLAIMS_PAIRED_QA_V0",
        "dataset": "4iha-unm9",
        "source_sha256": dict(zip(("json", "csv", "metadata"), (sha256(x).hexdigest() for x in (json_bytes, csv_bytes, metadata_bytes)))),
        "source_license_id": metadata.get("licenseId"),
        "visible_cohort_rows": len(lhs),
        "reported_dates": dates,
        "unknown_zip_roles": sum(k[2] == "99999" for k in lhs),
        "payments_exceed_incurred_roles": sum(v[2] > v[1] for v in lhs.values()),
        "exact_cross_representation": True,
        "statewide_total": None,
        "event_allocation": None,
        "model_input_approved": False,
        "raw_redistribution_admitted": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("json", "csv", "metadata"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(*(getattr(args, name).read_bytes() for name in ("json", "csv", "metadata"))), indent=2))
