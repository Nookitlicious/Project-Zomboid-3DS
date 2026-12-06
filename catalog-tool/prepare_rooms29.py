#!/usr/bin/env python3
"""Build private, original list-weighted room profiles; no map/asset rebuild."""
import argparse, collections, csv, datetime, hashlib, json, math, re, shutil, sys
from pathlib import Path
from prepare_dev12 import registry
from prepare_items27 import verify27
from build_registry import generate
from item27 import distribution_lists,category
from prepare_dev11 import atomic
HEADER=Path('source/catalog29_generated.h');REPORT=Path('Dev29-room-loot-report.json')
def profile(name):
    n=re.sub('[^a-z]','',name.lower())
    # Medical, police, military, shops etc cannot be reliably identified from
    # furniture alone. Leave these to existing pools, rather than mislabel rooms.
    if any(s in n for s in ('medical','clinic','hospital','police','military','gunstore','gunshop','store','school','restaurant','mechanic','warehouse')):return 0
    if any(s in n for s in ('kitchen','fridge','freezer','pantry')):return 1
    if any(s in n for s in ('wardrobe','bedroom','dresser')):return 2
    if 'bathroom' in n:return 3
    if any(s in n for s in ('garage','carpentry','metalwork','crate','tool')):return 4
    return 0

def build(report,game,allowed):
    _,digest,rows,_=generate(report);ids={r[0]:i+50 for i,r in enumerate(rows) if r[5] and r[0] in allowed};entries={e['key']:e for e in report['items']};pools=[collections.Counter() for _ in range(30)];lists=collections.defaultdict(set)
    for name,values in distribution_lists(game):
        p=profile(name)
        if not p:continue
        for key,w in values:
            key=key if '.' in key else 'Base.'+key
            if key not in ids:continue
            k=category(name,entries[key]);weight=max(1,round(w*1000));pools[p*6+k][ids[key]]+=weight;lists[p].add(name)
            # Generic shelves in rooms use the room's original lists as well.
            if k!=5:pools[p*6+5][ids[key]]+=weight
    flat=[];start=[];length=[]
    for pool in pools:
        start.append(len(flat));length.append(len(pool));total=0;scale=max(1,math.ceil(sum(pool.values())/0x7fff0000))
        for k,w in sorted(pool.items()):total+=max(1,w//scale);flat.append((k,total))
    a=lambda x:','.join(map(str,x)) or '0'
    h='/* Generated from owned Build41 lists; exact registry binding. */\n'+f'#define CAT29_COUNT {len(rows)}\nstatic const unsigned char cat29_hash[32]={{{a(bytes.fromhex(digest))}}};\nstatic const Cat11Loot cat29_pool[{max(1,len(flat))}]={{{",".join("{%d,%du}"%v for v in flat) or "{0,0}"}}};\nstatic const uint32_t cat29_start[ROOM29_COUNT*6]={{{a(start)}}},cat29_len[ROOM29_COUNT*6]={{{a(length)}}};\n'
    r={'schema':1,'registry_sha256':digest,'profiles':{['none','kitchen','bedroom','bathroom','workshop'][i]:sorted(lists[i]) for i in range(1,5)},'weighted_entries_by_profile_and_fixture':[length[i:i+6] for i in range(0,30,6)],'note':'Room-use inference from packed furniture and walls, not authoritative vanilla building names. Generic and rare fallback pools remain available.'};return h,r

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    verify27();_,digest=registry();r=json.loads(REPORT.read_text());assert r['registry_sha256']==digest and r['header_sha256']==sha(HEADER) and r['item_receipt_sha256']==sha('Dev27-item-coverage.json'),'Room loot receipt mismatch';print('PASS: room profile metadata verified')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--verify',action='store_true');a=p.parse_args()
    try:
        if a.verify:verify();return
        if not a.game:p.error('--game required')
        verify27();r,d=registry();allowed={x['original_key'] for x in csv.DictReader(Path('Dev27-item-coverage.csv').open(encoding='utf-8')) if not x['exclusion']};h,r=build(r,a.game,allowed);r['header_sha256']=hashlib.sha256(h.encode()).hexdigest();r['item_receipt_sha256']=sha('Dev27-item-coverage.json');b=Path('backup-room29-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));b.mkdir()
        for f in (HEADER,REPORT):
            if f.exists():shutil.copy2(f,b/f.name)
        atomic(HEADER,h);atomic(REPORT,json.dumps(r,indent=2)+'\n');verify();print(json.dumps(r,indent=2))
    except (OSError,ValueError,KeyError,AssertionError) as e:sys.exit('FAIL: '+str(e))
if __name__=='__main__':main()
