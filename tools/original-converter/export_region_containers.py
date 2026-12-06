"""Export visible original furniture for every supported storey."""
import argparse
from pathlib import Path
from export_assets import map_tiles
import collision
ROOT=Path(__file__).resolve().parent

def category(props):
    k=next((str(v).lower() for a,v in props.items() if a.lower()=='container'),'')
    if k in ('fridge','freezer'):return 1
    if k in ('medicine','medical','bathroomcabinet','medcabinet'):return 2
    if k in ('wardrobe','dresser','clothingrack'):return 3
    if k in ('counter','cupboard','cabinet'):return 4
    if k in ('crate','toolcabinet','toolbox','metal_shelves','metal_shelf','garage'):return 5
    if k in ('shelves','shelf','bookshelf','displaycase','grocerstand'):return 6
    return 0

def records(tiles,defs,coords):
    # Retain unique physical container coordinates; prefer its first specific type.
    seen={}
    for x,y,n,z,r in tiles:
        if (x,y,z) in coords and (k:=category(defs.get(n,{}))):seen.setdefault((x,y,z),k)
    # Interleave storeys rather than discard upper floor records when ground is dense.
    layers=[sorted((x,y,k,z) for (x,y,zz),k in seen.items() if zz==z) for z in range(4)]
    return [layer[i] for i in range(max(map(len,layers),default=0)) for layer in layers if i<len(layer)][:256]

def run(game):
    out=ROOT/'assets';side=int((out/'rooms.txt').read_text().split()[2]);defs,_=collision.read_definitions(game)
    coords={(int(r[0]),int(r[1]),int(r[10])) for l in (out/'map.txt').read_text().splitlines()[1:] if (r:=l.split())}
    furniture=records(map_tiles(game,side=side,all_layers=True),defs,coords)
    (out/'containers.txt').write_text('PZFURN2 '+str(len(furniture))+'\n'+''.join(' '.join(map(str,f))+'\n' for f in furniture),encoding='ascii')
    print('Original region furniture by floor:',[sum(v[3]==z for v in furniture) for z in range(4)])

def selftest():
    t=[(5,5,'f',0,0),(5,5,'f',1,1),(5,5,'f',1,1),(7,6,'c',1,1),(3,3,'f',2,1)]
    assert records(t,{'f':{'container':'fridge'},'c':{'container':'crate'}},{(5,5,0),(5,5,1),(7,6,1)})==[(5,5,1,0),(5,5,1,1),(7,6,5,1)]
    print('PASS: floor-specific furniture, deduplication and original metadata')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game)
