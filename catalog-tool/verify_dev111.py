#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
from prepare_dev111 import make
from build_registry import generate

def verify():
    report=json.loads(Path('Build41-items.json').read_text(encoding='utf-8-sig'))
    header,stats=make(report)
    if Path('source/catalog109_generated.sha256').read_text().strip()!=stats['registry_sha256']:raise ValueError('Action registry mismatch')
    if Path('source/catalog111_generated.h').read_text(encoding='utf-8')!=header:raise ValueError('Action metadata mismatch')
    receipt=json.loads(Path('Dev111-action-report.json').read_text(encoding='utf-8-sig'))
    if receipt!=dict(stats,metadata_sha256=hashlib.sha256(header.encode()).hexdigest()):raise ValueError('Action report mismatch')
    print('PASS: Dev11.1 action metadata and registry verified')
if __name__=='__main__':
    try:verify()
    except (OSError,ValueError,KeyError) as e:sys.exit('FAIL: '+str(e))
