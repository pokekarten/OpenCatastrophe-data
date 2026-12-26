# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Historical GFDD premium/GDP sample. Not current coverage or a model input."""
import json
import base64
import binascii
import argparse
from pathlib import Path
from hashlib import sha256
from research_runners.wdi_population_sample_v0 import _parse_wdi,WdiError

COUNTRIES=(("IND","IN"),("JPN","JP"),("THA","TH"))
RESPONSE_YEARS=("2019","2020","2021")
REQUEST_YEARS=RESPONSE_YEARS+("2022",)
VINTAGE="2022-09-23"
PINS={
    "GFDD.DI.09":("Life insurance premium volume to GDP (%)",2025,
                 "56ffbf5dac994cc0532965ded2b1144a7e719e37bfc001e7119d6ceafaa9d02b",
                 "2026-12-26T02:30:38Z"),
    "GFDD.DI.10":("Non-life insurance premium volume to GDP (%)",2061,
                 "d48766b6d0298b615c98f3f779c3758cddf093968ca1efdeca0691216598fc6c",
                 "2026-12-26T02:31:03Z"),
}
def source_url(indicator):
    if indicator not in PINS:raise WdiError("unknown GFDD indicator")
    return "https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/"+indicator+"?date=2019:2022&format=json&per_page=100&source=32"

def _parse(raw,indicator,expected_sha):
    if indicator not in PINS:raise WdiError("unknown GFDD indicator")
    name,_,_,retrieved=PINS[indicator]
    p=_parse_wdi(raw,source_sha256=expected_sha,indicator=indicator,
                 unit="premium volume as percent of GDP (indicator definition)",
                 scope="historical national premium/GDP ratio only; not insured exposure, policy coverage, price, portfolio or market share",
                 countries=COUNTRIES,years=RESPONSE_YEARS,vintage=VINTAGE,
                 value_kind="nonnegative_decimal",native_decimal=1,source_id="32")
    # Preserve original indicator title and unspecified native status/unit.
    _,rows=json.loads(raw)
    if any(r["indicator"].get("value")!=name or r.get("obs_status")!="" for r in rows):
        raise WdiError("changed GFDD indicator title/status")
    for r in p["observations"]:
        r["availability"]="source_explicit_null" if r["missing"] else "observed"
    for c,_ in COUNTRIES:
        p["observations"].append({"country":c,"year":"2022","value":None,"value_decimal":None,
                                   "missing":True,"availability":"requested_year_omitted_from_response"})
    counts={k:sum(r["availability"]==k for r in p["observations"])
            for k in ("observed","source_explicit_null","requested_year_omitted_from_response")}
    p.update(requested_period=[REQUEST_YEARS[0],REQUEST_YEARS[-1]],response_period=[RESPONSE_YEARS[0],RESPONSE_YEARS[-1]],
             source_id="32",source_url=source_url(indicator),retrieved_utc=retrieved,
             source_coverage_counts=counts,source_publication_timestamp=None,
             source_provider="World Bank GFDD; premium source Sigma Reports, Swiss Re; GDP source WDI")
    return p

def parse(raw,indicator):
    if indicator not in PINS:raise WdiError("unknown GFDD indicator")
    _,size,expected,_=PINS[indicator]
    if type(raw) is not bytes or len(raw)!=size or sha256(raw).hexdigest()!=expected:
        raise WdiError("GFDD original bytes altered")
    return _parse(raw,indicator,expected)


FIXTURES=Path(__file__).resolve().parents[1]/"fixtures/worldbank_gfdd_insurance_premium"

def replay(directory=FIXTURES):
    out={}
    for indicator,(_,size,_,_) in PINS.items():
        p=Path(directory)/f"jpn-ind-tha-gfdd-di{indicator[-2:]}-2019-2022.json.b64"
        with p.open("rb") as f:
            encoded=f.read(size*2+1)
        if len(encoded)>size*2:raise WdiError("oversized GFDD fixture transport")
        try:
            raw=base64.b64decode(b"".join(encoded.splitlines()),validate=True)
        except binascii.Error as exc:
            raise WdiError("invalid GFDD fixture transport") from exc
        out[indicator]=parse(raw,indicator)
    return out

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--fixtures",type=Path,default=FIXTURES)
    args=a.parse_args()
    print(json.dumps(replay(args.fixtures),indent=2,sort_keys=True))
