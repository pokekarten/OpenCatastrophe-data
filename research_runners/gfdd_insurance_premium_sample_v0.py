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

def read_original(indicator,directory=FIXTURES):
    if indicator not in PINS:raise WdiError("unknown GFDD indicator")
    size=PINS[indicator][1]
    p=Path(directory)/f"jpn-ind-tha-gfdd-di{indicator[-2:]}-2019-2022.json.b64"
    with p.open("rb") as f:
        encoded=f.read(size*2+1)
    if len(encoded)>size*2:raise WdiError("oversized GFDD fixture transport")
    try:return base64.b64decode(b"".join(encoded.splitlines()),validate=True)
    except binascii.Error as exc:raise WdiError("invalid GFDD fixture transport") from exc

def replay(directory=FIXTURES):
    return {indicator:parse(read_original(indicator,directory),indicator) for indicator in PINS}


REGISTRY_SOURCE_ID="worldbank.gfdd.insurance-premium-gdp.v2022"
REGISTRY_MANIFEST=Path(__file__).resolve().parents[1]/"manifests"/(REGISTRY_SOURCE_ID+".json")
REGISTRY_MANIFEST_SHA="1a1fe4264620e4af09f94caf8b67ccceb4ccb81971790ba491799870006accb3"
REGISTRY_LICENCE_URL="https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development"

def registry_candidates(manifest_raw, read_original):
    """Normalize two exact independent response receipts into review-only row candidates.

    No DB writes, sample IDs, canonical PostgreSQL JSONB hash or created_at are
    generated; those belong to a later independently authorized ingestion owner.
    The source_id in the provider payload remains 32, distinct from our
    canonical registry product identifier.
    """
    from scripts.validate_manifest import assert_public_asset_allowed, _strict_object, _reject_constant
    if type(manifest_raw) is not bytes or sha256(manifest_raw).hexdigest()!=REGISTRY_MANIFEST_SHA:
        raise WdiError("changed canonical GFDD source manifest")
    manifest=json.loads(manifest_raw,object_pairs_hook=_strict_object,parse_constant=_reject_constant)
    assert_public_asset_allowed(manifest,"metadata")
    if (manifest["dataset_id"]!=REGISTRY_SOURCE_ID or manifest["version_or_release"]!=VINTAGE
            or manifest["review"]["status"]!="approved_metadata_only"
            or manifest["redistribution"]["scope"]!="metadata_only"):
        raise WdiError("GFDD registration exceeds source scope")
    rows=[]
    for indicator,(_,size,digest,retrieved) in PINS.items():
        normalized=parse(read_original(indicator),indicator)
        # Separate reported null from requested omissions. Preserve exact provider
        # values/scale and dates as parsed, without filling or combining countries.
        normalized.update(registry_source_id=REGISTRY_SOURCE_ID,
                          registry_manifest_sha256=REGISTRY_MANIFEST_SHA,
                          observed_source_byte_count=size,
                          source_fixture=f"fixtures/worldbank_gfdd_insurance_premium/jpn-ind-tha-gfdd-di{indicator[-2:]}-2019-2022.json.b64",
                          local_normalization="reported observations plus explicitly labelled requested omissions; exact value_decimal retained")
        row=dict(source_id=REGISTRY_SOURCE_ID,source_url=source_url(indicator),
                 sample_kind="observed_values",sample_json=normalized,
                 provider_response_sha256=digest,provider_license="CC-BY-4.0 (World Bank published GFDD dataset)",
                 licence_evidence_url=REGISTRY_LICENCE_URL,
                 rights_scope="Exact derived GFDD indicator response and its normalized research metadata only; World Bank GFDD, premium source Sigma Reports Swiss Re, GDP source WDI. No rights to separately sourced Swiss Re Sigma data; no new raw persistence or model admission.",
                 product_version=VINTAGE,request_identity=source_url(indicator),
                 retrieved_at=retrieved,research_only=True,model_input_approved=False,
                 source_byte_persistence_authorized=False)
        rows.append(row)
    return dict(schema="worldbank-gfdd-registry-research-candidates-v0",
                registry_source_key="manifest:"+REGISTRY_SOURCE_ID,
                manifest_sha256=REGISTRY_MANIFEST_SHA,source_record_status="candidate_registration_not_verified_in_db",
                sample_rows=rows,missing_database_fields=["sample_id","sample_sha256","created_at"],
                sample_sha256_policy="compute from canonical PostgreSQL JSONB representation only at independently reviewed ingestion; no hash or insertion claimed",
                database_write_authorized=False,model_input_approved=False)

def registry_replay(directory=FIXTURES, manifest_path=REGISTRY_MANIFEST):
    with Path(manifest_path).open("rb") as f:
        raw_manifest=f.read(65537)
    if len(raw_manifest)>65536:raise WdiError("oversized GFDD source manifest")
    return registry_candidates(raw_manifest,lambda indicator:read_original(indicator,directory))

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--fixtures",type=Path,default=FIXTURES)
    a.add_argument("--registry-candidates",action="store_true",help="Review-only canonical product and two separate research-sample rows")
    a.add_argument("--manifest",type=Path,default=REGISTRY_MANIFEST)
    args=a.parse_args()
    out=registry_replay(args.fixtures,args.manifest) if args.registry_candidates else replay(args.fixtures)
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
