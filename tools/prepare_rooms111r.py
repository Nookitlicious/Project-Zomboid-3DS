#!/usr/bin/env python3
"""Recover original room boundaries from the owned PZ261 archive, without repacking World12."""
import argparse, json, os, shutil, struct, sys, tempfile, zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare10 import sections, ENTRY
from prepare265 import exact, inflate, read_at
RECORD=struct.Struct('<II200s')
def masks(blob):
    p=sections(blob); r=p[2].split(); f=p[4].split()
    if r[:3]!=[b'PZROOM1',b'48',b'30'] or len(r)!=2307 or f[0]!=b'PZFLOOR1':raise ValueError('Bad room metadata')
    n=int(f[1]); base=2+5*n
    if not 0<=n<=256 or len(f)!=base+6*2304:raise ValueError('Bad floor metadata')
    rooms=[list(map(int,r[3:]))]+[list(map(int,f[base+2304*(j+3):base+2304*(j+4)])) for j in range(3)]
    result=[bytearray(200) for _ in range(9)]
    total=0
    for z,rm in enumerate(rooms):
        for y in range(30):
            for x in range(30):
                i=y*48+x; v=rm[i]
                if v<0:continue
                # Region boundaries deliberately remain unknown: do not assume IDs are globally unique.
                a=(1 if v==rm[i-48] else 2) if y and rm[i-48]>=0 else 0
                b=(1 if v==rm[i-1] else 2) if x and rm[i-1]>=0 else 0
                if not (a or b):continue
                ci=x//10*3+y//10; j=z*100+(y%10)*10+x%10
                result[ci][j//2]|=(a|(b<<2))<<((j%2)*4);total+=bool(a)+bool(b)
    return result,total

def run(old,world):
    old=old.resolve();world=world.resolve();out=world/'rooms111r'
    if old==world or old in world.parents or world in old.parents:raise ValueError('Separate world roots required')
    full=(world/'full.txt').read_text().split(); ver=(world/'complete.txt').read_text().split(); cells=sorted((old/'cells').glob('*.pzr'))
    if ver[:2]!=['PZ12','2'] or full[:2]!=['PZ12','FULL'] or len(full)!=4 or int(full[2])!=len(cells) or full[2]!=full[3] or not cells:raise ValueError('Matching full worlds required')
    if out.exists():raise ValueError('Room sidecar already exists; keep it or rename it before rebuilding')
    stage=Path(tempfile.mkdtemp(prefix='.rooms111r-',dir=world));count=written=regions=0
    try:
        for j,p in enumerate(cells,1):
            data=bytearray(RECORD.size*900);found=0
            with p.open('rb') as f,(world/'cells'/(p.stem+'.pz10')).open('rb') as w:
                if exact(f,4)!=b'PZR1' or exact(w,4)!=b'PZ12':raise ValueError('Bad cell '+p.name)
                ix=list(ENTRY.iter_unpack(exact(f,1600)));wi=list(ENTRY.iter_unpack(exact(w,14400)))
                for k,(off,n,raw,kind) in enumerate(ix):
                    if kind in (0,2):continue
                    if kind!=1 or off<1604 or not 36<=raw<=2097152 or not 0<n<=2101248:raise ValueError('Bad region index')
                    arr,nn=masks(inflate(read_at(f,off,n),raw));regions+=1;rx,ry=divmod(k,10)
                    for i,m in enumerate(arr):
                        if not any(m):continue
                        mx,my=divmod(i,3);a=(rx*3+mx)*30+ry*3+my
                        if not wi[a][0] or not wi[a][1]:raise ValueError('Missing corresponding World12 chunk')
                        RECORD.pack_into(data,a*RECORD.size,wi[a][3],zlib.crc32(m),m)
                    found+=nn
            if found:(stage/(p.stem+'.pzr')).write_bytes(b'PZR6'+data);written+=1
            count+=found
            if j%25==0 or j==len(cells):print(f'Room scan {j}/{len(cells)} cells | {count} original room edges',flush=True)
        if not count:raise ValueError('No original room relationships recovered')
        report={'source_cells':len(cells),'playable_regions':regions,'room_edges':count,'sidecar_cells':written,'note':'Region seams use existing structural fallback; no world repack.'}
        (stage/'report.json').write_text(json.dumps(report,indent=2));os.rename(stage,out)
        print(json.dumps(report,indent=2));print('PASS: original room boundaries installed; map, chunks, pages and saves untouched.')
        return report
    except BaseException:
        shutil.rmtree(stage,ignore_errors=True);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',required=True,type=Path);p.add_argument('--world',required=True,type=Path);a=p.parse_args()
    try:run(a.original,a.world)
    except (OSError,ValueError,IndexError,struct.error,zlib.error) as e:sys.exit('FAIL: '+str(e))
