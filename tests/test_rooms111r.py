from pathlib import Path
import tempfile, struct, zlib, sys, subprocess, hashlib, os
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from prepare_rooms111r import masks,run,RECORD

def snap(p):return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
def region():
    rm=[-1]*2304;rm[48+1]=10;rm[48+2]=10;rm[48+3]=11;rm[48*2+1]=10
    upper=[-1]*2304;upper[48+1]=17;upper[48+2]=18
    nums=lambda v:' '.join(map(str,v)).encode()
    p=[b'placeholder',b'placeholder',b'PZROOM1 48 30\n'+nums(rm),b'placeholder',b'PZFLOOR1 0\n'+nums([0]*(3*2304)+upper+[-1]*(2*2304)),b'placeholder',b'placeholder',b'placeholder',b'placeholder']
    return struct.pack('<9I',*map(len,p))+b''.join(p)
blob=region();arr,n=masks(blob);assert n==4
assert (arr[0][12//2]>>0)&15==4 # west same
assert (arr[0][13//2]>>4)&15==8 # west different
assert (arr[0][21//2]>>4)&15==1 # north same
assert (arr[0][112//2]>>0)&15==8 # upstairs distinct
with tempfile.TemporaryDirectory() as d:
    p=Path(d);old=p/'old';world=p/'world';(old/'cells').mkdir(parents=True);(world/'cells').mkdir(parents=True)
    (world/'complete.txt').write_text('PZ12 2 1 0 0 1\n');(world/'full.txt').write_text('PZ12 FULL 1 1\n')
    comp=zlib.compress(blob);(old/'cells/0_0.pzr').write_bytes(b'PZR1'+struct.pack('<IIII',1604,len(comp),len(blob),1)+bytes(99*16)+comp)
    (world/'cells/0_0.pz10').write_bytes(b'PZ12'+struct.pack('<IIII',14404,1,2404,1234)+bytes(899*16)+b'x')
    before=snap(world);orig=snap(old);r=run(old,world);assert r['room_edges']==4;assert orig==snap(old);assert all(snap(world)[k]==v for k,v in before.items())
    c=p/'read.c';c.write_text('''#include "world10.h"\n#include <assert.h>\nstatic W10Chunk c;int main(void){w111r_rooms("world/",0,0,1234,&c);assert((c.room_edges[6]&15)==4);memset(c.room_edges,0,200);w111r_rooms("world/",0,0,1235,&c);assert(c.room_edges[6]==0);return 0;}''')
    exe=p/'read';subprocess.run([os.environ.get('HOST_CC','gcc'),'-std=c11','-I'+str(ROOT/'source'),str(c),'-lz','-lm','-o',str(exe)],check=True);subprocess.run([str(exe)],cwd=p,check=True)
    try:run(old,world)
    except ValueError:pass
    else:raise AssertionError('Repeated conversion not rejected')
print('PASS: original room boundaries, floor isolation, native CRC check, no map changes, repeat protection')
