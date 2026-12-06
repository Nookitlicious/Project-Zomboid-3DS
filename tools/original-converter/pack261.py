"""Pack existing PZREG26 data into read-only PZ261 archives. No Steam re-export.
Cell archives are resumable; SQLite sprite work is transactional and resumable.
No original game assets are distributed. Run on your own prepared world.
"""
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import argparse, hashlib, json, os, re, sqlite3, struct, zlib
from PIL import Image, ImageChops, ImageDraw
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'zomboid3ds-prealpha026'/'world26'
FILES=('map.txt','collision.txt','rooms.txt','surfaces.txt','floors.txt','interactions.txt','fixtures.txt','containers.txt','atlas.txt')
ENTRY=struct.Struct('<IIII'); RECT=struct.Struct('<HHHHI'); MAXRAW=2*1024*1024; LIMIT=0x7fffffff
HEX=re.compile(r'[0-9a-f]{32}')
VALID_GRID={str(v).encode() for v in range(32)};SOLID_GRID={str(v).encode() for v in range(32) if v&4}
def atomic(path,raw):
    t=path.with_name(path.name+'.tmp');t.write_bytes(raw);os.replace(t,path)
def read_page(p):
    if (p/'ready.txt').read_text().strip()!='PZREG26':raise ValueError(f'Bad ready marker {p}')
    raw=[(p/f).read_bytes() for f in FILES]
    if any(not x for x in raw):raise ValueError(f'Empty component {p}')
    hdr=raw[1].splitlines()[0].split();ids=raw[-1].decode('ascii').split()
    mh=raw[0].splitlines()[0].split()
    if hdr[0]!=b'PZCOL2' or mh[0]!=b'PZ3D4' or not 1<=len(ids)<=9 or int(mh[1])!=len(ids) or any(not HEX.fullmatch(n) for n in ids):raise ValueError(f'Invalid page {p}')
    sx,sy=map(int,hdr[2:4]);grid=raw[1].split()[4:]
    if len(grid)!=2304 or not set(grid)<=VALID_GRID:raise ValueError(f'Bad grid {p}')
    if (sx,sy)==(-1,-1):
        if not set(grid)<=SOLID_GRID:raise ValueError(f'Blocked region has walkable tile {p}')
        flag=2
    else:
        if not(0<=sx<30 and 0<=sy<30) or int(grid[sy*48+sx])&4:raise ValueError(f'Bad spawn {p}')
        flag=1
    data=struct.pack('<9I',*map(len,raw))+b''.join(raw)
    if len(data)>MAXRAW:raise ValueError(f'Region too large {p}: {len(data)}')
    return data,ids,flag

def pack_cell(job):
    cell,items,out,work=job;name='%d_%d'%cell;target=out/'cells'/f'{name}.pzr';side=work/f'{name}.json'
    # A cell's input path list is immutable for a completed export; a repair overlay changes it.
    signature=hashlib.sha256('\n'.join(f'{k}:{p}' for k,p in items).encode()).hexdigest()
    if target.is_file() and side.is_file():
        data=json.loads(side.read_text())
        if data['signature']==signature and target.stat().st_size==data['bytes']:return data
    refs={};counts=[0,0,0];index=[(0,0,0,0)]*100;temp=target.with_suffix('.tmp')
    with temp.open('wb') as f:
        f.write(b'PZR1'+bytes(ENTRY.size*100))
        for (x,y),p in items:
            raw,ids,flag=read_page(p);z=zlib.compress(raw,6);off=f.tell()
            index[(x%10)*10+y%10]=(off,len(z),len(raw),flag);f.write(z);counts[flag]+=1
            for n in ids:refs.setdefault(n,str(p))
        size=f.tell();f.seek(4);f.write(b''.join(ENTRY.pack(*v) for v in index))
    os.replace(temp,target)
    data=dict(signature=signature,bytes=size,playable=counts[1],blocked=counts[2],refs=refs)
    atomic(side,json.dumps(data,separators=(',',':')).encode());return data

def rects_for(p):
    ids=(p/'atlas.txt').read_text().split();rects=[set() for _ in ids]
    with (p/'map.txt').open('rb') as f:
        next(f)
        for line in f:
            fields=line.split(None,7)
            if len(fields)<8:raise ValueError(f'Malformed map row {p}')
            pg,x,y,w,h=map(int,fields[2:7])
            if not(0<=pg<len(ids) and 0<=x<512 and 0<=y<512 and 1<=w<=512-x and 1<=h<=512-y):raise ValueError(f'Invalid texture bounds {p}')
            rects[pg].add((x,y,w,h))
    return dict(zip(ids,rects))

