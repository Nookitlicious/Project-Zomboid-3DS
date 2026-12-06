"""Check CIA container structure; this is not a signature or launch test."""
import struct, sys
from pathlib import Path
p=Path(sys.argv[1]); size=p.stat().st_size
with p.open('rb') as f:
    raw=f.read(32)
    if len(raw)!=32: raise SystemExit('Truncated CIA header')
    header,kind,version,cert,ticket,tmd,meta,content=struct.unpack('<IHHIIIIQ',raw)
    if header!=0x2020 or kind!=0 or not all((cert,ticket,tmd,content)):
        raise SystemExit('Invalid CIA header or empty required sections')
    align=lambda n:(n+63)&~63
    tmd_offset=align(align(align(header)+cert)+ticket)
    content_offset=align(tmd_offset+tmd)
    end=content_offset+content
    if end>size or (meta and align(end)+meta>size):
        raise SystemExit('CIA sections exceed file size')
    # TMD signature type determines the size of its signature block.
    f.seek(tmd_offset)
    sig_type=int.from_bytes(f.read(4),'big')
    sig_block={0x10000:0x240,0x10001:0x140,0x10002:0x80,0x10003:0x240,0x10004:0x140,0x10005:0x80}.get(sig_type)
    if sig_block is None or tmd<sig_block+0x54: raise SystemExit('Invalid TMD')
    f.seek(tmd_offset+sig_block+0x4c)
    title=f.read(8).hex()
    if title!='000400000f5a1200': raise SystemExit('Unexpected title ID: '+title)
print(f'PASS: CIA container structure and title ID ({size} bytes); console launch unverified')
