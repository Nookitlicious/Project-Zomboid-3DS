"""Extract traversable original ground-floor window/fence edges; no game assets bundled."""
from pathlib import Path
import argparse
import collision
from export_assets import map_tiles
ROOT=Path(__file__).resolve().parent
GAME=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid')
SIDE=48

def extract_edges(tiles,defs,grid,report=None,region=SIDE):
    candidates={}; blockers=set(); details={}; barriers=set()
    for x,y,name in tiles:
        if not (0<=x<region and 0<=y<region):continue
        props=defs.get(name,{})
        keys=collision.property_keys(props)
        # WindowN and windowN are both used by the original engine. A zero
        # sprite offset is not a false flag; retain property presence here.
        present={k.lower() for k,v in props.items() if str(v).lower()!='false'}
        for o,axis,wall,door in ((0,'n',1,8),(1,'w',2,16)):
            eid=(y*SIDE+x)*2+o
            win=bool(present & {'window'+axis,'windowf'+axis,'windowframe'+axis})
            fence='hoppable'+axis in present
            if present & {'unbreakablewindow'+axis,'unbreakablewindownw','door'+axis,'doorwall'+axis,'doorfr'+axis}:
                blockers.add(eid);continue
            if win or fence:
                candidates[eid]=max(candidates.get(eid,0),2 if win else 1)
                details.setdefault(eid,[]).append((name,props))
            elif keys & {'wall'+axis,'wallnw'} and not keys & {'wall'+axis+'trans','wallnwtrans','cut'+axis} and 'window' not in name.lower():
                # A plain opaque wall is distinct from a collide/cut frame.
                barriers.add(eid)
    edges=[]
    for eid,kind in sorted(candidates.items()):
        i,o=divmod(eid,2);x,y=i%SIDE,i//SIDE;reason='accepted'
        if eid in blockers:reason='door or unbreakable'
        elif (o and x==0) or (not o and y==0):reason='map boundary'
        else:
            j=i-(1 if o else SIDE);wall,door=(2,16) if o else (1,8)
            if grid[i]&4 or grid[j]&4:reason='solid endpoint'
            elif grid[i]&door:reason='door collision'
            elif eid in barriers and kind==1:reason='opaque wall at fence'
            elif not grid[i]&wall:reason='missing edge collision'
        if reason=='accepted':edges.append((eid,1 if kind==2 else 2))
        if report is not None:report.append(f'{x},{y} {"W" if o else "N"} {"window" if kind==2 else "fence"}: {reason} {details[eid]!r}')
    return edges

def run(game):
    out=ROOT/'assets';tokens=(out/'collision.txt').read_text().split()
    if tokens[0]!='PZCOL2' or len(tokens)!=4+SIDE*SIDE:raise ValueError('Need existing 48x48 collision export')
    grid=list(map(int,tokens[4:]));defs,parsed=collision.read_definitions(game)
    if not parsed:raise ValueError('No original tile definitions parsed')
    region=int((out/'rooms.txt').read_text().split()[2]);report=[]
    tiles=map_tiles(game,side=region)
    edges=extract_edges(tiles,defs,grid,report,region)
    (ROOT/'window-diagnostics.txt').write_text('\n'.join(report)+'\n\nOriginal window/fence sprite properties in region:\n'+'\n'.join(f'{n}: {defs.get(n,{})!r}' for n in sorted({n for x,y,n in tiles if any(k in n.lower() for k in ('window','fenc'))})),encoding='utf-8')
    temp=out/'interactions.tmp';temp.write_text('PZEDGE1 '+str(len(edges))+'\n'+''.join(f'{i} {k}\n' for i,k in edges),encoding='ascii');temp.replace(out/'interactions.txt')
    print('Original usable window edges:',sum(k==1 for i,k in edges),'fence edges:',sum(k==2 for i,k in edges))
    if not any(k==1 for i,k in edges):print('WARNING: no usable windows; send window-diagnostics.txt before testing')

def selftest():
    g=[0]*(SIDE*SIDE);i=5*SIDE+5;j=8*SIDE+8;g[i]=1;g[j]=2
    defs={'win':{'WindowN':'','HoppableN':''},'fence':{'HoppableW':''},'wall':{'WallN':''},'bar':{'UnbreakableWindowN':''}}
    t=[(5,5,'win'),(8,8,'fence')];assert extract_edges(t,defs,g)==[(i*2,1),(j*2+1,2)]
    assert extract_edges(t+[(5,5,'wall')],defs,g)==[(i*2,1),(j*2+1,2)]
    defs['win0']={'WindowN':'0'};assert extract_edges([(5,5,'win0')],defs,g)==[(i*2,1)]
    assert extract_edges(t+[(5,5,'bar')],defs,g)==[(j*2+1,2)]
    g[i-SIDE]=4;assert extract_edges(t,defs,g)==[(j*2+1,2)]
    print('PASS: original window and fence classification; solid, wall and unbreakable exclusion')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=GAME);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game)
