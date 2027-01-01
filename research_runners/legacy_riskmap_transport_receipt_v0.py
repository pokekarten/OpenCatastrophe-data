# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Validate historical public CI transport metadata without fetching any data."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from urllib.parse import urlsplit
import json,re
ROOT=Path(__file__).resolve().parents[1]
BOOK=ROOT/"research/receipts/globus-riskmap-transport-20261215.json"
PIN="a7917df5fff9008c9f13ddd9e2fb0532ebb4c8decbfee585b45043f8baa37046"
HEAD="f3ab988d97048f2aecacb1fbc5c6fb58a016d841"
RUN=49475828181
def need(v,m):
    if not v:raise ValueError(m)
def validate(d):
    need(d["run_id"]==RUN and d["workflow_head"]==HEAD and d["workflow_blob"]=="21cfe0844ada673675d8048e729fb9b7a849972b","exact historical run identity")
    rows=d["records"];need(len(rows)==36 and len({r["source"] for r in rows})==len({r["job_id"] for r in rows})==36,"unique complete job roster")
    counts=Counter();archive_bytes=0
    for v in rows:
        need(v["head_sha"]==HEAD and v["job_url"]==f"{d['run_url']}/job/{v['job_id']}","source job identity")
        u=urlsplit(v["source_url"]);need(u.scheme=="https" and u.hostname and not u.username and not u.password,"public HTTPS source")
        r=v["receipt"]
        if r is None:
            need(v["source"]=="gwis" and v["conclusion"]=="failure" and v["failed_before_http"] is True,"single pre-HTTP connection failure")
            counts["pre_http_failure"]+=1;continue
        need(v["conclusion"]=="success" and r["source"]==v["source"] and r["model_input_approved"] is False,"matching non-admitted source")
        status=r["status"];counts[status]+=1
        if status=="LICENCE_REVIEW_REQUIRED":
            need(v["declared_kind"]=="storm" and r["license_id_count"]==1 and r["recognized_license_id_count"]==0 and "bytes" not in r,"license-only evidence; no ZIP")
            continue
        need(type(r["bytes"]) is int and 0<r["bytes"]<=v["cap_bytes"],"bounded bytes")
        need(re.fullmatch("[0-9a-f]{64}",r["sha256"]) and re.fullmatch("[0-9a-f]{32}",r["md5"]),"hash encoding")
        need(r["source_bytes_persisted"] is False,"no raw persistence")
        if v["expected_md5"] is not None:
            need(r["publisher_checksum_checked"] is True and r["md5"]==v["expected_md5"],"exact expected checksum")
        else:need(r["publisher_checksum_checked"] is False,"no publisher checksum claim")
        if status=="ARCHIVE_RECEIVED_RESEARCH_ONLY":
            need(v["declared_kind"]=="zip" and r["archive_content_validated"] is False,"transport not content")
            need(r["zip_members"]>0 and 0<sum(r["member_format_counts"].values())<=r["zip_members"] and r["uncompressed_bytes_declared"]>0,"central-directory only metadata")
            archive_bytes+=r["bytes"]
        else:need(status=="CATALOGUE_RESPONSE_ONLY" and v["declared_kind"]=="catalogue" and "zip_members" not in r,"catalogue not map")
    need(counts=={"ARCHIVE_RECEIVED_RESEARCH_ONLY":25,"CATALOGUE_RESPONSE_ONLY":9,"LICENCE_REVIEW_REQUIRED":1,"pre_http_failure":1},"exact classified job totals")
    need(archive_bytes==1996603917,"exact total reported archive bytes")
    return {"records":len(rows),"statuses":dict(counts),"archive_transport_bytes":archive_bytes,"source_bytes_persisted":False,"archive_content_validated":False,"model_input_approved":False}
def run():
    raw=BOOK.read_bytes();need(sha256(raw).hexdigest()==PIN,"exact recovered metadata")
    return validate(json.loads(raw))
if __name__=="__main__":print(json.dumps(run(),sort_keys=True))
