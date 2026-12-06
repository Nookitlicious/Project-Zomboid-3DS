#!/usr/bin/env python3
"""Refresh supported Build 41 behaviors, keeping existing registry, icons and saves.
Run in the existing Dev11.2+ source directory. Never writes to SD or Steam.
"""
import argparse, datetime, hashlib, json, shutil, sys
from pathlib import Path
from build_registry import generate
from export_build41 import export
from prepare_dev11 import make, atomic, check_sd
from prepare_dev111 import make as actions
from prepare_dev112 import make as backpacks
from equipment12 import make as equipment

FILES=('source/catalog11_generated.h','Dev11-item-report.json','source/catalog111_generated.h','Dev111-action-report.json','source/catalog12_generated.h','Dev12-metadata-report.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(obj):return json.dumps(obj,indent=2)+'\n'
def registry():
    report=json.loads(Path('Build41-items.json').read_text(encoding='utf-8-sig'))
    if any('ItemType' in e['properties'] for e in report['items']):raise ValueError('Build42 item data rejected')
    h,d,_,_=generate(report)
    if Path('source/catalog109_generated.h').read_text(encoding='utf-8')!=h or Path('source/catalog109_generated.sha256').read_text().strip()!=d:raise ValueError('Current registry mismatch. No IDs changed.')
    return report,d

def verify():
    report,d=registry();r=json.loads(Path(FILES[-1]).read_text())
    if r['registry_sha256']!=d or r['schema']!=1 or r.get('base',{}).get('recipe_parser')!=3 or r['files']!={name:sha(Path(name).read_bytes()) for name in FILES[:-1]}:raise ValueError('Dev12 metadata receipt mismatch')
    a,stats=actions(report);e,es=equipment(report)
    if Path(FILES[4]).read_text()!=e or r['equipment']!=es:raise ValueError('Equipment metadata mismatch')
    if Path(FILES[2]).read_text()!=a or json.loads(Path(FILES[3]).read_text())!=dict(stats,metadata_sha256=sha(a.encode())):raise ValueError('Action metadata mismatch')
    print('PASS: Dev12 metadata matches unchanged Build41 registry')

def prepare(game,sd):
    report,d=registry();check_sd(sd/'3ds/zomboid3ds-dev10-gameplay',d)
    if not (game/'media/scripts/items.txt').is_file() or (game/'media/scripts/generated/items').is_dir():raise ValueError('Use genuine Build41 install')
    fresh=export(game);fresh['build41_user_confirmed']=True
    if generate(fresh)[1]!=d or fresh['items']!=report['items']:raise ValueError('Local Build41 scripts/art references differ from original registry export; no files changed')
    h,dd,m,stats=make(report,game);a,act=actions(report);b,bs=backpacks(report);e,es=equipment(report)
    if dd!=d or act['registry_sha256']!=d or Path('source/catalog112_generated.h').read_text()!=b or json.loads(Path('Dev112-action-report.json').read_text())!=bs:raise ValueError('Backpack or registry mismatch; no files changed')
    if not stats['supported_simple_recipes'] or not any(stats['original_loot_pool_counts']):
        print('WARNING: no supported recipes or original loot lists for one or more importers; inspect diagnostic counts below.')
    payload={FILES[0]:m,FILES[1]:dump(dict(stats,metadata_sha256=sha(m.encode()))),FILES[2]:a,FILES[3]:dump(dict(act,metadata_sha256=sha(a.encode()))),FILES[4]:e}
    # All files generated and validated before touching private headers.
    result={'schema':1,'registry_sha256':d,'base':stats,'actions':act,'backpacks':bs['backpacks'],'equipment':es,'files':{k:sha(v.encode()) for k,v in payload.items()}}
    payload[FILES[-1]]=dump(result)
    backup=Path('backup-metadata-before-dev12-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir()
    for name in payload:
        p=Path(name)
        if p.exists():
            q=backup/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
    written=[]
    try:
        for name,data in payload.items():atomic(Path(name),data);written.append(name)
        verify()
    except BaseException:
        for name in reversed(written):
            q=backup/name
            if q.exists():shutil.copy2(q,Path(name))
            else:Path(name).unlink(missing_ok=True)
        raise
    print(dump(result));print('Private metadata backup:',backup.resolve());print('PASS: item IDs, existing icons, saves, world and SD unchanged')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--sd',type=Path);p.add_argument('--verify',action='store_true');a=p.parse_args()
    try:
        if a.verify:verify()
        elif a.game and a.sd:prepare(a.game.resolve(),a.sd.resolve())
        else:p.error('--game and --sd required for preparation')
    except (ValueError,KeyError,OSError) as e:sys.exit('FAIL: '+str(e))
