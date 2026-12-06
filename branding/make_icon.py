"""Create a 3DS SMDH from the supplied square icon; no SDK required."""
import struct
from pathlib import Path
from PIL import Image, ImageOps
root=Path(__file__).resolve().parent
b=bytearray(0x36c0); b[:4]=b'SMDH'
for i in range(16):
    for offset,limit,s in [(0,0x80,'Project Zomboid'),(0x80,0x100,'Project Zomboid - unofficial Nintendo 3DS port'),(0x180,0x80,'Nookitlicious')]:
        p=8+i*0x200+offset; t=s.encode('utf-16le'); assert len(t)<limit; b[p:p+len(t)]=t
struct.pack_into('<I',b,0x2018,0x7fffffff)
struct.pack_into('<I',b,0x2028,1)
im=Image.open(root/'icon.png').convert('RGBA')
for size,offset in [(24,0x2040),(48,0x24c0)]:
    a=ImageOps.fit(im,(size,size),Image.Resampling.LANCZOS); bg=Image.new('RGBA',a.size,(0,0,0,255)); bg.alpha_composite(a); a=bg.convert('RGB')
    for y in range(size):
        for x in range(size):
            morton=sum(((x>>i)&1)<<(2*i) | ((y>>i)&1)<<(2*i+1) for i in range(3)); k=((y//8)*(size//8)+x//8)*64+morton
            r,g,bl=a.getpixel((x,y)); struct.pack_into('<H',b,offset+k*2,(r>>3)<<11|(g>>2)<<5|bl>>3)
(root/'icon.smdh').write_bytes(b)
assert len(b)==0x36c0
