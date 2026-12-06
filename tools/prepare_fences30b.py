#!/usr/bin/env python3
"""Recover original B41 tall fence coordinates; World12 textures/chunks unchanged.
Format references (MIT/Apache format descriptions, independent Python reader):
https://docs.rs/libpzmap/latest/src/libpzmap/sidecar/tiledefs.rs.html
https://docs.rs/libpzmap/latest/src/libpzmap/lotheader/parse.rs.html
https://docs.rs/libpzmap/latest/src/libpzmap/lotpack/parse.rs.html
"""
import argparse, collections, io, json, os, shutil, struct, sys, tempfile, zlib
from pathlib import Path
from prepare_spawns import marker, read_chunk

def exact(f,n):
    b=f.read(n)
    if len(b)!=n:raise ValueError('truncated file')
    return b

def ints(f,n=1):return struct.unpack('<'+'i'*n,exact(f,4*n))
def line(f):
    v=f.readline(4097)
    if not v.endswith(b'\n') or len(v)>4096:raise ValueError('invalid string')
    return v.rstrip(b'\r\n').decode('utf-8')
def count(n,limit):
    if not 0<=n<=limit:raise ValueError('invalid count')
    return n

def definitions(path):
    with path.open('rb') as f:
        if exact(f,4)!=b'tdef' or ints(f)[0]!=1:raise ValueError('unsupported tile definition '+path.name)
        for _ in range(count(ints(f)[0],20000)):
            sheet=line(f);line(f);cols,rows,_,n=ints(f,4)
            if not 0<cols<=1024 or not 0<rows<=1024 or not 0<=n<=100000:raise ValueError('invalid sheet')
            for i in range(n):
                props={}
                for _ in range(count(ints(f)[0],1000)):
                    key=line(f).casefold();props[key]=line(f)
                yield f'{sheet}_{i}'.casefold(),props
        if f.read(1):raise ValueError('extra tile definition data')

def flags(props):
    # Explicit original flags only, not sprite height or generic wall heuristics.
    tall=deny=0
    for o,d in enumerate(('n','w')):
        bit=1<<o
        blocked=any(k in props for k in ('door'+d,'doorwall'+d,'doorwallnw','window'+d,'windownw','unbreakablewindow'+d,'unbreakablewindownw'))
        if 'cantclimb' not in props and not blocked and 'tallhoppable'+d in props:tall|=bit
        elif blocked or any(k in props for k in ('wall'+d,'wall'+d+'trans','wallnw','wallnwtrans','collide'+d,'hoppable'+d,'tallhoppable'+d)):deny|=bit
    if 'cantclimb' in props:deny|=3
    return tall,deny

def load_flags(game):
    media=game/'media';paths=sorted(media.glob('*.tiles'),key=lambda p:('patch' in p.name.casefold(),p.name))
    if not any(p.name=='newtiledefinitions.tiles' for p in paths):raise ValueError('missing Build41 newtiledefinitions.tiles')
    allprops={}
    for p in paths:
        for name,props in definitions(p):allprops.setdefault(name,{}).update(props)
    result={name:flags(props) for name,props in allprops.items()};n=sum(bool(t) for t,_ in result.values())
    if not n:raise ValueError('No explicit TallHoppableN/W flags in local definitions; existing map unchanged')
    print(f'PASS: {n} original tall-climb tile definitions',flush=True);return result

def header(path):
    with path.open('rb') as f:
        if exact(f,4)!=b'\0'*4:raise ValueError('not Build41 lotheader version 0')
        names=[line(f).strip().casefold() for _ in range(count(ints(f)[0],200000))]
        # B41 headers contain a one-byte separator after the name table.
        if exact(f,1)!=b'\0':raise ValueError('missing B41 name-table separator')
        w,h,layers=ints(f,3)
        if (w,h)!=(10,10) or not 1<=layers<=16:raise ValueError('not Build41 10x10 map')
    return names

