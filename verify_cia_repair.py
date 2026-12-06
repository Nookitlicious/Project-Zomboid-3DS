#!/usr/bin/env python3
"""Inspect single-content, unencrypted homebrew CIA. Not signature/hardware validation."""
import argparse, hashlib, struct, sys
from pathlib import Path

def require(ok, message):
    if not ok: raise ValueError(message)
def le(b,o,n=4): return int.from_bytes(b[o:o+n],'little')
def be(b,o,n=4): return int.from_bytes(b[o:o+n],'big')
def align(n,a=64): return (n+a-1)//a*a
def digest(b): return hashlib.sha256(b).digest()
TITLE=0x000400000F5A1200

def elf_segments(elf):
    require(len(elf)>=52 and elf[:6]==b'\x7fELF\x01\x01' and le(elf,18,2)==40 and le(elf,16,2)==2,'Expected executable ARM ELF32')
    ph,sz,n=le(elf,28),le(elf,42,2),le(elf,44,2)
    require(sz>=32 and ph+sz*n<=len(elf),'ELF program headers truncated')
    seg=[]
    for i in range(n):
        typ,off,addr,_,fs,ms,flags,_=struct.unpack_from('<8I',elf,ph+i*sz)
        if typ==1:
            require(fs<=ms and off+fs<=len(elf),'Invalid ELF LOAD')
            seg.append((addr,fs,ms,flags,elf[off:off+fs]))
    require(len(seg)==3 and [s[3] for s in seg]==[5,4,6] and le(elf,24)==seg[0][0]==0x100000,'Unexpected native ELF layout')
    return seg

def smdh(b):
    require(len(b)==0x36c0 and b[:4]==b'SMDH' and le(b,4,2)==0,'Invalid SMDH header or size')
    require(le(b,0x2018)&0x7f,'No supported SMDH region')
    require(le(b,0x2028)&1,'SMDH not visible')
    for o,n in [(8,128),(136,256),(392,128)]:
        b[o:o+n].decode('utf-16le')
    require(any(b[0x2040:0x24c0]) and any(b[0x24c0:]),'Blank SMDH icon')

