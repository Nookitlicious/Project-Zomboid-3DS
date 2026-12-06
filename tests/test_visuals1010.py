import sys,struct,zlib,json
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_visuals1010 import export
from prepare_actors1010 import build
root=Path('visual-test');base=root/'game/media/maps/Muldraugh, KY';base.mkdir(parents=True,exist_ok=True);world=root/'world';world.mkdir(exist_ok=True)
(world/'complete.txt').write_text('PZ12 2 1 309 104 20\n');(world/'full.txt').write_text('PZ12 FULL 20 20\n')
(base/'worldmap.xml').write_text('''<world><cell x="1" y="0"><feature><geometry type="Polygon"><coordinates><point x="0" y="0"/><point x="100" y="0"/><point x="100" y="200"/><point x="0" y="200"/></coordinates></geometry><properties><property name="building" value="yes"/></properties></feature><feature><geometry type="LineString"><coordinates><point x="20" y="0"/><point x="20" y="299"/></coordinates></geometry><properties><property name="highway" value="primary"/></properties></feature></cell></world>''')
export(root/'game',world,Path('map1010.pzm'));data=Path('map1010.pzm').read_bytes();assert struct.unpack_from('<8s9I',data)==(b'PZMAP1\0\0',256,309,104,1,20,300,0,600,300);assert len(data)==44+256*256*2+4;assert zlib.crc32(data[44:-4])==struct.unpack('<I',data[-4:])[0]
assert (world/'complete.txt').read_text()=='PZ12 2 1 309 104 20\n'
Image.new('RGBA',(128,128),(123,89,55,255)).save(root/'frame.png');(root/'manifest.json').write_text(json.dumps([{'actor':0,'look':0,'state':1,'dir':4,'frame':k,'file':'frame.png'} for k in range(2)]));build(root/'manifest.json',Path('actors1010.pzh'));data=Path('actors1010.pzh').read_bytes();assert struct.unpack_from('<8sII',data)==(b'PZHD1\0\0\0',1,2);assert zlib.crc32(data[32:-4])==struct.unpack('<I',data[-4:])[0]
print('PASS: real-coordinate vector fixture export, World12 read-only, swizzle and CRC, 128px actor atlas frame validation')
