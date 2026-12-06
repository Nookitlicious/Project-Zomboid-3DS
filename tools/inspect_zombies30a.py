#!/usr/bin/env python3
"""Read existing PZHD3 zombie idle/walk pixels; never rewrite the atlas.
A small opaque silhouette may indicate a bad baked frame, not a depth bug.
"""
import argparse,json,struct,zlib
from pathlib import Path
from PIL import Image,ImageDraw
PAGE=131072

def cell(raw,cx,cy):
    im=Image.new('RGBA',(64,64));pixels=[]
    for y in range(cy*64,(cy+1)*64):
        for x in range(cx*64,(cx+1)*64):
            p=((y//8)*32+x//8)*64+((x&1)|((y&1)<<1)|((x&2)<<1)|((y&2)<<2)|((x&4)<<2)|((y&4)<<3))
            v=raw[2*p]|raw[2*p+1]<<8
            pixels.append(tuple(((v>>s)&15)*17 for s in (12,8,4,0)))
    im.putdata(pixels);return im

def inspect(path,out):
    out.mkdir(parents=True,exist_ok=True);rows=[];frames={};last=-1;raw=None
    with path.open('rb') as f:
        magic,p,n=struct.unpack('<8sII',f.read(16))
        if magic!=b'PZHD3\0\0\0' or not 1<=p<=8192 or not 1<=n<=98304:raise ValueError('Invalid PZHD3 header')
        index=[]
        for i in range(n):
            a,l,s,d,k,page,x,y=struct.unpack('<5BH2B',f.read(9))
            if a==1 and s in (0,1):
                if l>=8 or d>=8 or k>=6 or page>=p or x>=4 or y>=4:raise ValueError('Invalid zombie frame row')
                index.append((page,a,l,s,d,k,x,y))
        for page,a,l,s,d,k,x,y in sorted(index):
            if page!=last:
                f.seek(16+9*n+page*(PAGE+4));raw=f.read(PAGE);crc=f.read(4)
                if len(raw)!=PAGE or len(crc)!=4 or zlib.crc32(raw)!=struct.unpack('<I',crc)[0]:raise ValueError(f'Bad page {page}')
                last=page
            im=cell(raw,x,y);alpha=im.getchannel('A');box=alpha.point(lambda v:255 if v>=68 else 0).getbbox();opaque=sum(v>=68 for v in alpha.getdata())
            h=0 if box is None else box[3]-box[1]
            rows.append(dict(look=l,state=s,direction=d,frame=k,page=page,height=h,opaque_pixels=opaque,bbox=box));frames[l,s,d,k]=im
    flagged=[]
    for r in rows:
        group=[q for q in rows if (q['look'],q['state'],q['direction'])==(r['look'],r['state'],r['direction'])]
        ref=max(q['height'] for q in group);area=max(q['opaque_pixels'] for q in group)
        if r['height']<20 or r['height']<ref*.58 or r['opaque_pixels']<area*.25:flagged.append(r)
    for l in sorted({r['look'] for r in rows}):
        sheet=Image.new('RGB',(6*80+90,16*78+25),(48,49,50));draw=ImageDraw.Draw(sheet)
        draw.text((5,5),f'Zombie look {l}: idle / walk (atlas direction)',fill='white')
        for s in range(2):
            for d in range(8):
                y=25+(s*8+d)*78;draw.text((5,y+25),f'{"idle" if s==0 else "walk"} d{d}',fill='white')
                for k in range(6):
                    im=frames.get((l,s,d,k));x=90+k*80
                    if im is not None:sheet.paste(im,(x,y),im)
                    if any((r['look'],r['state'],r['direction'],r['frame'])==(l,s,d,k) for r in flagged):draw.rectangle((x,y,x+63,y+63),outline='red',width=2)
        sheet.save(out/f'zombie-look-{l}.png')
    report=dict(atlas=str(path),checked_frames=len(rows),flagged_frames=len(flagged),suspects=flagged,note='Heuristic silhouette checks only; normal poses can be flagged. Sheets show raw baked frames without world layering.')
    (out/'zombie-atlas-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'Checked {len(rows)} zombie frames; {len(flagged)} silhouette suspects. Report: {out / "zombie-atlas-report.json"}')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--atlas',type=Path);p.add_argument('--output',type=Path,default=Path('zombie30a-diagnostics'));a=p.parse_args();atlas=a.atlas or (Path('actors25.pzh') if Path('actors25.pzh').is_file() else Path('actors12.pzh'))
    try:inspect(atlas,a.output)
    except (ValueError,OSError,struct.error) as e:p.error(str(e))
