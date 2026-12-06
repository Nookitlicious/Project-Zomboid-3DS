#!/usr/bin/env python3
"""Local B41 metadata only. Never modifies world261, exports art, or distributes PC assets.
Build one indexed sidecar per original cell; resumable atomic writes.
"""
from pathlib import Path
import argparse, struct, zlib, re, os, math
from collections import defaultdict
import collision
from world_chunks25 import iter_cell

ROOT = Path(__file__).resolve().parent
GAME = Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid')
ENTRY = struct.Struct('<IIII')
META = struct.Struct('<III')
REC = struct.Struct('<BBBBB')  # kind, floor, x, y, capacity/action count
WATER, TAINT, GLASS_N, GLASS_W = 1, 2, 3, 4
MAXRAW = 2 * 1024 * 1024


def classify(name, props):
    p = {str(k).lower(): str(v).lower().strip() for k,v in props.items()}
    words = ' '.join(p.get(k,'') for k in ('customname','groupname','name','container','type','objecttype'))
    keys = {k for k,v in p.items() if v not in ('false','0','no')}
    out = []
    if keys & {'windown','windowfn','windowframen','unbreakablewindown','unbreakablewindownw'}:
        out.append((GLASS_N,0))
    if keys & {'windoww','windowfw','windowframew','unbreakablewindoww','unbreakablewindownw'}:
        out.append((GLASS_W,0))
    # An appliance with plumbing is not a drinkable fixture. Use original names,
    # including the Bath naming used by B41 tile properties.
    if re.search(r'washer|washing|dryer|laundry|dishwasher', words):
        return out
    if re.search(r'\b(sink|washbasin|basin|toilet|bath|bathtub|shower|water dispenser|water cooler)\b',words) or keys & {'waterpiped','waterpipedn','waterpipedw','wateramount'}:
        if re.search(r'\b(bath|bathtub)\b',words): units=100
        elif re.search(r'water dispenser|water cooler',words): units=50
        else: units=20
        try:
            v=float(p.get('wateramount',''))
            if math.isfinite(v) and v>0: units=int(v)
        except ValueError: pass
        out.append((WATER,max(1,min(255,units//10))))
    elif 'water' in keys and ('solidfloor' in keys or name.startswith(('blends_natural_','floors_'))):
        out.append((TAINT,0))
    return out


def decode_region(f, entry):
    off,n,raw,flag=entry
    if flag!=1: return None
    if off<1604 or not 0<n<=MAXRAW+4096 or not 36<=raw<=MAXRAW: raise ValueError('bad packed index')
    f.seek(off); data=zlib.decompress(f.read(n))
    if len(data)!=raw: raise ValueError('bad packed region size')
    lengths=struct.unpack_from('<9I',data);pos=36; parts=[]
    for l in lengths:
        if not l or pos+l>len(data): raise ValueError('bad packed component')
        parts.append(data[pos:pos+l]);pos+=l
    if pos!=len(data): raise ValueError('bad packed tail')
    return data,parts


def region_records(candidates, parts):
    rows=[l.split() for l in parts[0].splitlines()[1:]]
    drawable={(int(r[0]),int(r[1]),int(r[10])) for r in rows}
    g0=list(map(int,parts[1].split()[4:])); floor=parts[4].split(); n=int(floor[1]);
    grids=[g0]+[list(map(int,floor[2+n*5+i*2304:2+n*5+(i+1)*2304])) for i in range(3)]
    if any(len(g)!=2304 for g in grids): raise ValueError('bad grid')
    records={}
    for x,y,z,room,kind,value in candidates:
        if (x,y,z) not in drawable: continue
        g=grids[z];cell=y*48+x
        if kind in (GLASS_N,GLASS_W):
            bit,door=(1,8) if kind==GLASS_N else (2,16)
            if not g[cell]&bit or g[cell]&door: continue
        if kind==TAINT:
            if z!=0 or room>=0: continue
            # Include shore tiles only; retain solid-water collision.
            if not any(0<=a<30 and 0<=b<30 and not g[b*48+a]&4 for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))): continue
        k=(kind,z,x,y);records[k]=max(records.get(k,0),value)
    # Do not let outdoor water override a verified potable fixture on a tile.
    for kind,z,x,y in list(records):
        if kind==TAINT and (WATER,z,x,y) in records: del records[kind,z,x,y]
    if len(records)>8192: raise ValueError('metadata record cap')
    return b''.join(REC.pack(*k,v) for k,v in sorted(records.items()))


def make_cell(game, packed, target, cx, cy, defs):
    candidates=defaultdict(list)
    # Cache classification per sprite name rather than recomputing properties for every placement.
    classes={}
    for x,y,z,room,name in iter_cell(game,cx,cy):
        if name not in classes: classes[name]=classify(name,defs.get(name,{}))
        for kind,value in classes[name]: candidates[(x//30)*10+y//30].append((x%30,y%30,z,room,kind,value))
    temp=target.with_suffix('.tmp'); idx=[(0,0,0)]*100; total=0
    try:
        with packed.open('rb') as f,temp.open('wb') as o:
            if f.read(4)!=b'PZR1':raise ValueError('bad packed magic')
            entries=[ENTRY.unpack(f.read(16)) for _ in range(100)]
            o.write(b'PZM3'+bytes(100*META.size))
            for i,e in enumerate(entries):
                d=decode_region(f,e)
                if d is None:continue
                raw,parts=d; rec=region_records(candidates.get(i,()),parts)
                idx[i]=(o.tell(),len(rec),zlib.crc32(raw));o.write(rec);total+=len(rec)//REC.size
            o.seek(4);o.write(b''.join(META.pack(*e) for e in idx));o.flush();os.fsync(o.fileno())
        os.replace(temp,target)
    finally:
        if temp.exists():temp.unlink()
    return total


def run(game, world, out, radius, center, force):
    if not (world/'complete.json').is_file():raise SystemExit('Missing existing world261/complete.json')
    if center is None:
        x,y=map(int,(world/'start.txt').read_text().split()[:2]);center=(x//10,y//10)
    files=[]
    for p in (world/'cells').glob('*.pzr'):
        x,y=map(int,p.stem.split('_'))
        if radius is None or max(abs(x-center[0]),abs(y-center[1]))<=radius:files.append((x,y,p))
    if not files:raise SystemExit('No matching packed cells')
    defs,parsed=collision.read_definitions(game)
    if not parsed:raise SystemExit('Original Build 41 .tiles definitions not found')
    out.mkdir(parents=True,exist_ok=True); failures=[]
    for k,(x,y,p) in enumerate(sorted(files,key=lambda a:(max(abs(a[0]-center[0]),abs(a[1]-center[1])),a[0],a[1])),1):
        target=out/(p.stem+'.pzm')
        if target.exists() and not force:
            with target.open('rb') as f: valid=f.read(4)==b'PZM3' and target.stat().st_size>=1204
            if valid:continue
        try: print(f'{k}/{len(files)} {p.stem}: {make_cell(game,p,target,x,y,defs)} records',flush=True)
        except (OSError,ValueError,RuntimeError,struct.error,zlib.error) as e: failures.append((p.stem,str(e)));print(f'FAIL {p.stem}: {e}',flush=True)
    if failures:raise SystemExit(f'{len(failures)} cell(s) failed; valid sidecars retained; no world files modified')
    print(f'PASS: {len(files)} local metadata cells, original packed world untouched.')


def selftest():
    assert classify('a',{'CustomName':'Washing Machine','WaterPiped':''})==[]
    assert classify('a',{'CustomName':'Bath'})==[(WATER,10)]
    assert classify('a',{'WindowW':''})==[(GLASS_W,0)]
    assert classify('blends_natural_01',{'solidfloor':'','water':''})==[(TAINT,0)]
    assert classify('a',{'CustomName':'Sink','wateramount':'40'})==[(WATER,4)]
    print('PASS: explicit window orientation, washer exclusion, bath and water classification')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,default=GAME);p.add_argument('--world',type=Path,default=ROOT/'world261');p.add_argument('--out',type=Path,default=ROOT/'metadata263');p.add_argument('--radius',type=int,default=None,help='omit for whole world; use 0 for the starting original cell only');p.add_argument('--center',nargs=2,type=int);p.add_argument('--force',action='store_true');p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game,a.world,a.out,a.radius,a.center,a.force)
