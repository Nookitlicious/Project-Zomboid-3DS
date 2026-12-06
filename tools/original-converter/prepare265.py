#!/usr/bin/env python3
"""Build an optional bounded Rosewood-area GPU-ready atlas cache from an owned PZ261 archive.
No original world file, save, or asset is rewritten. Coordinates are 30-tile regions.
"""
from pathlib import Path
import argparse, struct, zlib, functools, array, os, sys, json, shutil, tempfile
try:
    import numpy as np
except ImportError:
    np=None
LIMIT=0x7fffffff
SIZE=512*512*2
# Approximate Rosewood rectangle plus nearby roads/woodland; configurable.
DEFAULT=(260,365,289,409)
def exact(f,n):
    b=f.read(n)
    if len(b)!=n:raise ValueError('Truncated packed file')
    return b
def indexed(path,magic,fmt):
    sz=struct.calcsize(fmt)
    with path.open('rb') as f:
        m,n=struct.unpack('<4sI',exact(f,8))
        if m!=magic or not 0<n<=1000000:raise ValueError('Invalid index: '+str(path))
        data=exact(f,sz*n)
        if f.read(1):raise ValueError('Trailing index data')
    return list(struct.iter_unpack(fmt,data))
def inflate(b,n):
    d=zlib.decompressobj();v=d.decompress(b,n+1)
    if len(v)!=n or not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('Invalid compressed record')
    return v
def read_at(f,off,n):
    if off<0 or n<=0 or off+n>LIMIT:raise ValueError('Invalid packed offset')
    f.seek(off);return exact(f,n)
