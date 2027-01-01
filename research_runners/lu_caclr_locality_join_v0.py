# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Aggregate a pinned ACT CACLR locality/commune snapshot without address rows."""
from __future__ import annotations
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

SOURCE_URL = "https://download.data.public.lu/resources/registre-national-des-localites-et-des-rues/20261221-033003/caclr.zip"
SOURCE_SHA256 = "70d32cbb247539269e38c6fe79ec9bffa95675242339b778ab3b45f1beeca795"
SOURCE_BYTES = 1957782
SOURCE_VERSION = "20261221-033003"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(z, name, width):
    infos = [x for x in z.infolist() if x.filename == name]
    require(len(infos) == 1 and infos[0].file_size < 1_000_000, "bounded register member")
    result = z.read(infos[0]).splitlines()
    require(result and all(len(x) == width for x in result), "fixed record width")
    return result


def aggregate(communities, localities, cantons, districts):
    # Fixed positions observed in this original edition. The terminal O/N
    # suffix is retained solely as a literal category, not interpreted.
    require(all(len(r) == 95 for r in communities), "commune width")
    require(all(len(r) == 115 for r in localities), "locality width")
    require(all(len(r) == 57 for r in cantons), "canton width")
    require(all(len(r) == 54 for r in districts), "district width")
    ckeys = [(r[92:94], r[:2]) for r in communities]
    require(len(set(ckeys)) == len(ckeys), "duplicate canton-commune key")
    require(all(a.isdigit() and b.isdigit() for a,b in ckeys), "numeric code")
    cmap = {key:r[94:95] for key,r in zip(ckeys,communities)}
    require(set(cmap.values()) <= {b"O",b"N"}, "unknown terminal category")
    ids = [r[:5] for r in localities]
    require(len(ids) == len(set(ids)) and all(x.isdigit() for x in ids), "locality identifier")
    lkeys = [(r[109:111],r[112:114]) for r in localities]
    require(all(a.isdigit() and b.isdigit() for a,b in lkeys), "numeric locality join key")
    dates = Counter((bool(r[88:98].strip()), cmap.get(k,b"?")) for r,k in zip(localities,lkeys))
    return dict(commune_rows=len(communities),commune_codes_alone=len({k[1] for k in ckeys}),
        commune_composite_keys=len(cmap),locality_rows=len(localities),unique_locality_ids=len(set(ids)),
        distinct_locality_commune_keys=len(set(lkeys)),register_canton_rows=len(cantons),legacy_district_rows=len(districts),
        unmatched_composite_localities=sum(k not in cmap for k in lkeys),
        null_end_validity_locality_rows=sum(v for (has_end,_),v in dates.items() if not has_end),
        non_null_end_validity_locality_rows=sum(v for (has_end,_),v in dates.items() if has_end),
        end_date_by_literal_commune_suffix={f"{'present' if has_end else 'blank'}:{flag.decode('ascii')}":v
                                           for (has_end,flag),v in sorted(dates.items())})


def inspect(path):
    raw = Path(path).read_bytes()
    require(len(raw)==SOURCE_BYTES and sha256(raw).hexdigest()==SOURCE_SHA256, "exact original archive pin")
    with ZipFile(path) as z:
        require(len(z.infolist()) == 13, "original member count")
        # Do not read the address or building files, not needed for this experiment.
        c,l,ca,d = (rows(z,name,width) for name,width in
                    (("COMMUALL",95),("LOCALITE",115),("CANTON",57),("DISTRICT",54)))
        counts = aggregate(c,l,ca,d)
    return dict(schema="lu_caclr_locality_join_v0",source_url=SOURCE_URL,source_sha256=SOURCE_SHA256,
        source_version=SOURCE_VERSION,archive_members=13,provider="Administration du cadastre et de la topographie Luxembourg",
        counts=counts,model_input_admitted=False,source_rows_emitted=False,geographic_coordinates_present=False,
        scope="Reference locality/commune linkage only. No actual building ID, geometry, address, exposure or insured loss.")


if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("original",type=Path);a=p.parse_args()
    print(json.dumps(inspect(a.original),sort_keys=True,separators=(",",":")))
