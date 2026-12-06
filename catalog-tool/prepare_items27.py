#!/usr/bin/env python3
"""Prepare the supplemental item coverage from the matching local Build 41 files."""
import argparse, datetime, hashlib, json, shutil, sys
from pathlib import Path
from prepare_dev12 import prepare,verify,registry
from prepare_dev11 import atomic
from item27 import make
FILES=('source/catalog27_generated.h','Dev27-item-coverage.csv','Dev27-item-coverage.json')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def verify27():
    verify();_,d=registry();r=json.loads(Path(FILES[2]).read_text())
    if r['registry_sha256']!=d or r['schema']!=1 or r['files']!={p:sha(p) for p in FILES[:2]} or r['metadata_receipt_sha256']!=sha('Dev12-metadata-report.json'):raise ValueError('Expansion 2.7 item coverage receipt mismatch; rerun local preparation')
    print('PASS: non-vehicle item coverage bound to exact original registry and current metadata')
def run(game,sd):
    prepare(game,sd);report,d=registry();metadata={k:Path(p).read_text() for k,p in {'base':'source/catalog11_generated.h','actions':'source/catalog111_generated.h','packs':'source/catalog112_generated.h','equipment':'source/catalog12_generated.h'}.items()}
    h,c,r=make(report,game,metadata)
    if not r['original_distribution_items']:raise ValueError('No literal original distribution items recovered; inspect local Build41 Lua files')
    # atomic writes normalize newlines, including CSV.
    c=c.replace('\r\n','\n');payload={FILES[0]:h,FILES[1]:c};r['files']={k:hashlib.sha256(v.encode()).hexdigest() for k,v in payload.items()};r['metadata_receipt_sha256']=sha('Dev12-metadata-report.json');payload[FILES[2]]=json.dumps(r,indent=2)+'\n'
    backup=Path('backup-items-before27-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir()
    for p in payload:
        if Path(p).exists():q=backup/p;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
    changed=[]
    try:
        for p,v in payload.items():atomic(Path(p),v);changed.append(p)
        verify27()
    except BaseException:
        for p in changed:
            q=backup/p
            if q.exists():shutil.copy2(q,p)
            else:Path(p).unlink(missing_ok=True)
        raise
    print(json.dumps({k:r[k] for k in ('definitions','eligible_nonvehicle','original_distribution_items','rare_fallback_items','excluded_counts','coverage')},indent=2));print('Coverage: Dev27-item-coverage.csv and Dev27-item-coverage.json');print('SD and existing item IDs unchanged. Supplemental backup:',backup)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--sd',type=Path);p.add_argument('--verify',action='store_true');a=p.parse_args()
    try:
        if a.verify:verify27()
        elif a.game and a.sd:run(a.game.resolve(),a.sd.resolve())
        else:p.error('--game and --sd required')
    except (ValueError,OSError,KeyError) as e:sys.exit('FAIL: '+str(e))
