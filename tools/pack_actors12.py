#!/usr/bin/env python3
"""Pack locally rendered 64x64 PNGs; no original assets are shipped.
Manifest uses the same fields as prepare_actors1010.py. All frames of a clip
stay on one page, so animation playback never needs per-frame I/O.
"""
import argparse, itertools, json, struct, zlib
from pathlib import Path
KEY=('actor','look','state','dir','frame')
def pack(manifest,out):
    from PIL import Image
    from prepare_visuals1010 import raw_rgba4
    rows=json.loads(manifest.read_text(encoding='utf-8-sig'))
    if not isinstance(rows,list) or not 1<=len(rows)<=32768:raise ValueError('Expected 1..32768 frame rows')
    checked=[];seen=set()
    for row in rows:
        key=tuple(row[k] for k in KEY);a,l,s,d,k=key
        if not all(type(v)==int for v in key) or a not in (0,1) or not 0<=l<(8 if a else 32) or not 0<=s<39 or not 0<=d<8 or not 0<=k<6 or key in seen:raise ValueError('Invalid or duplicate frame')
        file=(manifest.parent/row['file']).resolve()
        if manifest.parent.resolve() not in file.parents:raise ValueError('Frame path escapes manifest directory')
        seen.add(key);checked.append((key,file))
    # Group related directions/poses on the same page, with complete clips kept together.
    groups=[]
    for _,group in itertools.groupby(sorted(checked),key=lambda x:x[0][:4]):
        clip=list(group)
        if [k[4] for k,_ in clip]!=list(range(len(clip))):raise ValueError('Missing clip predecessor')
        groups.append(clip)
    groups.sort(key=lambda g:(g[0][0][0],g[0][0][1],g[0][0][3],g[0][0][2]))
    pages=[]
    for clip in groups:
        if not pages or len(pages[-1])+len(clip)>16:pages.append([])
        pages[-1].extend(clip)
    if len(pages)>4096:raise ValueError('Too many atlas pages')
    records=[]
    for i,page in enumerate(pages):
        for pos,(key,_) in enumerate(page):records.append((key,struct.pack('<5BH2B',*key,i,pos%4,pos//4)))
    out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_name(out.name+'.tmp')
    try:
        with tmp.open('wb') as f:
            f.write(struct.pack('<8sII',b'PZHD3\0\0\0',len(pages),len(records)));f.write(b''.join(row for _,row in sorted(records)))
            for page in pages:
                im=Image.new('RGBA',(256,256))
                for pos,(_,file) in enumerate(page):
                    with Image.open(file) as frame:
                        if frame.size!=(64,64):raise ValueError('Expected 64x64 rendered frame')
                        im.paste(frame.convert('RGBA'),(pos%4*64,pos//4*64))
                raw=raw_rgba4(im);f.write(raw);f.write(struct.pack('<I',zlib.crc32(raw)))
        tmp.replace(out)
    finally:
        if tmp.exists():tmp.unlink()
    print(f'PASS: {len(records)} frames, {len(pages)} pages')
def verify(path,expanded=False,custom=False):
    with path.open('rb') as f:
        h=f.read(16)
        if len(h)!=16:raise ValueError('Truncated header')
        magic,p,n=struct.unpack('<8sII',h)
        if magic!=b'PZHD3\0\0\0' or not 1<=p<=(8192 if custom else 4096) or not 1<=n<=min(98304 if custom else 32768,p*16):raise ValueError('Invalid actor atlas header')
        seen=set();prev=None;lastpage=None;coverage={}
        for _ in range(n):
            data=f.read(9)
            if len(data)!=9:raise ValueError('Truncated frame index')
            a,l,s,d,k,page,x,y=struct.unpack('<5BH2B',data);key=a,l,s,d,k;cell=page,x,y
            if a not in (0,1) or l>=(8 if a else 96 if custom else 32) or s>=39 or d>=8 or k>=6 or page>=p or x>=4 or y>=4 or (prev is not None and key<=prev) or cell in seen or (k and (prev!=(*key[:4],k-1) or lastpage!=page)):raise ValueError('Invalid frame index')
            seen.add(cell);prev=key;lastpage=page;coverage[key[:4]]=k+1
        for _ in range(p):
            raw=f.read(131072);crc=f.read(4)
            if len(raw)!=131072 or len(crc)!=4 or zlib.crc32(raw)!=struct.unpack('<I',crc)[0]:raise ValueError('Invalid page CRC')
        if f.read(1):raise ValueError('Unexpected trailing bytes')
    if expanded:
        required=[(a,l,s,d) for a,looks,states in ((0,range(8),(0,1,2,3,4,9)),(1,range(8),(0,1))) for l in looks for s in states for d in range(8)]
        missing=[k for k in required if coverage.get(k,0)<(6 if k[2] in (1,2,4,9) else 1)]
        if missing:raise ValueError(f'Expanded atlas missing {len(missing)} required original clips; first: {missing[0]}')
    print(f'PASS: actor atlas verified ({n} frames, {p} pages)')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path,nargs='?');p.add_argument('--output',type=Path,default=Path('actors12.pzh'));p.add_argument('--verify',type=Path);p.add_argument('--require-expanded',action='store_true');a=p.parse_args()
    try:
        if a.verify:verify(a.verify,a.require_expanded)
        elif a.manifest:pack(a.manifest,a.output);verify(a.output,a.require_expanded)
        else:p.error('Supply manifest or --verify')
    except (OSError,ValueError,KeyError,TypeError) as e:p.error(str(e))
