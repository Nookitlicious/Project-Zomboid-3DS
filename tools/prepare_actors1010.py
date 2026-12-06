#!/usr/bin/env python3
"""Pack your own locally rendered 128x128 RGBA animation PNGs for optional HD
actors. No copyrighted frames bundled, no models or scripts modified.
manifest.json: list of {actor:0(player)/1(zombie), look:0..7/0..3,
state: numeric character.h state, dir:0..7, frame:0..5, file:'frame.png'}.
Frame anchor: (64,120). 64 total frames, max four extra 512 RGBA4 pages.
"""
import argparse,json,struct,zlib
from pathlib import Path
from PIL import Image
from prepare_visuals1010 import raw_rgba4

def build(manifest,out,compact=False):
    size=64 if compact else 128; dim=size*4; limit=128 if compact else 64
    rows=json.loads(manifest.read_text(encoding='utf8'))
    if not isinstance(rows,list) or not 1<=len(rows)<=limit:raise ValueError('Frame count exceeds selected pack limit')
    frames=[];seen=set();pages=[]
    for row in sorted(rows,key=lambda r:tuple(r[k] for k in ('actor','look','state','dir','frame'))):
        key=tuple(row[k] for k in ('actor','look','state','dir','frame'));actor,look,state,d,k=key
        if not all(type(v)==int for v in key) or actor not in (0,1) or not 0<=look<(4 if actor else 8) or not 0<=state<(39 if compact else 34) or not 0<=d<8 or not 0<=k<6 or key in seen or (k and (*key[:4],k-1) not in seen):raise ValueError('Invalid frame or missing predecessor')
        f=(manifest.parent/row['file']).resolve()
        if manifest.parent.resolve() not in f.parents:raise ValueError('Frame must be inside source directory')
        with Image.open(f) as img:
            if img.size!=(size,size):raise ValueError('Provide actual frame dimensions; no automatic upscaling')
            img=img.convert('RGBA')
        i=len(frames);p=i//16;x=i%4;y=i//4%4
        if p==len(pages):pages.append(Image.new('RGBA',(dim,dim)))
        pages[p].paste(img,(x*size,y*size));frames.append(bytes((*key,p,x,y)));seen.add(key)
    data=struct.pack('<8sII',b'PZHD2\0\0\0' if compact else b'PZHD1\0\0\0',len(pages),len(frames))+b''.join(frames)
    for im in pages:
        raw=raw_rgba4(im);data+=raw+struct.pack('<I',zlib.crc32(raw))
    out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix(out.suffix+'.tmp');tmp.write_bytes(data);tmp.replace(out)
    print(f'PASS: {len(frames)} original rendered frames / {len(pages)} extra texture pages. 3DS uses original art if memory is insufficient.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--output',type=Path,default=Path('actors1010.pzh'));p.add_argument('--compact',action='store_true',help='64x64 frames, up to 128, anchor (32,60)');a=p.parse_args()
    try:build(a.manifest,a.output,a.compact)
    except (OSError,ValueError,TypeError,KeyError) as e:p.error(str(e))
