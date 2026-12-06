"""Offline original Build 41 map -> bounded 30x30 spatial chunk records.
No sprite pixels are exported here. The native reader is tested separately;
this is a streaming-format checkpoint, not the game's active renderer.
"""
from pathlib import Path
import argparse, struct, tempfile, csv, json, os
import collision
from index_world24 import enumerate_cells
SIZE=30; LEVELS=4; MAX=16384
HEADER=struct.Struct('<4siiI'); RECORD=struct.Struct('<BBBBI')
CELLS=SIZE*SIZE*LEVELS

def iter_cell(game,cx,cy):
    import pzmap
    root=game/'media/maps/Muldraugh, KY'; h=root/f'{cx}_{cy}.lotheader'
    raw=h.read_bytes(); version,count=struct.unpack_from('<II',raw)
    if version!=0 or not 0<count<100000:raise ValueError(f'Unsupported header: {h}')
    with tempfile.TemporaryDirectory() as td:
        fixed=Path(td)/h.name;fixed.write_bytes(raw[4:])
        header=pzmap.LotHeader.from_path(str(fixed),cx,cy,pzmap.Build.B41)
        cell=pzmap.Cell.from_path(str(root/f'world_{cx}_{cy}.lotpack'),cx,cy,pzmap.Build.B41,header.min_layer,header.max_layer)
        names=list(header.strings)
        if len(names)!=count:raise ValueError('Invalid tile name count')
        indices=cell.tiles_bytes(); offsets=cell.offsets_bytes()
        for i,(block,z,x,y,room) in enumerate(struct.iter_unpack('<IiIIi',cell.squares_bytes())):
            if not 0<=z<LEVELS:continue
            bx,by=divmod(block,30);x+=bx*10;y+=by*10
            if not(0<=x<300 and 0<=y<300):raise ValueError('Invalid cell square')
            start,end=struct.unpack_from('<QQ',offsets,i*8)
            if not 0<=start<=end<=len(indices)//4:raise ValueError('Invalid tile offsets')
            for j in range(start,end):
                t=struct.unpack_from('<i',indices,j*4)[0]
                if not 0<=t<len(names):raise ValueError('Invalid tile index')
                yield x,y,z,room,names[t]

def chunks_for_cell(cx,cy,tiles,defs,ids):
    buckets={}
    for x,y,z,room,name in tiles:
        k=(cx*10+x//SIZE,cy*10+y//SIZE);x%=SIZE;y%=SIZE
        if k not in buckets:buckets[k]=([],bytearray([4])*CELLS,[-1]*CELLS,set())
        rows,grid,rooms,floors=buckets[k];i=z*SIZE*SIZE+y*SIZE+x
        props=defs.get(name,{});flags=collision.flags(props)
        if name not in defs and name.startswith(('walls_','fencing_','fixtures_','furniture_','vegetation_trees_')):flags|=4
        if z==0 or 'solidfloor' in collision.property_keys(props):floors.add(i)
        # Preserve obstruction from every tile; unsupported air remains solid.
        if rooms[i]==-1:rooms[i]=room
        if len(rows)>=MAX:raise ValueError(f'Chunk {k} exceeds record cap; not silently truncated')
        rows.append((x,y,z,flags,ids.setdefault(name,len(ids))))
    for k,(rows,grid,rooms,floors) in sorted(buckets.items()):
        for i in floors:grid[i]=0
        for x,y,z,flags,_ in rows:grid[z*SIZE*SIZE+y*SIZE+x]|=flags
        # Preserve original per-square tile ordering within each depth band.
        rows.sort(key=lambda r:(r[2],r[0]+r[1],r[0]))
        yield k,rows,grid,rooms

def write_chunk(out,k,rows,grid,rooms):
    path=out/f'{k[0]}_{k[1]}.pzc';tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as f:
        f.write(HEADER.pack(b'PZC1',*k,len(rows)));f.write(grid);f.write(struct.pack(f'<{CELLS}i',*rooms))
        for row in rows:f.write(RECORD.pack(*row))
    tmp.replace(path)

def run(game,out,only):
    # A separate output folder is required so stale chunks cannot mix with a new sprite dictionary.
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('Output must be empty; use a new folder')
    available=enumerate_cells(game/'media/maps/Muldraugh, KY'); cells=[only] if only else available
    if not cells or any(c not in available for c in cells):raise ValueError('No matching original map cells')
    defs,_=collision.read_definitions(game);ids={};n=0
    with (out/'chunks.csv').open('w',newline='',encoding='ascii') as f:
        w=csv.writer(f);w.writerow(('chunk_x','chunk_y','placements'))
        for cx,cy in cells:
            for k,rows,grid,rooms in chunks_for_cell(cx,cy,iter_cell(game,cx,cy),defs,ids):write_chunk(out,k,rows,grid,rooms);w.writerow((*k,len(rows)));n+=1
            print(f'Exported cell {cx},{cy} ({n} chunks total)',flush=True)
    with (out/'sprites.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('id','original_tile_name'));w.writerows((i,name) for name,i in ids.items())
    (out/'complete.json').write_text(json.dumps({'format':'PZC1','chunks':n,'sprite_ids':len(ids),'layers':LEVELS,'chunk_side':SIZE}))
    print('PASS: chunk data export complete; sprite atlas conversion and active game integration remain separate.')

def selftest():
    tiles=[(29,29,0,1,'f'),(30,29,0,2,'f'),(29,29,1,3,'f'),(29,29,1,3,'d'),(29,28,2,-1,'w')]
    defs={'f':{'solidfloor':''},'d':{'doorW':''},'w':{'wallN':''}};ids={};chunks=list(chunks_for_cell(44,6,tiles,defs,ids));assert len(chunks)==2
    k,rows,g,rooms=chunks[0];assert k==(440,60) and len(rows)==4 and g[900+899]==16 and g[1800+869]&4 and rooms[1799]==3
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);write_chunk(p,k,rows,g,rooms);raw=(p/'440_60.pzc').read_bytes();assert HEADER.unpack_from(raw)==(b'PZC1',440,60,4);assert len(raw)==16+CELLS*5+4*8
    print('PASS: chunk boundary, multi-floor data, solid air and binary bounds')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--out',type=Path,default=Path('world-chunks25'));p.add_argument('--cell',nargs=2,type=int);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game,a.out,tuple(a.cell) if a.cell else None)
