#!/usr/bin/env python3
"""Prepare original back-worn container metadata without changing registry IDs."""
import argparse,json,hashlib
from pathlib import Path
from build_registry import generate,number,cf
from prepare_dev11 import atomic,truth

def make(report):
    _,digest,rows,_=generate(report)
    if not any(e['type'].lower()!='unspecified' for e in report['items']) or any('ItemType' in e['properties'] for e in report['items']):raise ValueError('Build 42 item definitions detected; use genuine Build 41 conversion')
    entries={e['key']:e for e in report['items']}; packs=[]
    for i,r in enumerate(rows):
        e=entries[r[0]]; p=e['properties']
        if not r[5] or e['type'].lower()!='container' or p.get('CanBeEquipped','').lower()!='back' or any(truth(p,k) for k in ('Obsolete','Hidden','OnUse','OnCreate')):continue
        cap=number(p,'Capacity'); red=number(p,'WeightReduction')
        if cap is not None and red is not None and 0<cap<=100 and 0<=red<=100:packs.append((i+50,cap,red))
    text='/* Locally generated Build 41 backpack metadata. */\n#define CAT112_COUNT %d\n#define CAT112_PACK_N %d\nstatic const unsigned char cat112_hash[32]={%s};\nstatic const Cat112Pack cat112_packs[CAT112_PACK_N?CAT112_PACK_N:1]={%s};\n'%(len(rows),len(packs),','.join(map(str,bytes.fromhex(digest))),','.join('{%d,%s,%s}'%(i,cf(c),cf(r)) for i,c,r in packs) or '{0}')
    return text,dict(registry_sha256=digest,backpacks=len(packs),metadata_sha256=hashlib.sha256(text.encode()).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true');a=p.parse_args();report=json.loads(Path('Build41-items.json').read_text(encoding='utf-8-sig'));h,d,_,_=generate(report)
    if Path('source/catalog109_generated.h').read_text()!=h or Path('source/catalog109_generated.sha256').read_text().strip()!=d:raise ValueError('Existing registry mismatch')
    text,stats=make(report);out=Path('source/catalog112_generated.h');receipt=Path('Dev112-action-report.json')
    if a.verify:
        if out.read_text()!=text or json.loads(receipt.read_text())!=stats:raise ValueError('Dev11.2 metadata mismatch')
        print('PASS: Dev11.2 backpack metadata verified')
    else:
        atomic(out,text);atomic(receipt,json.dumps(stats,indent=2)+'\n');print(json.dumps(stats,indent=2))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as e:raise SystemExit('FAIL: '+str(e))
