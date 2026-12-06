"""Synthetic CIA section checks only; not a native install test."""
import tempfile,struct,subprocess,sys
from pathlib import Path
verify=Path(__file__).resolve().parents[1]/'verify_cia.py'
align=lambda n:(n+63)&~63
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'test.cia'; cert=64;ticket=64;tmd=512;content=512
    off=align(align(align(0x2020)+cert)+ticket);content_off=align(off+tmd)
    data=bytearray(content_off+content)
    struct.pack_into('<IHHIIIIQ',data,0,0x2020,0,0,cert,ticket,tmd,0,content)
    struct.pack_into('>I',data,off,0x10004)
    data[off+0x140+0x4c:off+0x140+0x54]=bytes.fromhex('000400000f5a1200')
    p.write_bytes(data)
    def run():return subprocess.run([sys.executable,str(verify),str(p)],capture_output=True,text=True)
    assert run().returncode==0
    p.write_bytes(data[:-1]);assert run().returncode!=0
    data[off+0x140+0x4c]^=1;p.write_bytes(data);assert run().returncode!=0
print('PASS: synthetic CIA section bounds and title-ID checks; not a native CIA')
