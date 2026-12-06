"""Conservative multi-floor navigation. Only complete original stair runs ending
on a known indoor upper floor are linked. No guessed roof walkability."""
from pathlib import Path
import argparse
import collision
from export_assets import map_tiles
ROOT=Path(__file__).resolve().parent
SIDE=48

def floor_data(tiles,defs,ground,region,drawable):
    layers=[list(ground)]+[[4]*(SIDE*SIDE) for _ in range(3)]
    rooms=[[-1]*(SIDE*SIDE) for _ in range(4)];stairs={};floor=set();blocks={}
    for x,y,n,z,r in tiles:
        if not (0<=x<region and 0<=y<region and 0<=z<4) or (x,y,z) not in drawable:continue
        i=y*SIDE+x;p=defs.get(n,{});keys=collision.property_keys(p)
        if r>=0:rooms[z][i]=r
        if z and 'solidfloor' in keys:floor.add((z,i))
        blocks[z,i]=blocks.get((z,i),0)|collision.flags(p)
        names={k.lower() for k,v in p.items() if str(v).lower()!='false'}|{str(v).lower() for k,v in p.items() if k.lower() in ('type','objecttype')}
        for k in ('stairsbn','stairsmn','stairstn','stairsbw','stairsmw','stairstw'):
            if k in names:stairs[z,x,y]=k
    for z,i in floor:
        if rooms[z][i]>=0:layers[z][i]=blocks[z,i]&31
    links=[]
    for (z,x,y),kind in sorted(stairs.items()):
        if z>=3 or kind not in ('stairsbn','stairsbw'):continue
        dx,dy=(0,-1) if kind[-1]=='n' else (-1,0);axis=kind[-1]
        if stairs.get((z,x+dx,y+dy))!='stairsm'+axis or stairs.get((z,x+2*dx,y+2*dy))!='stairst'+axis:continue
        a,b=x-dx,y-dy;c,d=x+3*dx,y+3*dy
        if not all(0<=v<region for v in (a,b,c,d)):continue
        if layers[z][b*SIDE+a]&4 or layers[z+1][d*SIDE+c]&4:continue
        # Reject a hard wall between approach and bottom stair.
        edge=layers[z][max(b,y)*SIDE+x] if axis=='n' else layers[z][y*SIDE+max(a,x)]
        if edge & (1|8 if axis=='n' else 2|16):continue
        links.append((z,a,b,c,d))
        if len(links)>=256:break
    return layers,rooms,links,stairs

def run(game):
    out=ROOT/'assets';region=int((out/'rooms.txt').read_text().split()[2]);ground=list(map(int,(out/'collision.txt').read_text().split()[4:]));defs,_=collision.read_definitions(game)
    tiles=map_tiles(game,region,True);drawable={(int(row[0]),int(row[1]),int(row[10])) for line in (out/'map.txt').read_text().splitlines()[1:] if (row:=line.split())}
    layers,rooms,links,stairs=floor_data(tiles,defs,ground,region,drawable)
    (out/'floors.txt').write_text('PZFLOOR1 '+str(len(links))+'\n'+''.join(' '.join(map(str,r))+'\n' for r in links)+''.join(' '.join(map(str,g))+'\n' for g in layers[1:])+''.join(' '.join(map(str,g))+'\n' for g in rooms[1:]),encoding='ascii')
    (ROOT/'stairs-diagnostics.txt').write_text(f'Original stair segments: {len(stairs)}\nUsable links: {links}\n'+repr(stairs),encoding='utf-8')
    print('Original stair segments:',len(stairs),'safe complete stair links:',len(links))
    if not links:print('WARNING: no verified stair route in exported region; stairs unavailable')

def selftest():
    g=[4]*(SIDE*SIDE);g[8*SIDE+8]=0
    t=[(8,7,'b',0,1),(8,6,'m',0,1),(8,5,'t',0,1),(8,4,'f',1,2)]
    defs={'b':{'stairsBN':''},'m':{'stairsMN':''},'t':{'stairsTN':''},'f':{'solidfloor':''}}
    d={(x,y,z) for x,y,n,z,r in t};l,r,links,_=floor_data(t,defs,g,32,d);assert links==[(0,8,8,8,4)] and l[1][4*SIDE+8]==0
    assert not floor_data(t[:-1],defs,g,32,d)[2];print('PASS: complete stair run and valid indoor landing required')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game)
