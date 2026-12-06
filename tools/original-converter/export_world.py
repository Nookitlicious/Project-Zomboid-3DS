"""Build a bounded multi-level original map locally; no original assets distributed."""
from pathlib import Path
import argparse, tempfile, os
from collections import Counter
from PIL import Image
import export_assets as old
import collision
ROOT=Path(__file__).resolve().parent
SIDE=48
FLOOR=1
WALL=2
UPPER=4
OPENING=8

def visual_flags(name,props,layer):
    keys=collision.property_keys(props)
    if layer: return UPPER | visual_flags(name,props,0)
    if keys & {'windown','windoww','windowfn','windowfw','windowframen','windowframew','doorn','doorw','doorwalln','doorwallw'} or name.startswith(('fixtures_doors_','fixtures_windows_')): return WALL|OPENING
    if keys & {'walln','wallw','wallnw','wallntrans','wallwtrans','wallnwtrans','doorwalln','doorwallw','windown','windoww','windowfn','windowfw','windowframen','windowframew','doorn','doorw','cutn','cutw'} or name.startswith(('walls_','fencing_')):
        return WALL
    if 'solidfloor' in keys or name.startswith(('floors_','blends_street_','blends_natural_','blends_grassoverlays_','blends_grassoverlays')):
        return FLOOR
    return 0

def window_variants(name,props,defs):
    # Only use explicit source metadata offsets. Never guess unrelated sprites.
    lower={k.lower():v for k,v in props.items()}; keys=set(lower)
    if not keys & {'windown','windoww'}:return None,{}
    orient=1 if 'windoww' in keys else 0
    prefix,_,num=name.rpartition('_')
    if not num.isdigit():return orient,{}
    variants={}
    for state,aliases in ((1,('opentileoffset','openoffset')),(2,('smashedtileoffset',)),(3,('glassremovedoffset','glassremovedtileoffset'))):
        for key in aliases:
            try:offset=int(lower[key]);candidate=f'{prefix}_{int(num)+offset}'
            except (ValueError,KeyError):continue
            if offset and candidate in defs:variants[state]=candidate;break
    return orient,variants

