# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline bounded declaration scope QA; metadata count is not a completeness proof."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, parse_qs

from scripts.probe_openfema_fixed_public_v0 import SourceError, _object, _finite, TERMS

ENTITY = "DisasterDeclarationsSummaries"
FLAGS = ("ihProgramDeclared", "iaProgramDeclared", "paProgramDeclared", "hmProgramDeclared")
MAX_BYTES = 2_000_000


def validate(raw: bytes, disaster_number: int) -> dict:
    if type(disaster_number) is not int or not 1 <= disaster_number <= 999999:
        raise SourceError("invalid disaster number")
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise SourceError("response byte limit")
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_finite)
    except (UnicodeDecodeError, ValueError) as exc:
        raise SourceError("invalid JSON") from exc
    if not isinstance(doc, dict) or set(doc) != {"metadata", ENTITY}:
        raise SourceError("entity mismatch")
    meta, rows = doc["metadata"], doc[ENTITY]
    if not isinstance(meta, dict) or not isinstance(rows, list):
        raise SourceError("response shape")
    query = f"disasterNumber eq {disaster_number}"
    top = meta.get("top")
    if (meta.get("entityname") != ENTITY or meta.get("version") != "v2"
            or meta.get("format") != "json" or meta.get("filter") != query
            or type(meta.get("skip")) is not int or meta["skip"] != 0
            or type(top) is not int or not 1 <= top <= 1000 or not 0 < len(rows) <= top
            or not isinstance(meta.get("url"), str)):
        raise SourceError("bounded request metadata")
    url = urlsplit(meta["url"])
    if (url.scheme or url.netloc or url.fragment or url.path != "/api/open/v2/"+ENTITY
            or parse_qs(url.query) != {"$filter": [query], "$top": [str(top)]}):
        raise SourceError("request path mismatch")
    count = meta.get("count")
    if count is not None and (type(count) is not int or count < 0):
        raise SourceError("metadata count")
    ids, areas, declarations, counties = set(), set(), set(), set()
    flag_counts = Counter()
    noncounty = 0
    for row in rows:
        if not isinstance(row, dict):
            raise SourceError("row shape")
        rid, area, state, dtype = (row.get(k) for k in ("id","designatedArea","state","declarationType"))
        fips_state, fips_county = row.get("fipsStateCode"), row.get("fipsCountyCode")
        if (not isinstance(rid,str) or not rid or rid in ids or not isinstance(area,str) or not area.strip()
                or not isinstance(state,str) or not re.fullmatch(r"[A-Z]{2}",state)
                or dtype not in ("DR","EM","FM") or type(row.get("disasterNumber")) is not int
                or row["disasterNumber"] != disaster_number
                or row.get("femaDeclarationString") != f"{dtype}-{disaster_number}-{state}"
                or not isinstance(fips_state,str) or not re.fullmatch(r"[0-9]{2}",fips_state)
                or (fips_county is not None and (not isinstance(fips_county,str) or not re.fullmatch(r"[0-9]{3}",fips_county)))):
            raise SourceError("row identity or geography")
        if any(type(row.get(flag)) is not bool for flag in FLAGS):
            raise SourceError("missing or non-boolean program flags")
        if not isinstance(row.get("tribalRequest"),bool):
            raise SourceError("missing tribal role")
        declaration = row["femaDeclarationString"]
        role = declaration, area, fips_state, fips_county
        if role in areas:
            raise SourceError("duplicate area designation; reconcile before counting")
        areas.add(role); ids.add(rid); declarations.add(declaration)
        if fips_county in (None,"000") or row["tribalRequest"]:
            noncounty += 1
        else:
            county = declaration, fips_state+fips_county
            if county in counties:
                raise SourceError("duplicate county designation")
            counties.add(county)
        flag_counts.update(flag for flag in FLAGS if row[flag])
    return {"source_id":"fema.openfema.disaster-declarations-summaries.v2",
            "response_sha256":sha256(raw).hexdigest(),"returned_rows":len(rows),
            "metadata_count": count, "metadata_count_matches_returned":count == len(rows),
            "unique_declarations":len(declarations),"county_roles":len(counties),
            "noncounty_or_tribal_roles":noncounty,
            "program_true_row_counts":{f:flag_counts[f] for f in FLAGS},
            "complete_catalog_verified":False,"physical_event_frequency_verified":False,
            "assistance_disbursement_verified":False,"model_input_approved":False,
            "individual_decision_authorized":False,"fema_terms":TERMS}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("--disaster-number",required=True,type=int)
    a=p.parse_args()
    with a.original.open("rb") as f:
        print(json.dumps(validate(f.read(MAX_BYTES+1), a.disaster_number),sort_keys=True))


if __name__ == "__main__":
    main()
