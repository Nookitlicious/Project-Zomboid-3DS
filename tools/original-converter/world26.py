"""Export original B41 cells to playable 30x30 pages; no proprietary data bundled.
One original cell decoded at a time; sprite extraction per cell; atlas blobs deduplicated.
Resumable. Only verified pages are published. Full export reports all gaps.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, tempfile, contextlib, io, subprocess
from collections import defaultdict
import export_assets as art, export_world as world, export_floors as floors
import export_interactions as edges, export_fixtures as fixtures, export_region_containers as containers
import collision
from world_chunks25 import iter_cell
from index_world24 import enumerate_cells
ROOT=Path(__file__).resolve().parent
SIZE=30

def buckets(rows,cx,cy):
    result=defaultdict(list)
    for x,y,z,r,n in rows:result[cx*10+x//SIZE,cy*10+y//SIZE].append((x%SIZE,y%SIZE,n,z,r))
    return result

def write_records(path,magic,rows,tail=''):
    path.write_text(magic+' '+str(len(rows))+'\n'+''.join(' '.join(map(str,row))+'\n' for row in rows)+tail,encoding='ascii')

def build_page(tiles,sprites,defs,out,key,icons,allow_no_spawn=False):
    dest=out/'regions'/('%d_%d'%key); blob=out/'atlas';blob.mkdir(parents=True,exist_ok=True);dest.parent.mkdir(parents=True,exist_ok=True)
    if (dest/'ready.txt').is_file():return 'reused'
    with tempfile.TemporaryDirectory(dir=out,prefix='page-') as temp:
        p=Path(temp);art.LIMIT=9; os.environ['PZ_ALLOW_NO_DOORS']='1'
        # pack_region is the existing real renderer format, not PZC1 diagnostic records.
        with contextlib.redirect_stdout(io.StringIO()): rows=world.pack_region(tiles,sprites,defs,SIZE,p,preview=False,allow_no_spawn=allow_no_spawn)
        grid=list(map(int,(p/'collision.txt').read_text().split()[4:]));drawable={(r[0],r[1],r[10]) for r in rows}
        levels,rooms,links,_=floors.floor_data(tiles,defs,grid,SIZE,drawable)
        write_records(p/'floors.txt','PZFLOOR1',links,''.join(' '.join(map(str,g))+'\n' for g in levels[1:]+rooms[1:]))
        write_records(p/'interactions.txt','PZEDGE1',edges.extract_edges([(x,y,n) for x,y,n,z,r in tiles if z==0],defs,grid,region=SIZE))
        write_records(p/'containers.txt','PZFURN2',containers.records(tiles,defs,drawable))
        write_records(p/'fixtures.txt','PZFIX1',fixtures.records(tiles,defs,drawable),' '.join(map(str,icons))+'\n')
        names=[]
        for atlas in sorted(p.glob('atlas_*.png'),key=lambda f:int(f.stem.split('_')[-1])):
            name=hashlib.sha256(atlas.read_bytes()).hexdigest()[:32]; target=blob/(name+'.png')
            if not target.exists():shutil.copyfile(atlas,target)
            names.append(name);atlas.unlink()
        (p/'atlas.txt').write_text('\n'.join(names)+'\n',encoding='ascii');(p/'world-preview.png').unlink(missing_ok=True)
        (p/'ready.txt').write_text('PZREG26\n',encoding='ascii')
        if dest.exists():raise ValueError('Incomplete existing page: '+str(dest))
        p.rename(dest)
    return 'built'

def cached_sprites(game,names,cache,missing):
    from PIL import Image
    cache.mkdir(parents=True,exist_ok=True); sprites={}; needed=set()
    for n in names:
        p=cache/(hashlib.sha256(n.encode()).hexdigest()+'.png')
        if p.exists():
            with Image.open(p) as im:sprites[n]=im.convert('RGBA')
        elif n not in missing:needed.add(n)
    if needed:
        try:found=art.extract(game,needed)
        except ValueError as e:
            if str(e)!='No sprites extracted':raise
            found={}
        for n,im in found.items():im.save(cache/(hashlib.sha256(n.encode()).hexdigest()+'.png'),compress_level=1)
        missing.update(needed-found.keys());sprites.update(found)
    return sprites

def run(game,out,origin,radius=None):
    out.mkdir(parents=True,exist_ok=True);cells=enumerate_cells(game/'media/maps/Muldraugh, KY');a,b,x,y=origin
    if (a,b) not in cells:raise ValueError('Origin map cell absent')
    if radius is not None:cells=[(cx,cy) for cx,cy in cells if max(abs(cx-a),abs(cy-b))<=radius]
    marker=out/'format.txt';version='PZREG26 B41 30 4\n'
    if marker.exists() and marker.read_text()!=version:raise ValueError('Incompatible existing output')
    marker.write_text(version);(out/'complete.json').unlink(missing_ok=True)
    defs,_=collision.read_definitions(game); icons=[0]*5
    if (ROOT/'assets/fixtures.txt').exists():icons=list(map(int,(ROOT/'assets/fixtures.txt').read_text().splitlines()[-1].split()))
    failures=[];built=0;empty=0; reused=0; missing=set()
    for cx,cy in cells:
        try:
            tiles=buckets(iter_cell(game,cx,cy),cx,cy)
            todo={k:v for k,v in tiles.items() if not (out/'regions'/('%d_%d'%k)/'ready.txt').is_file()}
            reused+=len(tiles)-len(todo)
            names={t[2] for r in todo.values() for t in r}; doors={n:collision.door_flags(defs.get(n,{})) for n in names};names.update(art.open_door_candidates(defs,doors).values());names.update(v for n in list(names) for v in world.window_variants(n,defs.get(n,{}),defs)[1].values())
            sprites=cached_sprites(game,names,out/"sprite-cache",missing) if names else {}
            for k,v in todo.items():
                if not any(t[3]==0 for t in v):empty+=1;continue
                try:
                    build_page(v,sprites,defs,out,k,icons);built+=1
                except (ValueError,OSError) as e:failures.append([*k,str(e)])
            print(f'Cell {cx},{cy}: built {built}, reused {reused}, failures {len(failures)}',flush=True)
        except (ValueError,OSError,RuntimeError) as e:failures.append([cx,cy,'cell: '+str(e)])
        (out/'failures.json').write_text(json.dumps(failures,indent=2))
    start=(a*10+x//SIZE,b*10+y//SIZE); ready=sorted(p.parent.name for p in (out/'regions').glob('*/ready.txt'))
    if ('%d_%d'%start) not in ready:raise ValueError('Starting page unavailable; see failures.json')
    (out/'start.txt').write_text('%d %d\n'%start,encoding='ascii')
    meta={'format':'PZREG26','pages':len(ready),'cells_requested':len(cells),'failed':len(failures),'empty':empty,'full_requested':radius is None,'missing_sprite_names':len(missing)}
    (out/'missing-sprites.txt').write_text('\n'.join(sorted(missing)),encoding='utf-8');(out/'complete.json').write_text(json.dumps(meta,indent=2));print(meta)
    if failures:print('WARNING: some original regions could not be exported; see failures.json. Missing regions are blocked in game.')

def selftest():
    from PIL import Image
    rows=[(x,y,0,-1,'floor') for x in range(60) for y in range(30)];b=buckets(rows,44,6);assert set(b)=={(440,60),(441,60)}
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);sprites={'floor':Image.new('RGBA',(64,32),(100,100,100,255))};defs={'floor':{'solidfloor':''}}
        for k,v in b.items():assert build_page(v,sprites,defs,p,k,[0]*5)=='built'
        assert len(list((p/'atlas').glob('*.png')))==1
        r=p/'regions/440_60';assert (r/'rooms.txt').read_text().split()[:3]==['PZROOM1','48','30'];g=list(map(int,(r/'collision.txt').read_text().split()[4:]));assert g[29]==0 and g[30]&4
        assert build_page(b[440,60],sprites,defs,p,(440,60),[0]*5)=='reused'
    print('PASS: original coordinate partition, native map pages, bounded padding, atlas dedup and resume')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--out',type=Path,default=ROOT/'world26');p.add_argument('--radius',type=int);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game,a.out,tuple(map(int,(ROOT/'region-origin.txt').read_text().split(','))),a.radius)