def pack_region(tiles,sprites,defs,side,out,preview=True,allow_no_spawn=False):
    selected=[t for t in tiles if t[0]<side and t[1]<side]
    if not any(t[3]==0 for t in selected): raise ValueError('No ground layer')
    ground=[(x,y,n) for x,y,n,z,r in selected if z==0]
    doors={n:collision.door_flags(defs.get(n,{})) for x,y,n,z,r in selected}
    opens=old.open_door_candidates(defs,doors)
    win={n:window_variants(n,defs.get(n,{}),defs) for x,y,n in ground}
    needed={t[2] for t in selected}|{v for k,v in opens.items() if v in sprites}|{v for o,vs in win.values() for v in vs.values() if v in sprites}
    pages,coords=old.build_atlases({n:im for n,im in sprites.items() if n in needed})
    rows=[]; rooms=[-1]*(SIDE*SIDE); surfaces=[0]*(SIDE*SIDE)
    for x,y,n,z,room in selected:
        if z==0:
            rooms[y*SIDE+x]=room
            props={k.lower():str(v).lower() for k,v in defs.get(n,{}).items()}
            if visual_flags(n,defs.get(n,{}),0)&FLOOR:
                sound=props.get('footstepmaterial','')+' '+props.get('material','')+' '+props.get('customname','')
                if 'wood' in sound or 'wood' in n.lower():surfaces[y*SIDE+x]=2
                elif 'grass' in sound or n.startswith(('blends_natural_','blends_grassoverlays')):surfaces[y*SIDE+x]=1
                elif room>=0:surfaces[y*SIDE+x]=3
                else:surfaces[y*SIDE+x]=0
        if n not in coords: continue
        door=doors.get(n,0)
        flags=visual_flags(n,defs.get(n,{}),z)
        o,vs=win.get(n,(None,{})) if z==0 else (None,{})
        if o is not None and any(v in coords for v in vs.values()):
            present={state:v for state,v in vs.items() if v in coords};mask=15-sum(1<<state for state in present)
            rows.append((x,y,*coords[n],128+mask*2+o,z,flags))
            for state,v in present.items():rows.append((x,y,*coords[v],128+(1<<state)*2+o,z,flags))
        else:rows.append((x,y,*coords[n],door,z,flags))
        if door and opens.get(n) in coords: rows.append((x,y,*coords[opens[n]],door*4,z,flags))
    rows.sort(key=lambda r:(r[10],0 if r[11]&FLOOR else 1,r[0]+r[1],r[0]))
    if not 0<len(rows)<=20000:raise ValueError('Map placement limit')
    groundrows=[r for r in rows if r[10]==0]
    grid=collision.write_collision(ROOT,out,ground,groundrows,(defs,1),side=SIDE,spawn_center=12,allow_no_spawn=allow_no_spawn)
    if not os.environ.get("PZ_ALLOW_NO_DOORS") and not any(v&(collision.DOOR_N|collision.DOOR_W) for v in grid):raise ValueError('No original doors')
    for i,p in enumerate(pages): p.save(out/f'atlas_{i}.png',compress_level=1)
    (out/'map.txt').write_text(f'PZ3D4 {len(pages)} {len(rows)}\n'+''.join(' '.join(map(str,r))+'\n' for r in rows),encoding='ascii')
    (out/'rooms.txt').write_text(f'PZROOM1 {SIDE} {side}\n'+' '.join(map(str,rooms))+'\n',encoding='ascii')
    (out/'surfaces.txt').write_text(f'PZSURF1 {SIDE}\n'+' '.join(map(str,surfaces))+'\n',encoding='ascii')
    print('Original opening placements:',sum(bool(r[11]&OPENING) for r in rows));print('Original door open variants:',{k:v for k,v in opens.items() if v in coords});print('Original window variant placements:',sum(r[9]>=128 and not ((r[9]-128)//2&1) for r in rows))
    print('Region',side,'x',side,'ground/upper placements:',dict(Counter(r[10] for r in rows)), 'map atlas GPU MiB (RGBA4):',len(pages)/2,'rooms:',len({r for r in rooms if r>=0}),'missing unique sprites:',len(needed-sprites.keys()))
    if not preview:return rows
    # Show exact exported scenery (not a mock-up) around the original spawn.
    preview=Image.new('RGBA',(800,620),(30,30,30,255));sx,sy=map(int,(out/'collision.txt').read_text().splitlines()[0].split()[2:4]);cx=(sx-sy)*32;cy=(sx+sy)*16
    for r in rows:
        x,y,p,u,v,w,h,dx,dy,door,z,flags=r
        if 32<=door<128 or door>=128 and not ((door-128)//2&1):continue
        xx=400+(x-y)*32-cx+dx;yy=400+(x+y)*16-cy+dy-z*96
        if xx+w<=0 or yy+h<=0 or xx>=800 or yy>=620:continue
        preview.alpha_composite(pages[p].crop((u,v,u+w,v+h)),(xx,yy))
    preview.convert('RGB').save(out/'world-preview.png')
    return rows

def run(game):
    tiles=old.map_tiles(game,side=SIDE,all_layers=True)
    defs,_=collision.read_definitions(game)
    doors={t[2]:collision.door_flags(defs.get(t[2],{})) for t in tiles}
    names={t[2] for t in tiles};names.update(old.open_door_candidates(defs,doors).values());names.update(v for n in list(names) for v in window_variants(n,defs.get(n,{}),defs)[1].values())
    sprites=old.extract(game,names)
    old.LIMIT=9
    for side in (48,40,32,24):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            stage=Path(tmp)
            try: rows=pack_region(tiles,sprites,defs,side,stage)
            except old.AtlasLimit as e: print(side,'x',side,e);continue
            if not any(r[10]>0 for r in rows):print('WARNING: no drawable upper layer in region')
            dest=ROOT/'assets';dest.mkdir(exist_ok=True)
            for f in dest.glob('atlas_*.png'):f.unlink()
            for f in stage.iterdir():f.replace(dest/f.name)
            print('PASS: world export; original installation unchanged');return
    raise ValueError('No region fits 4.5 MiB map atlas budget; previous assets unchanged')

def selftest():
    old.LIMIT=9
    sprites={n:Image.new('RGBA',(64,64),(100,40,20,255)) for n in ('floor','wall','door','roof')}
    tiles=[(x,y,'floor',0,1 if x==25 else -1) for x in range(48) for y in range(48)]+[(25,2,'wall',0,1),(25,3,'door',0,1),(25,2,'roof',1,-1)]
    defs={'floor':{'solidfloor':''},'wall':{'wallW':''},'door':{'doorW':''},'roof':{}}
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);r=pack_region(tiles,sprites,defs,48,p)
        assert r[0][11]==FLOOR and r[-1][10]==1 and r[-1][11]==UPPER;assert any(row[11]&OPENING for row in r)
        g=list(map(int,(p/'collision.txt').read_text().split()[4:]));assert len(g)==2304 and g[3*48+25]==16 and g[2*48+25]==2
        assert (p/'rooms.txt').read_text().split()[3+2*48+25]=='1'
        assert len(r)==2307 and (p/'world-preview.png').is_file()
    print('PASS: expanded collision, layer ordering, room metadata, door preservation and preview')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));ap.add_argument('--self-test',action='store_true');a=ap.parse_args();selftest() if a.self_test else run(a.game)