def scan_pack(data,roles):
    if len(data)<7208 or struct.unpack_from('<ii',data)!=(0,900):raise ValueError('not Build41 lotpack version 0')
    offsets=[struct.unpack_from('<II',data,8+i*8) for i in range(900)]
    for block,(pos,high) in enumerate(offsets):
        if high or not 7208<=pos<=len(data)-4:raise ValueError('invalid lotpack offset')
        i=0;mask=bytearray(25)
        while i<100:
            if pos+4>len(data):raise ValueError('truncated square')
            n=struct.unpack_from('<i',data,pos)[0];pos+=4
            if n==-1:
                if pos+4>len(data):raise ValueError('truncated skip')
                run=struct.unpack_from('<i',data,pos)[0];pos+=4
                if not 1<=run<=1600:raise ValueError('invalid empty run')
                i+=run;continue
            if not 0<=n<=1024:raise ValueError('invalid tile stack')
            if n>1:
                if pos+n*4>len(data):raise ValueError('truncated tile stack')
                t=d=0
                for k in struct.unpack_from('<'+'i'*(n-1),data,pos+4):
                    if not 0<=k<len(roles):raise ValueError('invalid tile name ID')
                    a,b=roles[k];t|=a;d|=b
                pos+=n*4
                # Input stack uses x-major order, World12 collision y-major.
                x,y=divmod(i,10)
                for o in range(2):
                    if t&~d&(1<<o):
                        bit=2*(y*10+x)+o;mask[bit//8]|=1<<(bit%8)
            i+=1
        if any(mask):yield block,mask

def filter_mask(mask,raw):
    out=bytearray(25)
    for k in range(200):
        if not mask[k//8]&(1<<(k%8)):continue
        i,o=divmod(k,2);v=raw[4+i]
        if v&4 or not v&(1<<o) or v&(8<<o) or raw[404+i]&(32<<o):continue
        # Same-chunk landing must not be solid; cross-chunk checked in runtime.
        if (i%10 if o else i//10)>0 and raw[4+i-(1 if o else 10)]&4:continue
        out[k//8]|=1<<(k%8)
    return out

def run(game,world):
    _,_,pages,_=marker(world);roles=load_flags(game);base=game/'media'/'maps'/'Muldraugh, KY';paths=sorted((world/'cells').glob('*.pz10'))
    if not paths or not base.is_dir():raise ValueError('missing original maps or converted cells')
    out=world/'fences30b';stage=Path(tempfile.mkdtemp(prefix='fences30b-stage-',dir=world));found=matched=files=missing=0
    try:
        for j,p in enumerate(paths,1):
            cx,cy=map(int,p.stem.split('_'));h=base/(p.stem+'.lotheader');l=base/('world_'+p.stem+'.lotpack')
            if not h.is_file() or not l.is_file():missing+=1;continue
            mapped=[roles.get(n,(0,0)) for n in header(h)]
            if not any(t for t,_ in mapped):continue
            records=bytearray(900*33);num=0
            for b,mask in scan_pack(l.read_bytes(),mapped):
                found+=sum(v.bit_count() for v in mask);bx,by=divmod(b,30);chunk=read_chunk(world,cx*30+bx,cy*30+by,pages)
                if chunk is None:continue
                raw,_=chunk;mask=filter_mask(mask,raw)
                if not any(mask):continue
                struct.pack_into('<II25s',records,b*33,zlib.crc32(raw),zlib.crc32(mask),mask);num+=sum(v.bit_count() for v in mask)
            if num:(stage/(p.stem+'.pzf')).write_bytes(b'PZFT'+records);files+=1;matched+=num
            if j%100==0:print(f'Fence scan {j}/{len(paths)} cells | {matched} usable edges',flush=True)
        if not matched:raise ValueError('No matching tall fence edges; no active sidecar changed')
        report={'original_candidates':found,'usable_tall_edges':matched,'sidecar_cells':files,'world_cells':len(paths),'missing_original_cells':missing,'note':'Only explicit original tall-hoppable flags; no wall inference. Ground level only.'}
        (stage/'report.json').write_text(json.dumps(report,indent=2)+'\n');backup=None
        if out.exists():
            import datetime
            backup=out.with_name('fences30b-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));out.rename(backup)
        try:stage.rename(out)
        except OSError:
            if backup:backup.rename(out)
            raise
        print(json.dumps(report,indent=2));print('PASS: tall fence sidecar installed; existing world, textures, legacy fence files and saves unchanged')
        if missing:print('WARNING: some converted cells have no matching original lotheader/lotpack; those cells are not expanded.')
    finally:
        if stage.exists():shutil.rmtree(stage)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);p.add_argument('--world',type=Path,required=True);a=p.parse_args()
    try:run(a.game.resolve(),a.world.resolve())
    except (OSError,ValueError,UnicodeError,struct.error,zlib.error) as e:sys.exit('FAIL: '+str(e))
