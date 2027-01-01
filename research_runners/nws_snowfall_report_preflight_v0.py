# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline QC of NWS snowfall report table roles, not hazard footprints."""
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import argparse
import json
import re

HEADER = "Location Amount Time/Date Provider"
ROW = re.compile(
    r"^(.+?)\s{2,}(T|\d+(?:\.\d+)?)\s+in\s+(\d{4})\s+(AM|PM)\s+(\d{2}/\d{2})(?:\s{2,}(.*))?$"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


class PreBlocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.current = None
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            require(self.current is None, "nested pre")
            self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "pre":
            require(self.current is not None, "unmatched pre")
            self.blocks.append("".join(self.current))
            self.current = None


def parse_block(block, observation_dates):
    calendar = {}
    for day in observation_dates:
        require(isinstance(day, date), "explicit local calendar dates required")
        key = day.strftime("%m/%d")
        require(key not in calendar, "ambiguous observation day")
        calendar[key] = day.isoformat()
    require(bool(calendar), "missing observation calendar")
    header = False
    county = None
    rows = []
    for line in block.splitlines():
        value = line.strip()
        if not value:
            continue
        if " ".join(value.split()) == HEADER:
            require(not header and not rows, "duplicate header")
            header = True
            continue
        require(header, "missing table header")
        if value.startswith("...") and value.endswith("..."):
            county = value[3:-3].strip()
            require(bool(county), "empty county label")
            continue
        require(county is not None, "missing source county role")
        m = ROW.fullmatch(value)
        require(m is not None, "unrecognised observation row")
        location, token, clock, meridiem, day, provider = m.groups()
        require(1 <= int(clock[:2]) <= 12 and 0 <= int(clock[2:]) < 60, "invalid local clock")
        require(day in calendar, "observation date outside explicit calendar")
        trace = token == "T"
        amount = None if trace else Decimal(token)
        rows.append({"county_label":county,"location_literal":location.strip(),
                     "amount_inches":amount,"trace":trace,"observation_day_local":calendar[day],
                     "observation_clock_local":clock+" "+meridiem,
                     "provider_present":bool(provider and provider.strip())})
    require(header and rows, "empty snowfall table")
    return rows


def audit(path, expected_sha256, observation_dates):
    path = Path(path)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 2_000_000,
            "bounded local HTML original")
    raw = path.read_bytes()
    require(sha256(raw).hexdigest()==expected_sha256,"exact original pin")
    parser=PreBlocks()
    parser.feed(raw.decode("utf-8"))
    parser.close()
    require(parser.current is None,"unterminated pre")
    require(bool(parser.blocks),"no measurement blocks")
    rows=[]
    for block in parser.blocks:
        rows.extend(parse_block(block, observation_dates))
    amounts=[r["amount_inches"] for r in rows if r["amount_inches"] is not None]
    return {"profile":"OC_NWS_SNOWFALL_REPORT_PREFLIGHT_V0",
            "source_sha256":expected_sha256,"block_count":len(parser.blocks),
            "report_roles":len(rows),"trace_roles":sum(r["trace"] for r in rows),
            "numeric_roles":len(amounts),"explicit_numeric_zero_roles":sum(a==0 for a in amounts),
            "max_displayed_inches":str(max(amounts)) if amounts else None,
            "reported_local_day_counts":dict(sorted(Counter(r["observation_day_local"] for r in rows).items())),
            "missing_provider_roles":sum(not r["provider_present"] for r in rows),
            "actual_assets_affected":None,"actual_loss":None,"scientific_admission":False,
            "scope":"Observation roles only; trace is not numeric zero, explicit measurement days separate from source event labels, no unique event count, UTC conversion, spatial footprint or loss."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("--sha256",required=True)
    p.add_argument("--observation-day",action="append",required=True,type=date.fromisoformat)
    a=p.parse_args()
    print(json.dumps(audit(a.original,a.sha256,a.observation_day),sort_keys=True,indent=2))

if __name__=="__main__":
    main()
