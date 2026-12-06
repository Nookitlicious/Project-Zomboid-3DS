#!/usr/bin/env python3
"""Recover explicitly exported ground fence edges, without repacking World12."""
import argparse, hashlib, json, os, struct, sys, zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare10 import sections, ENTRY
from prepare265 import exact, inflate, read_at
RECORD=struct.Struct('<II25s')
def region_masks(blob):
    parts=sections(blob); words=parts[5].split()
    if not words or words[0]!=b'PZEDGE1':raise ValueError('Missing PZEDGE1 interaction section')
    n=int(words[1]);
    if not 0<=n<=4608 or len(words)!=2+n*2:raise ValueError('Invalid edge count')
    col=parts[1].split(); grid=list(map(int,col[4:]));
    if col[0]!=b'PZCOL2' or len(grid)!=2304 or any(v<0 or v>31 for v in grid):raise ValueError('Invalid collision section')
    masks=[bytearray(25) for _ in range(9)]; seen=set(); count=0
    for i in range(n):
        edge,k=map(int,words[2+2*i:4+2*i]);
        if not 0<=edge<4608 or k not in (1,2) or edge in seen:raise ValueError('Invalid or duplicate edge')
        seen.add(edge); cell,o=divmod(edge,2); y,x=divmod(cell,48)
        if k!=2 or x>=30 or y>=30:continue
        # Owner tile has the N/W barrier. Neighbor may lie in the previous region.
        if grid[cell]&4 or not grid[cell]&(1<<o) or grid[cell]&(8<<o):continue
        if (x if o else y)>0 and grid[cell-(1 if o else 48)]&4:continue
        ci=(x//10)*3+y//10; b=2*((y%10)*10+x%10)+o
        masks[ci][b//8]|=1<<(b%8);count+=1
    return masks,count

def run(old,world):
    old=old.resolve();world=world.resolve();out=world/'fences1015'
    if old==world or old in world.parents:raise ValueError('Separate original and World12 roots required')
    tag,ver,*_= (world/'complete.txt').read_text().split(); full=(world/'full.txt').read_text().split()
    cells=sorted((old/'cells').glob('*.pzr'))
    if tag!='PZ12' or ver!='2' or full[:2]!=['PZ12','FULL'] or int(full[2])!=len(cells) or full[2]!=full[3]:raise ValueError('Full original and converted worlds must match')
    out.mkdir(exist_ok=True); marker=out/'report.json';marker.unlink(missing_ok=True)
    count=written=regions=0
    for j,p in enumerate(cells,1):
        cx,cy=map(int,p.stem.split('_'));target=out/(p.stem+'.pzf'); tmp=target.with_suffix('.tmp'); data=bytearray(RECORD.size*900); found=0
        with p.open('rb') as f,(world/'cells'/(p.stem+'.pz10')).open('rb') as w:
            if exact(f,4)!=b'PZR1' or exact(w,4)!=b'PZ12':raise ValueError('Invalid cell '+p.name)
            ix=list(ENTRY.iter_unpack(exact(f,1600))); wi=list(ENTRY.iter_unpack(exact(w,14400)))
            for k,(off,n,raw,kind) in enumerate(ix):
                if kind==0 or kind==2:continue
                if kind!=1 or off<1604 or not 36<=raw<=2097152 or not 0<n<=2101248:raise ValueError('Invalid source index')
                masks,num=region_masks(inflate(read_at(f,off,n),raw));regions+=1;rx,ry=divmod(k,10)
                for i,m in enumerate(masks):
                    if not any(m):continue
                    mx,my=divmod(i,3); a=(rx*3+mx)*30+ry*3+my
                    if not wi[a][0] or not wi[a][1]:raise ValueError('Missing corresponding World12 chunk')
                    RECORD.pack_into(data,a*RECORD.size,wi[a][3],zlib.crc32(m),m)
                found+=num
        if found:
            tmp.write_bytes(b'PZF5'+data);os.replace(tmp,target);written+=1
        else:target.unlink(missing_ok=True)
        count+=found
        if j%25==0 or j==len(cells):print(f'Fence scan {j}/{len(cells)} cells | {count} marked edges',flush=True)
    report={'source_cells':len(cells),'playable_regions':regions,'fence_edges':count,'sidecar_cells':written,'note':'Only original marked fences; height/material not encoded.'}
    tmp=marker.with_suffix('.tmp');tmp.write_text(json.dumps(report,indent=2));os.replace(tmp,marker)
    print(json.dumps(report,indent=2));print('World12 chunks/pages, original archive and saves unchanged.')
    if not count:print('WARNING: no marked fences recovered; tall/metal coverage cannot be confirmed.')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',required=True,type=Path);p.add_argument('--world',required=True,type=Path);a=p.parse_args()
    try:run(a.original,a.world)
    except (OSError,ValueError,IndexError,struct.error,zlib.error) as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
