"""Read an embedded ZIP directly from a bounded executable region, no temporary ZIP."""
import hashlib, io, os, struct, shutil
from pathlib import Path
from types import SimpleNamespace
COOKIE=struct.Struct('!8sIIII64s')
MAGIC=b'MEI\x0c\x0b\x0a\x0b\x0e'
FOOT=struct.Struct('<16sQQ32s')
TAG=b'PZ3DS-ALPHA-ZIP1'
BLOCK=1024*1024

def pkg_start(f):
    f.seek(0,2); end=f.tell(); f.seek(-COOKIE.size,2)
    magic,n,toc,tn,py,lib=COOKIE.unpack(f.read(COOKIE.size))
    if magic!=MAGIC or not COOKIE.size<n<end or toc+tn!=n-COOKIE.size or not lib.rstrip(b'\0'):raise ValueError('Unexpected unsigned PyInstaller archive layout')
    return end-n

class Slice(io.RawIOBase):
    def __init__(self,path,start,size):
        super().__init__(); self.f=path.open('rb'); self.start=start; self.size=size; self.pos=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        pos=(0 if whence==0 else self.pos if whence==1 else self.size if whence==2 else -1)+offset
        if whence not in (0,1,2) or pos<0:raise ValueError('Invalid seek')
        self.pos=pos;return pos
    def readinto(self,b):
        if self.closed:raise ValueError('Closed archive')
        n=min(len(b),max(0,self.size-self.pos));self.f.seek(self.start+self.pos);n=self.f.readinto(memoryview(b)[:n]);self.pos+=n;return n
    def close(self):
        if not self.closed:self.f.close()
        super().close()

class EmbeddedArchive:
    def __init__(self,path,start,size,digest):self.path=path.resolve();self.start=start;self.size=size;self.digest=digest
    def __str__(self):return str(self.path)
    def resolve(self):return self
    def is_relative_to(self,p):return self.path.is_relative_to(p)
    def stat(self):return SimpleNamespace(st_size=self.size)
    def open(self,mode='rb'):
        if mode!='rb':raise ValueError('Embedded ZIP is read-only')
        return io.BufferedReader(Slice(self.path,self.start,self.size))

def locate(path):
    path=Path(path)
    with path.open('rb') as f:
        p=pkg_start(f)
        if p<FOOT.size:return None
        f.seek(p-FOOT.size); tag,start,size,digest=FOOT.unpack(f.read(FOOT.size))
        if tag!=TAG:return None
        if start<=0 or size<=0 or start+size!=p-FOOT.size:raise ValueError('Invalid embedded ZIP bounds')
    return EmbeddedArchive(path,start,size,digest.hex())

def assemble(stub,archive,out,expected_size,expected_hash):
    stub,archive,out=map(Path,(stub,archive,out));size=archive.stat().st_size
    if size!=expected_size:raise ValueError('ZIP size mismatch')
    if out.exists():raise ValueError('Output already exists; move or remove it first')
    with stub.open('rb') as f:p=pkg_start(f)
    if stub.stat().st_size+size+FOOT.size>=2**32:raise ValueError('EXE exceeds conservative 4 GiB size limit')
    required=stub.stat().st_size+size+FOOT.size
    if shutil.disk_usage(out.parent).free<required+8*BLOCK:raise ValueError(f'Output needs {required:,} bytes plus 8 MiB margin')
    h=hashlib.sha256()
    try:
        with stub.open('rb') as f,archive.open('rb') as a,out.open('xb') as g:
            remaining=p
            while remaining:
                b=f.read(min(BLOCK,remaining));
                if not b:raise ValueError('Truncated launcher')
                g.write(b);remaining-=len(b)
            while b:=a.read(BLOCK):h.update(b);g.write(b)
            if h.hexdigest()!=expected_hash or g.tell()!=p+size:raise ValueError('ZIP checksum mismatch')
            g.write(FOOT.pack(TAG,p,size,h.digest()));shutil.copyfileobj(f,g,BLOCK)
        embedded=locate(out)
        if embedded is None or embedded.size!=size or embedded.digest!=expected_hash:raise ValueError('Embedded footer mismatch')
    except BaseException:
        out.unlink(missing_ok=True);raise
    return required
