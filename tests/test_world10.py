from pathlib import Path
import tempfile, struct, zlib, sys, subprocess, os, json, hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prepare10
ROOT=Path(__file__).resolve().parents[1]

def write_world(root):
    root.mkdir();(root/'cells').mkdir();(root/'complete.json').write_text('{}');(root/'start.txt').write_text('9 0\n')
    sprites=[bytes([180,40,80,255])*64*32,bytes([20,190,70,255])*20*35]
    blob=bytearray();idx=bytearray(struct.pack('<4sI',b'PZS1',2))
    for s in sprites:
        c=zlib.compress(s);idx+=struct.pack('<II',len(blob),len(c));blob+=c
    (root/'sprites.idx').write_bytes(idx);(root/'sprites.bin').write_bytes(blob)
    ids=[bytes([i])*16 for i in (1,2)];recipes=[struct.pack('<HHHHI',1,1,64,32,1)+struct.pack('<HHHHI',90,90,20,35,2),struct.pack('<HHHHI',100,100,64,32,1)+struct.pack('<HHHHI',200,200,20,35,2)]
    (root/'atlases.idx').write_bytes(struct.pack('<4sI',b'PZT1',2)+b''.join(struct.pack('<16sII',i,sum(map(len,recipes[:k])),len(recipes[k])) for k,i in enumerate(ids)));(root/'atlases.bin').write_bytes(b''.join(recipes))
    def region(k,blocked=False):
        u,v=((1,1),(100,100))[k];a,b=((90,90),(200,200))[k];rows=[f'{x} {y} 0 {u} {v} 64 32 -32 -16 0 0 1' for x in range(30) for y in range(30)];rows.append(f'0 0 0 {a} {b} 20 35 -10 -30 0 0 2');rows.append(f'0 0 0 {u} {v} 64 32 -32 -16 0 1 1')
        grid=[4 if blocked or x>=30 or y>=30 else 0 for y in range(48) for x in range(48)];grid[48*2]=2 if not blocked else 4
        parts=[('PZ3D4 1 '+str(len(rows))+'\n'+'\n'.join(rows)+'\n').encode(),('PZCOL2 1 '+('-1 -1' if blocked else '28 1')+'\n'+' '.join(map(str,grid))).encode()]+[(b'PZROOM1 48 30\n'+b' '.join([b'-1']*2304)),b'placeholder',(b'PZFLOOR1 1\n0 1 1 1 2\n'+b' '.join([b'0']*(3*2304))+b'\n'+b' '.join([b'-1']*(3*2304))),b'placeholder',b'PZFIX1 1\n2 1 0 1\n0 0 0 0 0',b'PZFURN2 1\n3 1 1 0',ids[k].hex().encode()]
        return struct.pack('<9I',*map(len,parts))+b''.join(parts)
    for cx,entries in [(0,[(90,region(0),1)]),(1,[(0,region(1),1),(10,region(1,True),2)])]:
        ix=[(0,0,0,0)]*100; data=bytearray(b'PZR1'+bytes(1600))
        for k,b,kind in entries:
            comp=zlib.compress(b);ix[k]=(len(data),len(comp),len(b),kind);data+=comp
        data[4:1604]=b''.join(struct.pack('<IIII',*e) for e in ix);(root/'cells'/f'{cx}_0.pzr').write_bytes(data)

def snap(p):return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
with tempfile.TemporaryDirectory() as d:
    p=Path(d);old=p/'world261';out=p/'world10';write_world(old);original=snap(old)
    assert prepare10.run(old,out,0)==(9,1);assert original==snap(old)
    assert prepare10.run(old,out)==(27,1);assert original==snap(old)
    old_data=snap(out);assert prepare10.run(old,out)==(27,1);assert old_data==snap(out)
    worker=p/'worker';subprocess.run([os.environ.get('HOST_CC','gcc'),'-std=c11','-O2','-I'+str(ROOT/'tests/mock'),str(ROOT/'tests/worker10.c'),'-lz','-lm','-pthread','-o',str(worker)],check=True);subprocess.run([str(worker)],cwd=p,check=True)
    c=p/'test.c';c.write_text(r'''
#include <assert.h>
#include "world10.h"
static W10Chunk cache[4];static W10Scratch scratch;static unsigned char page[W10_PAGE_BYTES];
int main(void){W10Info i;assert(w10_info("world10/",&i)&&i.x==298&&i.y==1&&i.pages==1&&i.chunks==27);
 assert(w10_read_chunk("world10/",29,0,i.pages,&cache[0],&scratch)==1);cache[0].x=29;cache[0].state=2;
 assert(w10_read_chunk("world10/",30,0,i.pages,&cache[1],&scratch)==1);cache[1].x=30;cache[1].state=2;
 assert(cache[0].n==100&&cache[1].n==102);assert(cache[0].tiles[0].page==cache[1].tiles[0].page&&cache[0].tiles[0].u==cache[1].tiles[0].u&&cache[0].tiles[0].v==cache[1].tiles[0].v);
 assert(w10_read_page("world10/",0,page));W10Tile t=cache[0].tiles[0];unsigned x=t.u,y=t.v;unsigned m=(x&1)|((y&1)<<1)|((x&2)<<1)|((y&2)<<2)|((x&4)<<2)|((y&4)<<3);unsigned pos=((y/8)*64+x/8)*64+m;assert(w10_u16(page+pos*2)==0xb25f);
 double x1=299.8,y1=1.5;assert(w10_move(cache,4,&x1,&y1,.6f,0)==0&&x1>300);assert(w10_move(cache,4,&x1,&y1,-.6f,0)==0&&x1<300);
 x1=299.8;y1=2.5;assert(w10_move(cache,4,&x1,&y1,.6f,0)==1&&x1<300);
 x1=299.8;y1=1.5;cache[1].state=1;assert(w10_move(cache,4,&x1,&y1,.6f,0)==1&&x1<300);cache[1].state=2;
 assert(w10_read_chunk("world10/",33,0,i.pages,&cache[2],&scratch)==1);cache[2].state=2;cache[2].x=33;assert(w10_flag(cache,4,330,0)&4);assert(w10_read_chunk("world10/",34,6,i.pages,&cache[3],&scratch)==0);
 assert(!w10_tile_visible(0,300.5,0.5,310,0)&&w10_tile_visible(1,300.5,0.5,310,0));assert(w10_chunk_score(31,0,305,5,1,0)<w10_chunk_score(29,0,305,5,1,0));
 FILE *f=fopen("world10/pages/00000.pzt","r+b");assert(f);assert(!fseek(f,20,SEEK_SET));int v=fgetc(f);assert(!fseek(f,20,SEEK_SET));fputc(v^1,f);fclose(f);assert(!w10_read_page("world10/",0,page));
 f=fopen("world10/cells/1_0.pz10","r+b");assert(f);unsigned char e[16];assert(w10_read(f,4,e,16));assert(!fseek(f,w10_u32(e),SEEK_SET));fputc(0,f);fclose(f);assert(w10_read_chunk("world10/",30,0,i.pages,&cache[1],&scratch)==-1);
 puts("PASS: shared atlas pixel, 10x10 cross-cell movement, walls, missing chunks, blocked terrain, render radius, corrupted assets");return 0;}
''')
    exe=p/'test';subprocess.run([os.environ.get('HOST_CC','gcc'),'-std=c11','-O2','-I'+str(ROOT/'source'),str(c),'-lz','-lm','-o',str(exe)],check=True);subprocess.run([str(exe)],cwd=p,check=True)
    assert original==snap(old)
print('PASS: converter, resumability, old world integrity and native-format host reader')
