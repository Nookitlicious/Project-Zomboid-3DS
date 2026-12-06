from pathlib import Path
import tempfile, struct, zlib, sys, subprocess, os, hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.prepare_fences1015 import run,region_masks,RECORD
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
 p=Path(d);old=p/'old';world=p/'world';(old/'cells').mkdir(parents=True);(world/'cells').mkdir(parents=True)
 grid=[0]*2304;grid[48*2+10]=2;grid[48*3+10]=2;grid[48*4+10]=2|16;grid[48*5+10]=2;grid[48*5+9]=4
 edges=[((48*2+10)*2+1,2),((48*3+10)*2+1,1),((48*4+10)*2+1,2),((48*5+10)*2+1,2)]
 parts=[b'a',('PZCOL2 1 1 1 '+' '.join(map(str,grid))).encode(),b'a',b'a',b'a',('PZEDGE1 4 '+' '.join(f'{i} {k}' for i,k in edges)).encode(),b'a',b'a',b'a']
 blob=struct.pack('<9I',*map(len,parts))+b''.join(parts);m,n=region_masks(blob);assert n==1 and m[3][41//8]&(1<<(41%8))
 comp=zlib.compress(blob);(old/'cells/0_0.pzr').write_bytes(b'PZR1'+struct.pack('<IIII',1604,len(comp),len(blob),1)+bytes(99*16)+comp)
 (world/'complete.txt').write_text('PZ12 2 1 10 2 9\n');(world/'full.txt').write_text('PZ12 FULL 1 1\n');ix=bytearray(14400);struct.pack_into('<IIII',ix,30*16,14404,1,2404,0x12345678);(world/'cells/0_0.pz10').write_bytes(b'PZ12'+ix+b'x')
 before={f:hashlib.sha256(f.read_bytes()).digest() for f in list(old.rglob('*.pzr'))+list(world.rglob('*.pz10'))};report=run(old,world);assert report['fence_edges']==1
 assert all(hashlib.sha256(f.read_bytes()).digest()==v for f,v in before.items());out=world/'fences1015/0_0.pzf';raw=out.read_bytes();crc,check,mask=RECORD.unpack_from(raw,4+30*33);assert crc==0x12345678 and zlib.crc32(mask)==check
 c=p/'test.c';c.write_text('''#include <assert.h>\n#include "world10.h"\nstatic W10Chunk c;int main(){c.grid[20]=2;w15_fences("world/",1,0,0x12345678,&c);assert(c.fences[5]&2);w15_fences("world/",1,0,0,&c);assert(!c.fences[5]);c.grid[20]=18;w15_fences("world/",1,0,0x12345678,&c);assert(!c.fences[5]);c.grid[20]=2;FILE *f=fopen("world/fences1015/0_0.pzf","r+b");assert(f);fseek(f,4+30*33+8+5,SEEK_SET);fputc(0,f);fclose(f);w15_fences("world/",1,0,0x12345678,&c);assert(!c.fences[5]);return 0;}''')
 exe=p/'test';subprocess.run([os.environ.get('HOST_CC','gcc'),'-std=c11','-I'+str(ROOT/'source'),str(c),'-lz','-lm','-o',str(exe)],check=True);subprocess.run([str(exe)],cwd=p,check=True)
print('PASS: fence sidecar generation, original data unchanged, marked edges only, CRC mismatch/corruption and door rejected')
