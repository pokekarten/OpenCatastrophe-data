# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Profile explicitly supplied CEMS grading ZIPs without extraction or admission."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import re
from collections import Counter
from research_runners.cems_public_activation_availability_v0 import review, require

def profile(metadata: Path, activation: str, metadata_sha: str, product_id: int, archive: Path, archive_sha: str):
    review(metadata, activation, metadata_sha)
    doc=json.loads(metadata.read_text())['results'][0]
    products=[p for a in doc['aois'] for p in a['products'] if p['id']==product_id]
    require(len(products)==1,'exact product')
    p=products[0];v=p['version']
    require(v['statusCode']=='F' and p.get('downloadPath'),'final source product')
    require(re.fullmatch(r'[0-9a-f]{64}',archive_sha) is not None,'archive pin')
    require(archive.is_file() and archive.stat().st_size<=100*1024**2,'bounded archive')
    with archive.open('rb') as f: require(hashlib.file_digest(f,'sha256').hexdigest()==archive_sha,'exact archive')
    stem=PurePosixPath(p['downloadPath']).stem
    require(stem.startswith(activation+'_AOI') and stem.endswith('_v'+str(v['number'])),'product stem')
    with ZipFile(archive) as z:
        items=z.infolist();require(0<len(items)<=500,'bounded members')
        seen=set();groups={};exts=Counter();total=0;gpkg=0;summary=0
        for i in items:
            n=i.filename;path=PurePosixPath(n)
            require(not path.is_absolute() and '..' not in path.parts and '\\' not in n and n not in seen,'safe unique path')
            seen.add(n)
            if i.is_dir():continue
            require(not (i.flag_bits&1) and i.file_size<=500*1024**2,'unencrypted bounded member')
            total+=i.file_size;require(total<=1024**3,'uncompressed bound')
            e=path.suffix.lower();exts[e]+=1
            if e in {'.shp','.shx','.dbf','.prj'}:
                require((match := re.fullmatch(re.escape(stem.rsplit('_v',1)[0])+r'_[A-Za-z0-9]+_v([1-9][0-9]*)',path.stem)) and int(match[1])<=v['number'],'member product identity')
                groups.setdefault(str(path.with_suffix('')),set()).add(e)
            gpkg+=path.name==stem+'.gpkg'
            summary+=path.name==stem.rsplit('_v',1)[0]+'_summaryTable_v'+str(v['number'])+'.xlsx'
        require(gpkg==1 and summary==1 and groups,'expected original product formats')
        standalone_tables={k:e for k,e in groups.items() if re.search(r'_source_v[1-9][0-9]*$',k) and e=={'.dbf'}}
        groups={k:e for k,e in groups.items() if k not in standalone_tables}
        require(all(e=={'.shp','.shx','.dbf','.prj'} for e in groups.values()),'complete shapefile bundles')
        require(z.testzip() is None,'ZIP CRC')
    return {'schema':'CEMS_GRADING_ARCHIVE_PROFILE_V0','activation':activation,'product_id':product_id,'product_version':v['number'],'metadata_sha256':metadata_sha,'archive_sha256':archive_sha,'archive_bytes':archive.stat().st_size,'members_by_extension':dict(sorted(exts.items())),'complete_shapefile_bundles':len(groups),'standalone_source_table_count':len(standalone_tables),'shapefile_bundle_versions':dict(sorted(Counter(k.rsplit('_v',1)[1] for k in groups).items())),'uncompressed_bytes':total,'zip_crc_verified':True,'contents_scientifically_validated':False,'actual_loss':None,'model_admission':False}