def sprite_recipe(im,rects):
    """Prove every nontransparent pixel is covered, including otherwise unused sprites.
    Transparent RGB is immaterial for nearest-neighbor sampling.
    """
    mask=Image.new('L',(512,512));d=ImageDraw.Draw(mask)
    for x,y,w,h in rects:d.rectangle((x,y,x+w-1,y+h-1),fill=255)
    left=ImageChops.subtract(im.getchannel('A'),mask)
    # Preserve unused sprites too; isolate leftover pixels by empty rows/columns.
    def split_remaining(box):
        crop=left.crop(box);bounds=crop.getbbox()
        if not bounds:return
        l,t,r,b=bounds;x0,y0=box[:2];x0+=l;y0+=t;w=r-l;h=b-t
        crop=crop.crop(bounds)
        for axis,proj in enumerate(crop.getprojection()):
            for i,v in enumerate(proj):
                if not v:
                    if axis==0:
                        yield from split_remaining((x0,y0,x0+i,y0+h));yield from split_remaining((x0+i+1,y0,x0+w,y0+h))
                    else:
                        yield from split_remaining((x0,y0,x0+w,y0+i));yield from split_remaining((x0,y0+i+1,x0+w,y0+h))
                    return
        yield x0,y0,w,h
    rects=set(rects)|set(split_remaining((0,0,512,512)))
    if not rects:rects={(0,0,512,512)}
    for x,y,w,h in sorted(rects):yield (x,y,w,h),im.crop((x,y,x+w,y+h)).tobytes()

def build_textures(refs,roots,out,work):
    db=sqlite3.connect(work/'textures.sqlite');db.execute('PRAGMA journal_mode=WAL');db.execute('PRAGMA synchronous=NORMAL')
    db.executescript('CREATE TABLE IF NOT EXISTS sprite (id INTEGER PRIMARY KEY, hash BLOB UNIQUE, data BLOB NOT NULL); CREATE TABLE IF NOT EXISTS recipe (hash TEXT PRIMARY KEY, data BLOB NOT NULL);')
    known={r[0]:r[1] for r in db.execute('SELECT hash,id FROM sprite')};done={r[0] for r in db.execute('SELECT hash FROM recipe')};by_page=defaultdict(list)
    for n,p in refs.items():
        if n not in done:by_page[p].append(n)
    n_done=len(set(refs)&done)
    for p,names in by_page.items():
        rects=rects_for(Path(p))
        for n in names:
            png=next((r/'atlas'/f'{n}.png' for r in roots if (r/'atlas'/f'{n}.png').is_file()),None)
            if png is None:raise ValueError('Missing atlas '+n)
            source=png.read_bytes()
            if hashlib.sha256(source).hexdigest()[:32]!=n:raise ValueError('Atlas hash mismatch '+str(png))
            from io import BytesIO
            with Image.open(BytesIO(source)) as image:
                im=image.convert('RGBA')
            if im.size!=(512,512):raise ValueError('Bad atlas size '+str(png))
            recipe=bytearray()
            for (x,y,w,h),pixels in sprite_recipe(im,rects[n]):
                digest=hashlib.sha256(struct.pack('<HH',w,h)+pixels).digest();idx=known.get(digest)
                if idx is None:
                    idx=db.execute('INSERT INTO sprite(hash,data) VALUES (?,?)',(digest,zlib.compress(pixels,6))).lastrowid;known[digest]=idx
                recipe+=RECT.pack(x,y,w,h,idx)
            db.execute('INSERT INTO recipe VALUES (?,?)',(n,recipe));n_done+=1
            if n_done%100==0:db.commit();print(f'Textures {n_done}/{len(refs)}; unique sprite crops {len(known)}',flush=True)
    db.commit()
    # Index and payload are generated from the committed database. Data caps keep signed fseek/FAT32 safe.
    for stem in ('sprites','atlases'):
        ip=out/(stem+'.idx.tmp');bp=out/(stem+'.bin.tmp')
        with ip.open('wb') as ix,bp.open('wb') as blob:
            if stem=='sprites':
                ix.write(b'PZS1'+struct.pack('<I',len(known)));records=db.execute('SELECT id,data FROM sprite ORDER BY id');expected=1
                for idx,data in records:
                    if idx!=expected:raise ValueError('Non-contiguous sprite IDs')
                    if blob.tell()+len(data)>=LIMIT:raise ValueError('Sprite pool exceeds safe file cap')
                    ix.write(struct.pack('<II',blob.tell(),len(data)));blob.write(data);expected+=1
            else:
                ix.write(b'PZT1'+struct.pack('<I',len(refs)))
                for n,data in db.execute('SELECT hash,data FROM recipe ORDER BY hash'):
                    if n not in refs:continue
                    if blob.tell()+len(data)>=LIMIT:raise ValueError('Atlas recipe pool exceeds safe file cap')
                    ix.write(bytes.fromhex(n)+struct.pack('<II',blob.tell(),len(data)));blob.write(data)
        os.replace(ip,out/(stem+'.idx'));os.replace(bp,out/(stem+'.bin'))
    db.close();return len(known)