def regions(world,bounds):
    x0,y0,x1,y1=bounds
    for cx in range((x0-1)//10,(x1+1)//10+1):
        for cy in range((y0-1)//10,(y1+1)//10+1):
            path=world/'cells'/f'{cx}_{cy}.pzr'
            if not path.is_file():continue
            with path.open('rb') as f:
                if exact(f,4)!=b'PZR1':raise ValueError(f'Bad cell: {path}')
                entries=list(struct.iter_unpack('<IIII',exact(f,1600)))
                for ix in range(10):
                    for iy in range(10):
                        x,y=cx*10+ix,cy*10+iy
                        if not (x0-1<=x<=x1+1 and y0-1<=y<=y1+1):continue
                        off,n,raw,kind=entries[ix*10+iy]
                        if kind not in (1,2):continue
                        if off<1604 or not 36<=raw<=2097152 or n>2097152+4096:raise ValueError(f'Invalid region {x},{y}')
                        blob=inflate(read_at(f,off,n),raw);sizes=struct.unpack_from('<9I',blob)
                        if min(sizes)<=0 or sum(sizes)+36!=raw:raise ValueError(f'Invalid blob {x},{y}')
                        ids=blob[-sizes[-1]:].decode('ascii').split()
                        if not 1<=len(ids)<=9 or any(len(bytes.fromhex(i))!=16 or len(i)!=32 for i in ids):raise ValueError('Invalid atlas ID')
                        yield x,y,kind,ids

def morton(x,y):return (x&1)|((y&1)<<1)|((x&2)<<1)|((y&2)<<2)|((x&4)<<2)|((y&4)<<3)
def swizzle(x,y):return ((y//8)*64+x//8)*64+morton(x,y)
# Position table reused by every atlas; 1 MiB on PC only.
POS=array.array('I',(swizzle(x,y) for y in range(512) for x in range(512)))
if np is not None: NP_POS=np.asarray(POS,dtype=np.int32).reshape(512,512)
def build_atlas(recipe,sprite):
    if not recipe or len(recipe)%12:raise ValueError('Invalid atlas recipe')
    pixels=np.zeros(512*512,dtype='<u2') if np is not None else array.array('H',[0])*(512*512)
    for x,y,w,h,sid in struct.iter_unpack('<HHHHI',recipe):
        if not w or not h or x+w>512 or y+h>512 or not sid:raise ValueError('Invalid sprite recipe')
        raw=sprite(sid,w*h*4)
        if np is not None:
            a=np.frombuffer(raw,dtype=np.uint8).reshape(h,w,4).astype(np.uint16)
            pixels[NP_POS[y:y+h,x:x+w]]=((a[:,:,0]&240)<<8)|((a[:,:,1]&240)<<4)|(a[:,:,2]&240)|(a[:,:,3]>>4)
        else:
            i=0
            for v in range(y,y+h):
                k=v*512+x
                for u in range(w):
                    r,g,b,a=raw[i:i+4];pixels[POS[k+u]]=((r&240)<<8)|((g&240)<<4)|(b&240)|(a>>4);i+=4
    if np is None and sys.byteorder!='little':pixels.byteswap()
    return pixels.tobytes()
def run(world,out,bounds,spawn):
    x0,y0,x1,y1=bounds
    if not (1<=x0<=x1<99998 and 1<=y0<=y1<99998 and x1-x0<100 and y1-y0<100):raise ValueError('Invalid town bounds')
    if world.resolve()==out.resolve() or world.resolve() in out.resolve().parents:raise ValueError('Output must be separate from original world')
    # Never replace the cache files under an enabled installation; installer stages them.
    if (out/'enabled.txt').exists():raise ValueError('Use a PC output folder, not the active SD town folder')
    ids=set();playable=[];blocked=0
    for x,y,kind,names in regions(world,bounds):
        ids.update(bytes.fromhex(i) for i in names)
        if x0<=x<=x1 and y0<=y<=y1:
            if kind==1:playable.append((x,y))
            else:blocked+=1
    if not playable:raise ValueError('No playable regions in selected area')
    sx,sy=min(playable,key=lambda p:((p[0]-spawn[0])**2+(p[1]-spawn[1])**2,p))
    print(f'{len(playable)} playable regions, {blocked} blocked, {len(ids)} unique atlas pages (including scenery border). Start: {sx},{sy}',flush=True)
    atlas={i:(o,n) for i,o,n in indexed(world/'atlases.idx',b'PZT1','<16sII')};sprites=indexed(world/'sprites.idx',b'PZS1','<II')
    if not ids<=atlas.keys():raise ValueError('Missing atlas recipe')
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='town265-',dir=out) as tmp:
        t=Path(tmp)
        with (world/'atlases.bin').open('rb') as recipes,(world/'sprites.bin').open('rb') as art,(t/'atlases.idx').open('wb') as ix,(t/'atlases.bin').open('wb') as bin:
            @functools.lru_cache(maxsize=256)
            def sprite(sid,n):
                if not 1<=sid<=len(sprites) or not 0<n<=1024*1024:raise ValueError('Invalid sprite reference')
                return inflate(read_at(art,*sprites[sid-1]),n)
            ix.write(struct.pack('<4sI',b'PZA5',len(ids)))
            for j,id in enumerate(sorted(ids),1):
                raw=build_atlas(read_at(recipes,*atlas[id]),sprite);compressed=zlib.compress(raw,3)
                if bin.tell()+len(compressed)>=LIMIT:raise ValueError('Town cache exceeds 2 GiB; choose smaller bounds')
                ix.write(struct.pack('<16sIII',id,bin.tell(),len(compressed),zlib.crc32(raw)));bin.write(compressed)
                if j%25==0 or j==len(ids):print(f'Atlas {j}/{len(ids)} | {bin.tell()/1048576:.1f} MiB',flush=True)
        report=dict(bounds=bounds,spawn=(sx,sy),playable=len(playable),blocked=blocked,atlases=len(ids),bytes=(t/'atlases.bin').stat().st_size)
        (t/'town.txt').write_text(f'PZTOWN5 {x0} {y0} {x1} {y1} {sx} {sy}\n',encoding='ascii')
        (t/'report.json').write_text(json.dumps(report,indent=2))
        # Manifest detects interrupted or mixed output before install.
        import hashlib
        def sha(p):
            with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
        (t/'town.sha256').write_text(''.join(f'{sha(t/name)}  {name}\n' for name in ('atlases.idx','atlases.bin','town.txt','report.json')),encoding='ascii')
        for name in ('atlases.idx','atlases.bin','town.txt','report.json','town.sha256'):os.replace(t/name,out/name)
    print('PASS: town cache prepared; original packed world and saves untouched.',flush=True)
    return report
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--world',required=True,type=Path);a.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'town265-prepared');a.add_argument('--bounds',type=int,nargs=4,default=DEFAULT);a.add_argument('--spawn',type=int,nargs=2,default=(270,391));args=a.parse_args()
    try:run(args.world,args.out,args.bounds,args.spawn)
    except (OSError,ValueError,zlib.error,struct.error) as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
