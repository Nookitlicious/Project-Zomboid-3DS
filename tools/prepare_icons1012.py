#!/usr/bin/env python3
"""Extract matching original item artwork from the user's own game.
Supports PNG texture pack formats 0/1 and loose PNGs. Never changes World12.
Pack format reference: https://github.com/ScottyThePilot/pz-pack (format only).
"""
import argparse, io, json, struct, sys, zlib
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'catalog-tool'))
from build_registry import generate
from prepare_visuals1010 import raw_rgba4

SIZE=256; CELL=16; PER_PAGE=256; MAX_PAGES=16; MAX_IMAGE=64*1024*1024

def read(f,n):
    b=f.read(n)
    if len(b)!=n: raise ValueError('truncated texture pack')
    return b

def integer(f):return struct.unpack('<I',read(f,4))[0]
def string(f):
    n=integer(f)
    if n>4096:raise ValueError('oversized texture name')
    return read(f,n).decode('utf-8')

def png_payload(f,keep):
    start=f.tell(); sig=read(f,8)
    if sig!=b'\x89PNG\r\n\x1a\n':raise ValueError('unsupported non-PNG page')
    while True:
        n,typ=struct.unpack('>I4s',read(f,8))
        if n>MAX_IMAGE or f.tell()-start+n+4>MAX_IMAGE:raise ValueError('oversized PNG')
        f.seek(n+4,1)
        if typ==b'IEND':
            if n:raise ValueError('invalid PNG end')
            break
    end=f.tell()
    data=None
    if keep:f.seek(start);data=read(f,end-start)
    if read(f,4)!=b'\xef\xbe\xad\xde':raise ValueError('missing page terminator')
    return data

def namekey(name):
    k=name.strip().casefold()
    if k.endswith('.png'):k=k[:-4]
    return k if k.startswith('item_') else 'item_'+k

def packed_images(path,wanted):
    with path.open('rb') as f:
        first=read(f,4)
        version=integer(f) if first==b'PZPK' else 0
        if first==b'PZPK' and version!=1:raise ValueError('unsupported pack version')
        count=integer(f) if version else struct.unpack('<I',first)[0]
        if not 0<count<=65536:raise ValueError('invalid page count')
        for _ in range(count):
            string(f); n=integer(f); integer(f)
            if n>100000:raise ValueError('invalid entry count')
            selected=[]
            for _ in range(n):
                name=string(f); values=struct.unpack('<8i',read(f,32))
                if name.casefold() in wanted:selected.append((name.casefold(),values))
            if version:
                length=integer(f)
                if length>MAX_IMAGE:raise ValueError('oversized image page')
                if selected:payload=read(f,length)
                else:f.seek(length,1);payload=None
            else:payload=png_payload(f,bool(selected))
            if not selected:continue
            with Image.open(io.BytesIO(payload)) as im:
                if im.width>8192 or im.height>8192:raise ValueError('oversized atlas')
                im=im.convert('RGBA')
                for name,(x,y,w,h,ox,oy,fw,fh) in selected:
                    if not(0<=x<x+w<=im.width and 0<=y<y+h<=im.height and 0<=ox<=fw-w and 0<=oy<=fh-h and 0<fw<=2048 and 0<fh<=2048):continue
                    icon=Image.new('RGBA',(fw,fh));icon.paste(im.crop((x,y,x+w,y+h)),(ox,oy));yield name,icon
        if f.tell()!=path.stat().st_size:raise ValueError('trailing or truncated pack bytes')

def normalized(im):
    im=im.convert('RGBA');im.thumbnail((CELL,CELL),Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(CELL,CELL));canvas.paste(im,((CELL-im.width)//2,(CELL-im.height)//2));return canvas

def make(game,report,marker,out):
    _,digest,rows,buckets=generate(report)
    if marker.read_text().strip()!=digest:raise ValueError('registry fingerprint differs; retain previous registry and artwork')
    if game.resolve() in out.resolve().parents:raise ValueError('output must be outside PC game')
    keys=[namekey(r[-1]) if r[-1] else '' for r in rows]; wanted=set(keys)-{''}; found={}; ambiguous=set(); loose=set()
    def register(name,im,is_loose=False):
        icon=normalized(im)
        if name in loose and not is_loose:return
        if name in found and found[name].tobytes()!=icon.tobytes():ambiguous.add(name)
        if is_loose:loose.add(name)
        if name not in found:found[name]=icon
    for p in sorted((game/'media'/'textures').rglob('*.png')):
        k=p.stem.casefold()
        if k in wanted:
            with Image.open(p) as im:register(k,im,True)
    # Loose original icons have priority. Scan non-map pack metadata; decode only pages containing requested names.
    errors=[]
    for p in sorted((game/'media'/'texturepacks').glob('*.pack')):
        if p.name.casefold().startswith(('tiles','terrain','worldmap')):continue
        try:
            for name,im in packed_images(p,wanted-loose):register(name,im)
        except (OSError,ValueError,UnicodeError,struct.error) as e:errors.append(f'{p.name}: {e}')
    # Preserve the exact imported item numbering. Put commonly spawned entries first.
    ordered=list(dict.fromkeys(keys[i] for i in [i for b in buckets for i in b]+list(range(len(rows))) if keys[i] in found and keys[i] not in ambiguous))
    ordered=ordered[:PER_PAGE*MAX_PAGES];slots={k:i+1 for i,k in enumerate(ordered)}
    if not slots:raise ValueError('No matching original icons; existing sidecar unchanged. '+('; '.join(errors[:5])))
    n=(len(slots)+PER_PAGE-1)//PER_PAGE; indexes=[slots.get(k,0) for k in keys]
    data=bytearray(struct.pack('<8s32sII',b'PZIC12\0\0',bytes.fromhex(digest),len(rows),n));data+=struct.pack('<'+'H'*len(rows),*indexes)
    for page in range(n):
        canvas=Image.new('RGBA',(SIZE,SIZE))
        for j,k in enumerate(ordered[page*PER_PAGE:(page+1)*PER_PAGE]):canvas.paste(found[k],(j%16*CELL,j//16*CELL))
        raw=raw_rgba4(canvas);data+=raw+struct.pack('<I',zlib.crc32(raw))
    tmp=out.with_suffix(out.suffix+'.tmp');tmp.write_bytes(data);tmp.replace(out)
    print(f'PASS: {sum(i!=0 for i in indexes)}/{len(rows)} registry items have original artwork; {len(slots)} unique icons; {n} pages. {len(ambiguous)} ambiguous names skipped.')
    for e in errors:print('Skipped pack:',e)
    return indexes,n

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--registry',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('icons1012.pzi'));a=p.parse_args()
    try:make(a.game,json.loads(a.report.read_text(encoding='utf-8-sig')),a.registry,a.output)
    except (OSError,ValueError,KeyError,struct.error) as e:p.error(str(e))
if __name__=='__main__':main()