def run(old,repair,out,work,jobs,sample):
    meta=json.loads((old/'complete.json').read_text());start=tuple(map(int,(old/'start.txt').read_text().split()));groups=defaultdict(dict)
    if meta['format']!='PZREG26':raise ValueError('Wrong source format')
    roots=[old];
    if repair and (repair/'repair-complete.json').is_file():roots.append(repair)
    # Scandir once, never touch original source directories.
    for root in roots:
        print('Indexing '+str(root/'regions'),flush=True)
        for ent in os.scandir(root/'regions'):
            m=re.fullmatch(r'(\d+)_(\d+)',ent.name)
            if not m or not ent.is_dir():continue
            x,y=map(int,m.groups());cell=(x//10,y//10)
            if sample and max(abs(cell[0]-start[0]//10),abs(cell[1]-start[1]//10))>sample-1:continue
            groups[cell].setdefault((x,y),Path(ent.path))
    if not sample and sum(len(g) for g in groups.values())<meta['pages']:raise ValueError('Source page directories missing')
    if start not in groups[start[0]//10,start[1]//10]:raise ValueError('Start absent')
    if read_page(groups[start[0]//10,start[1]//10][start])[2]!=1:raise ValueError('Starting region not playable')
    out.mkdir(parents=True,exist_ok=True);(out/'cells').mkdir(exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    (out/'complete.json').unlink(missing_ok=True)
    refs={};playable=blocked=0;tasks=[(k,sorted(v.items()),out,work) for k,v in sorted(groups.items()) if v]
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        # ordered reduction for deterministic representative selection
        for i,data in enumerate(ex.map(pack_cell,tasks),1):
            playable+=data['playable'];blocked+=data['blocked'];refs.update({k:v for k,v in data['refs'].items() if k not in refs})
            if i%10==0 or i==len(tasks):print(f'Packed cells {i}/{len(tasks)}; playable {playable}; blocked {blocked}',flush=True)
    expected={('%d_%d.pzr'%k) for k,v in groups.items() if v}
    if {p.name for p in (out/'cells').glob('*.pzr')}!=expected:raise ValueError('Stale cell archives: use a new output directory')
    unique=build_textures(refs,roots,out,work)
    atomic(out/'start.txt',('%d %d\n'%start).encode());atomic(out/'format.txt',b'PZ261 1\n')
    size=sum(p.stat().st_size for p in out.rglob('*') if p.is_file());report=dict(format='PZ261',sample=bool(sample),cells=len(tasks),playable=playable,blocked=blocked,original_failed=meta['failed'],unresolved=max(0,meta['pages']+meta['failed']-playable-blocked) if not sample else None,atlas_recipes=len(refs),unique_sprite_crops=unique,bytes=size)
    atomic(out/'complete.json',json.dumps(report,indent=2).encode());print(json.dumps(report,indent=2));print(f'Packed size: {size/2**30:.3f} GiB',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--old',type=Path,default=OLD);p.add_argument('--repair',type=Path,default=ROOT/'repair261');p.add_argument('--sample',type=int,default=0,help='1=starting original cell, 2=up to nine cells');p.add_argument('--jobs',type=int,default=min(8,os.cpu_count() or 1));a=p.parse_args();suffix='-sample'+str(a.sample) if a.sample else '';run(a.old.resolve(),a.repair.resolve(),ROOT/('world261'+suffix),ROOT/('pack-work261'+suffix),max(1,min(a.jobs,16)),a.sample)
