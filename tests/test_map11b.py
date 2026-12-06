import struct,sys,zlib,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_map11b import export
base=Path('map11b-fixture');game=base/'game';maps=game/'media/maps/Muldraugh, KY';maps.mkdir(parents=True,exist_ok=True);world=base/'world';world.mkdir(exist_ok=True)
(world/'complete.txt').write_text('PZ12 2 1 309 104 20\n');(world/'full.txt').write_text('PZ12 FULL 20 20\n')
main=maps/'worldmap.xml';main.write_text('''<world><cell x="1" y="0"><feature><geometry type="Polygon"><coordinates><point x="10" y="10"/><point x="100" y="10"/><point x="100" y="200"/><point x="10" y="200"/></coordinates></geometry><properties><property name="building" value="yes"/></properties></feature><feature><geometry type="LineString"><coordinates><point x="20" y="0"/><point x="20" y="299"/></coordinates></geometry><properties><property name="highway" value="primary"/></properties></feature></cell><cell x="2" y="0"><feature><geometry type="Polygon"><coordinates><point x="0" y="0"/><point x="299" y="0"/><point x="299" y="299"/></coordinates></geometry><properties><property name="natural" value="water"/></properties></feature></cell></world>''')
forest=maps/'worldmap-forest.xml';forest.write_text('''<world><cell x="1" y="0"><feature><geometry type="Polygon"><coordinates><point x="0" y="0"/><point x="299" y="0"/><point x="299" y="299"/></coordinates></geometry><properties><property name="natural" value="wood"/></properties></feature></cell></world>''')
original={p:hashlib.sha256(p.read_bytes()).digest() for p in (main,forest,*world.iterdir())}
out=base/'map11b';export(game,world,out)
for name,bounds in [('1_0.pzm',(300,0,600,300)),('2_0.pzm',(600,0,900,300)),('overview.pzm',(300,0,900,600))]:
    b=(out/name).read_bytes();assert struct.unpack_from('<8s9I',b)==(b'PZMAP1\0\0',256,309,104,1,20,*bounds);assert len(b)==44+131072+4;assert zlib.crc32(b[44:-4])==struct.unpack('<I',b[-4:])[0]
assert len(set(struct.unpack('<65536H',(out/'1_0.pzm').read_bytes()[44:-4])))>5
assert all(hashlib.sha256(p.read_bytes()).digest()==v for p,v in original.items())
b=bytearray((out/'1_0.pzm').read_bytes());b[100]^=1;(out/'bad.pzm').write_bytes(b)
try:export(game,world,out);raise AssertionError('overwrites map')
except ValueError:pass
print('PASS: original vector feature geometry, roads/water/forest, per-cell detail, overview, CRC, source and World12 unchanged, overwrite guard')
