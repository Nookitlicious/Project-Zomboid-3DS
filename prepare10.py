#!/usr/bin/env python3
"""Offline conversion of an owned PZ261 archive to 10x10 four-floor streaming chunks.
No licensed assets are supplied; no writes to the old world or saves.
"""
import argparse, array, collections, functools, hashlib, json, os, shutil, struct, sys, zlib
from pathlib import Path
from prepare265 import indexed, read_at, inflate, build_atlas, exact
CHUNK=10; CELL=30; MAX_ROWS=8192; REC=struct.Struct('<BBBBHHHHHhh'); ENTRY=struct.Struct('<IIII'); MAX_RAW=2404+MAX_ROWS*REC.size

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def atomic(path,data):
    t=path.with_suffix(path.suffix+'.tmp');t.write_bytes(data);os.replace(t,path)
def pack_sprites(world,out):
    atlas=indexed(world/'atlases.idx',b'PZT1','<16sII'); sprites=indexed(world/'sprites.idx',b'PZS1','<II'); dims={}; freq=collections.Counter()
    with (world/'atlases.bin').open('rb') as f:
        for _,off,n in atlas:
            if not n or n%12 or n>240000:raise ValueError('Bad atlas recipe')
            for x,y,w,h,sid in struct.iter_unpack('<HHHHI',read_at(f,off,n)):
                if not(0<w<=512-x and 0<h<=512-y and 1<=sid<=len(sprites)):raise ValueError('Bad sprite rectangle')
                if dims.setdefault(sid,(w,h))!=(w,h):raise ValueError('Conflicting sprite dimensions')
                freq[sid]+=1
    # First-fit shelves, frequent sprites first; one immutable placement per sprite.
    pages=[]; loc={}
    for sid in sorted(dims,key=lambda s:(-int(freq[s]).bit_length(),-dims[s][1],-dims[s][0],s)):
        w,h=dims[sid]; found=None
        for pi,(shelves,used,items) in enumerate(pages):
            for shelf in shelves:
                y,ht,x=shelf
                if h<=ht and x+w<=512:found=(pi,x,y);shelf[2]+=w;break
            if found:break
            if used+h<=512:
                shelves.append([used,h,w]);pages[pi]=(shelves,used+h,items);found=(pi,0,used);break
        if found is None:
            pi=len(pages);pages.append(([[0,h,w]],h,[]));found=(pi,0,0)
        pi,x,y=found
        if pi>=65535:raise ValueError('Too many shared pages')
        loc[sid]=(pi,x,y,w,h);pages[pi][2].append((x,y,w,h,sid))
    out.mkdir(parents=True,exist_ok=True); (out/'pages').mkdir(exist_ok=True)
    with (world/'sprites.bin').open('rb') as f:
        def sprite(sid,n):return inflate(read_at(f,*sprites[sid-1]),n)
        for i,(_,_,items) in enumerate(pages):
            raw=build_atlas(b''.join(struct.pack('<HHHHI',*v) for v in items),sprite)
            # Uncompressed GPU-native RGBA4; no runtime zlib or swizzle on art.
            atomic(out/'pages'/f'{i:05d}.pzt',struct.pack('<4sII',b'PZT0',len(raw),zlib.crc32(raw))+raw)
    print(f'PASS: {len(loc)} sprites -> {len(pages)} shared GPU pages',flush=True)
    return atlas,loc,len(pages)

def sections(blob):
    sizes=struct.unpack_from('<9I',blob)
    if min(sizes)<=0 or sum(sizes)+36!=len(blob):raise ValueError('Bad region sections')
    result=[];p=36
    for n in sizes:result.append(blob[p:p+n]);p+=n
    return result