def inspect(b,elf=None,expected_icon=None,expected_banner=None,strict=False):
    require(len(b)>=0x2020,'Truncated CIA')
    h,kind,ver,cert,ticket,tmd,meta,content=struct.unpack_from('<IHHIIIIQ',b)
    require(h==0x2020 and kind==0 and all((cert,ticket,tmd,content)),'Invalid CIA header')
    to=align(align(align(h)+cert)+ticket); co=align(to+tmd); end=co+content
    require(end<=len(b) and (not meta or align(end)+meta<=len(b)),'CIA sections out of bounds')
    sig={0x10000:0x240,0x10001:0x140,0x10002:0x80,0x10003:0x240,0x10004:0x140,0x10005:0x80}.get(be(b,to))
    require(sig is not None and tmd>=sig+0x9f4,'Invalid/truncated TMD')
    tb=to+sig; require(be(b,tb+0x4c,8)==TITLE,'Unexpected TMD title ID')
    require(be(b,tb+0x9e,2)==1,'Expected one TMD content record')
    rec=tb+0x9c4
    require(be(b,rec+4,2)==0 and not (be(b,rec+6,2)&1),'Expected unencrypted content index 0')
    n=be(b,rec+8,8); require(n==content,'TMD/CIA content length mismatch')
    c=b[co:co+n]; require(digest(c)==b[rec+16:rec+48],'TMD content SHA256 mismatch')
    require(len(c)>=0xa00 and c[0x100:0x104]==b'NCCH','Missing NCCH')
    require(le(c,0x108,8)==TITLE and le(c,0x118,8)==TITLE,'NCCH title mismatch')
    unit=512<<c[0x18e]; require(unit<=65536 and le(c,0x104)*unit==len(c),'NCCH media size mismatch')
    require(c[0x18f]&4,'NCCH encryption not disabled')
    ehsize=le(c,0x180); require(ehsize==0x400,'Unexpected exheader size')
    eh=c[0x200:0x600]; require(digest(eh)==c[0x160:0x180],'Exheader SHA256 mismatch')
    eo,es,hs=[le(c,o)*unit for o in (0x1a0,0x1a4,0x1a8)]
    require(eo>=0xa00 and es>=512 and 512<=hs<=es and eo+es<=len(c),'Invalid ExeFS bounds')
    ex=c[eo:eo+es]; require(digest(ex[:hs])==c[0x1c0:0x1e0],'ExeFS superblock hash mismatch')
    files={}; ranges=[]
    for i in range(10):
        o=i*16; raw=ex[o:o+8]
        if not any(raw): continue
        name=raw.rstrip(b'\0').decode('ascii'); start=512+le(ex,o+8); size=le(ex,o+12)
        require(name not in files and size>0 and start+size<=len(ex),'Invalid ExeFS entry '+name)
        require(all(start+size<=a or start>=z for a,z in ranges),'Overlapping ExeFS entries')
        ranges.append((start,start+size)); data=ex[start:start+size]
        require(digest(data)==ex[0x1e0-32*i:0x200-32*i],'ExeFS file hash mismatch: '+name)
        files[name]=data
    require('.code' in files and 'icon' in files,'Missing executable or icon')
    smdh(files['icon'])
    if expected_icon is not None: require(files['icon']==expected_icon,'Packaged icon differs from generated SMDH')
    if expected_banner is not None: require(files.get('banner')==expected_banner,'Packaged banner differs from generated banner')
    if 'banner' in files: require(files['banner'][:4]==b'CBMD','Invalid banner magic')
    if meta:
        m=b[align(end):align(end)+meta]
        require(len(m)>=0x400,'Truncated CIA metadata')
        if len(m)>=0x3ac0 and m[0x400:0x404]==b'SMDH':
            require(m[0x400:0x3ac0]==files['icon'],'CIA metadata icon differs from ExeFS icon')
        elif strict: raise ValueError('CIA meta present but missing valid SMDH')
    compressed=bool(eh[0xd]&1)
    print('Title:',hex(TITLE),'code compression:',compressed,'CIA meta bytes:',meta)
    print('ExeFS:',', '.join(f'{k}={len(v)} bytes' for k,v in files.items()))
    print('Exheader stack:',hex(le(eh,0x1c)),'BSS:',hex(le(eh,0x3c)))
    if strict: require(not compressed and 'banner' in files,'Repair requires uncompressed code and banner')
    if elf is not None:
        seg=elf_segments(elf); cursor=0
        for (addr,fs,ms,flags,data),off in zip(seg,(0x10,0x20,0x30)):
            ea,pages,size=struct.unpack_from('<III',eh,off)
            require(ea==addr and pages>0 and size>=fs and pages*4096>=fs,'ELF/exheader code set mismatch')
            if not compressed:
                require(files['.code'][cursor:cursor+fs]==data,'Packaged code differs from ELF at '+hex(addr))
            cursor+=pages*4096
        if not compressed: print('PASS: all three file-backed ELF segments match packaged code')
        else: print('NOTE: compressed code not compared byte-for-byte')
    print('PASS: CIA/NCCH/ExeFS bounds, content and file hashes, metadata. Not a hardware launch test.')
    return files

def main():
    p=argparse.ArgumentParser(); p.add_argument('cia',type=Path); p.add_argument('--elf',type=Path); p.add_argument('--icon',type=Path); p.add_argument('--banner',type=Path); p.add_argument('--strict',action='store_true'); a=p.parse_args()
    try: inspect(a.cia.read_bytes(),*(q.read_bytes() if q else None for q in (a.elf,a.icon,a.banner)),strict=a.strict)
    except (ValueError,OSError,struct.error,UnicodeError) as e: sys.exit('FAIL: '+str(e))
if __name__=='__main__': main()
