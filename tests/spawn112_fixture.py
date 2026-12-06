import struct,zlib
from pathlib import Path
root=Path('world/cells');root.mkdir(parents=True,exist_ok=True)
raw=bytearray(2404+3*18);struct.pack_into('<I',raw,0,3);raw[404+21]=1;raw[404+22]=1;raw[4+22]=4
for i,x in enumerate((1,2,3)):struct.pack_into('<BBBBHHHHHhh',raw,2404+i*18,x,2,1,0,0,0,0,64,32,0,0)
c=zlib.compress(raw);idx=bytearray(14404);idx[:4]=b'PZ12';struct.pack_into('<IIII',idx,4,14404,len(c),len(raw),zlib.crc32(raw));(root/'0_0.pz10').write_bytes(idx+c)