def convert_region(blob,kind,lookup):
    parts=sections(blob); lines=parts[0].splitlines(); magic,np,n=lines[0].split();np=int(np);n=int(n)
    if magic!=b'PZ3D4' or not 1<=np<=9 or not 1<=n<=20000 or len(lines)!=n+1:raise ValueError('Bad map header')
    ids=parts[8].split();
    if len(ids)!=np:raise ValueError('Bad atlas IDs')
    rects=[lookup(bytes.fromhex(i.decode('ascii'))) for i in ids]
    col=parts[1].split();grid=list(map(int,col[4:]));
    if col[0]!=b'PZCOL2' or len(grid)!=2304 or any(not 0<=v<=31 for v in grid):raise ValueError('Bad collision grid')
    rooms=parts[2].split(); floors=parts[4].split()
    if rooms[:3]!=[b'PZROOM1',b'48',b'30'] or len(rooms)!=2307 or floors[0]!=b'PZFLOOR1':raise ValueError('Missing room/floor metadata')
    count=int(floors[1]); base=2+5*count
    if not 0<=count<=256 or len(floors)!=base+6*2304:raise ValueError('Bad floors')
    grids=[grid]+[list(map(int,floors[base+2304*j:base+2304*(j+1)])) for j in range(3)]
    if any(not 0<=v<=31 for g in grids for v in g):raise ValueError('Bad upper collision')
    rm=[list(map(int,rooms[3:]))]+[list(map(int,floors[base+2304*(j+3):base+2304*(j+4)])) for j in range(3)]
    meta=[[int(r>=0) for r in a] for a in rm]
    links=[bytearray([127]* (2304*4)) for _ in range(4)]
    for z,x,y,tx,ty in (tuple(map(int,floors[k:k+5])) for k in range(2,base,5)):
        if not 0<=z<3 or not all(0<=v<48 for v in (x,y,tx,ty)):raise ValueError('Bad stair link')
        if max(x,y,tx,ty)>=30:continue
        if grids[z][y*48+x]&4 or grids[z+1][ty*48+tx]&4:continue
        links[z][4*(y*48+x):4*(y*48+x)+2]=struct.pack('bb',tx-x,ty-y)
        links[z+1][4*(ty*48+tx)+2:4*(ty*48+tx)+4]=struct.pack('bb',x-tx,y-ty)
    fixtures=parts[6].split(); furniture=parts[7].split()
    if fixtures[0]==b'PZFIX1':
        n=int(fixtures[1]);
        if not 0<=n<=4096 or len(fixtures)!=2+4*n+5:raise ValueError('Bad fixtures')
        for x,y,z,k in (tuple(map(int,fixtures[i:i+4])) for i in range(2,2+4*n,4)):
            if 0<=x<30 and 0<=y<30 and 0<=z<4 and k==1:meta[z][y*48+x]|=2
    if furniture[0] in (b'PZFURN1',b'PZFURN2'):
        n=int(furniture[1]); stride=4 if furniture[0]==b'PZFURN2' else 3
        if not 0<=n<=256 or len(furniture)!=2+n*stride:raise ValueError('Bad containers')
        for i in range(2,len(furniture),stride):
            a=list(map(int,furniture[i:i+stride]));x,y,k=a[:3];z=a[3] if stride==4 else 0
            if 0<=x<30 and 0<=y<30 and 0<=z<4 and 1<=k<=6:meta[z][y*48+x]=(meta[z][y*48+x]&~28)|(k<<2)
    chunks=[[] for _ in range(9)]
    for line in lines[1:]:
        x,y,p,u,v,w,h,dx,dy,door,z,flags=map(int,line.split())
        if not(0<=x<30 and 0<=y<30 and 0<=p<np and 0<=z<=3 and 0<=flags<=15 and 0<=door<=255 and -4096<=dx<=4096 and -4096<=dy<=4096):raise ValueError('Bad map placement')
        if door>=128:meta[z][y*48+x]|=32<<(door&1)
        pi,nu,nv,nw,nh=rects[p][(u,v,w,h)]
        if (w,h)!=(nw,nh):raise ValueError('Sprite dimension mismatch')
        chunks[(x//10)*3+y//10].append((x%10,y%10,flags|(z<<4),door,pi,nu,nv,w,h,dx,dy))
    for i,rows in enumerate(chunks):
        xx,yy=divmod(i,3); cells=[(yy*10+y)*48+xx*10+x for y in range(10) for x in range(10)]
        g=bytes(grids[z][c] if kind==1 else grids[z][c]|4 for z in range(4) for c in cells)
        m=bytes(meta[z][c] for z in range(4) for c in cells)
        l=b''.join(links[z][4*c:4*c+4] for z in range(4) for c in cells)
        if len(rows)>MAX_ROWS:raise ValueError('Microchunk exceeds validated placement limit')
        rows.sort(key=lambda r:(r[2]>>4,not bool(r[2]&1),r[0]+r[1],r[0]))
        yield i,struct.pack('<I',len(rows))+g+m+l+b''.join(REC.pack(*r) for r in rows)

def run(world,out,sample_radius=None):
    world=world.resolve();out=out.resolve()
    if out==world or world in out.parents or out in world.parents:raise ValueError('Output must be a separate directory')
    if not (world/'complete.json').is_file():raise ValueError('Missing original complete.json')
    cells=sorted((world/'cells').glob('*.pzr'))
    if not cells:raise ValueError('No original packed cells')
    # Resume only if immutable source inputs and complete conversion config match.
    fingerprint=hashlib.sha256(('PZ10-gameplay-v2\n'+'\n'.join(sha(world/n) for n in ('complete.json','atlases.idx','atlases.bin','sprites.idx','sprites.bin','start.txt'))+'\n'+'\n'.join(f'{p.name}:{p.stat().st_size}:{p.stat().st_mtime_ns}' for p in cells)).encode()).hexdigest()
    out.mkdir(parents=True,exist_ok=True); state=out/'source.txt'
    if state.exists() and state.read_text().strip()!=fingerprint:raise ValueError('Source changed; choose new output folder')
    if not state.exists() and any(out.iterdir()):raise ValueError('Output directory is not empty')
    atomic(state,(fingerprint+'\n').encode()); (out/'complete.txt').unlink(missing_ok=True); (out/'full.txt').unlink(missing_ok=True)
    all_cells=len(cells)
    sx,sy=map(int,(world/'start.txt').read_text().split())
    if sample_radius is not None:
        if not 0<=sample_radius<=10:raise ValueError('Sample radius must be 0..10')
        cells=[p for p in cells if max(abs(int(p.stem.split('_')[0])-sx//10),abs(int(p.stem.split('_')[1])-sy//10))<=sample_radius]
    if not cells:raise ValueError('No cells in selected area')
    (out/'cells').mkdir(exist_ok=True)
    # Persist the small placement map so interrupted conversions resume without rebuilding GPU pages.
    cached=out/'sprite-map.json'
    if cached.exists():
        data=json.loads(cached.read_text());loc={int(k):tuple(v) for k,v in data['loc'].items()};page_count=data['pages'];atlas=indexed(world/'atlases.idx',b'PZT1','<16sII')
        for i in range(page_count):
            p=out/'pages'/f'{i:05d}.pzt'
            if not p.is_file():raise ValueError('Missing shared page; use a fresh output directory')
            raw=p.read_bytes()
            if len(raw)!=524300 or struct.unpack_from('<4sII',raw)!=(b'PZT0',524288,zlib.crc32(raw[12:])):raise ValueError('Corrupt shared page; use a fresh output directory')
    else:
        atlas,loc,page_count=pack_sprites(world,out);atomic(cached,json.dumps(dict(loc=loc,pages=page_count),separators=(',',':')).encode())
    atlas={i:(o,n) for i,o,n in atlas}; total=0;processed=0
    with (world/'atlases.bin').open('rb') as recipes:
        @functools.lru_cache(maxsize=1024)
        def lookup(key):
            return {(x,y,w,h):loc[sid] for x,y,w,h,sid in struct.iter_unpack('<HHHHI',read_at(recipes,*atlas[key]))}
        for j,path in enumerate(cells,1):
            cx,cy=map(int,path.stem.split('_')); target=out/'cells'/f'{cx}_{cy}.pz10'; mark=target.with_suffix('.done')
            if mark.exists() and target.exists():
                saved=json.loads(mark.read_text());
                if saved.get('source_sha')==sha(path) and saved['sha']==sha(target):total+=saved['chunks'];processed+=1;continue
            index=[(0,0,0,0)]*900; temp=target.with_suffix('.tmp'); count=0
            with path.open('rb') as src,temp.open('wb') as dst:
                if exact(src,4)!=b'PZR1':raise ValueError('Bad cell '+str(path))
                entries=list(struct.iter_unpack('<IIII',exact(src,1600)));dst.write(b'PZ12'+bytes(900*16))
                for k,(off,n,raw,kind) in enumerate(entries):
                    if kind==0:continue
                    if kind not in (1,2) or off<1604 or not 36<=raw<=2097152 or not 0<n<=2101248:raise ValueError('Bad region index')
                    rx,ry=divmod(k,10)
                    for i,data in convert_region(inflate(read_at(src,off,n),raw),kind,lookup):
                        mx,my=divmod(i,3); idx=(rx*3+mx)*30+ry*3+my; compressed=zlib.compress(data,1)
                        if len(data)>MAX_RAW or dst.tell()+len(compressed)>0x7fffffff:raise ValueError('Chunk bounds exceeded')
                        index[idx]=(dst.tell(),len(compressed),len(data),zlib.crc32(data));dst.write(compressed);count+=1
                dst.seek(4);dst.write(b''.join(ENTRY.pack(*e) for e in index))
            os.replace(temp,target);atomic(mark,json.dumps(dict(sha=sha(target),source_sha=sha(path),chunks=count)).encode());total+=count;processed+=1
            if j%10==0 or j==len(cells):print(f'Cells {j}/{len(cells)} | {total} chunks',flush=True)
    sx,sy=map(int,(world/'start.txt').read_text().split());start=None
    # Read original spawn, never guess a playable coordinate.
    with (world/'cells'/f'{sx//10}_{sy//10}.pzr').open('rb') as f:
        f.seek(4+16*((sx%10)*10+sy%10));off,n,raw,kind=ENTRY.unpack(exact(f,16));
        if kind!=1:raise ValueError('Original spawn not playable')
        col=sections(inflate(read_at(f,off,n),raw))[1].split();x,y=map(int,col[2:4]);start=(sx*30+x,sy*30+y)
    if not total or not processed:raise ValueError('No converted world data')
    atomic(out/'report.json',json.dumps(dict(format='PZ12',ground_only=False,sample_radius=sample_radius,cells=processed,total_original_cells=all_cells,chunks=total,pages=page_count),indent=2).encode());atomic(out/'complete.txt',f'PZ12 2 {page_count} {start[0]} {start[1]} {total}\n'.encode());print(f'PASS: {total} chunks, {page_count} shared pages. Existing world untouched.',flush=True)
    if sample_radius is None:atomic(out/'full.txt',f'PZ12 FULL {processed} {all_cells}\n'.encode())
    else:(out/'full.txt').unlink(missing_ok=True)
    return total,page_count
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--world',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--sample-radius',type=int,default=None,help='Convert cells around start first; omit to expand to full archive');args=a.parse_args()
    try:run(args.world,args.out,args.sample_radius)
    except (ValueError,KeyError,OSError,zlib.error,struct.error) as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
