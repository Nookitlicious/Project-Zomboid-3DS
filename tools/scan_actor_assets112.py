#!/usr/bin/env python3
"""Inventory local original actor sources; this does not render models or modify assets."""
import argparse,json
from pathlib import Path
from collections import Counter
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('Dev112-actor-assets.json'));a=p.parse_args();media=a.game.resolve()/'media';scripts=media/'scripts'
if not (scripts/'items.txt').is_file() or (scripts/'generated/items').is_dir():raise SystemExit('FAIL: expected actual Build 41 script layout')
roots=('models_X','anims_X','AnimSets','clothing','textures','texturepacks','scripts')
report={}
for name in roots:
    folder=media/name;files=sorted(x for x in folder.rglob('*') if x.is_file()) if folder.is_dir() else []
    report[name]={'present':folder.is_dir(),'count':len(files),'extensions':dict(Counter(x.suffix.lower() for x in files)),'files':[x.relative_to(media).as_posix() for x in files]}
if not report['models_X']['count']:print('WARNING: models_X not found or empty; actual actor source locations need investigation')
out=a.output.resolve();game=a.game.resolve()
if out==game or game in out.parents:raise SystemExit('FAIL: report must be outside Steam installation')
if out.exists() and not out.is_file():raise SystemExit('FAIL: output is not a file')
out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix(out.suffix+'.tmp');tmp.write_text(json.dumps({'schema':1,'note':'File inventory only. No textures, animation data or model bytes extracted or rendered.','roots':report},indent=2)+'\n',encoding='utf-8');tmp.replace(out)
print(json.dumps({k:{x:v[x] for x in ('present','count','extensions')} for k,v in report.items()},indent=2));print('Asset inventory:',out)
