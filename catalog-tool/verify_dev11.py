#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
from prepare_dev11 import check_sd
from build_registry import generate

def verify(root):
    source=Path('source');report=json.loads(Path('Build41-items.json').read_text(encoding='utf-8-sig'));receipt=json.loads(Path('Dev11-item-report.json').read_text(encoding='utf-8-sig'))
    h,d,_,_=generate(report)
    if (source/'catalog109_generated.h').read_text(encoding='utf-8')!=h or (source/'catalog109_generated.sha256').read_text().strip()!=d or receipt['registry_sha256']!=d:raise ValueError('Prepared registry mismatch')
    if hashlib.sha256((source/'catalog11_generated.h').read_bytes()).hexdigest()!=receipt['metadata_sha256']:raise ValueError('Prepared metadata mismatch')
    check_sd(root,d)
    print('PASS: prepared catalog, metadata and SD save compatibility guard')
if __name__=='__main__':
    try:verify(Path(sys.argv[1]))
    except (ValueError,OSError,KeyError) as e:sys.exit('FAIL: '+str(e))
