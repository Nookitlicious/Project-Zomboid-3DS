import sys, tempfile, struct, zlib, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import prepare_spawns_fix2 as s

def world_chunk(path):
    raw=bytearray(2404+3*18);struct.pack_into('<I',raw,0,3)
    # Ground interior x=1 valid, x=2 blocked, x=3 exterior.
    raw[404+21]=1;raw[404+22]=1;raw[4+22]=4
    for i,x in enumerate((1,2,3)):struct.pack_into('<BBBBHHHHHhh',raw,2404+i*18,x,2,1,0,0,0,0,64,32,0,0)
    c=zlib.compress(raw);idx=bytearray(14404);idx[:4]=b'PZ12';struct.pack_into('<IIII',idx,4,14404,len(c),len(raw),zlib.crc32(raw));path.write_bytes(idx+c)

assert list(s.anchors('return {{posX=10606,posY=9474,posZ=0}}')) == [(10606,9474,0)]
assert list(s.anchors('return {{["worldX"]=35,["worldY"]=31,["posX"]=106,["posY"]=174,["posZ"]=0}}')) == [(10606,9474,0)]
assert not list(s.anchors('return {{worldX=35,posX=10606,posY=9474}}'))
assert not list(s.anchors('return {{posX=10,posY=20}}'))
assert not list(s.anchors('return {{posX=10606+2,posY=9474}}'))
assert not list(s.anchors('--[=[{{posX=10606,posY=9474}}]=]'))
with tempfile.TemporaryDirectory() as t:
    root=Path(t);world=root/'world';(world/'cells').mkdir(parents=True);(world/'complete.txt').write_text('PZ12 2 1 1 2 1\n');(world/'full.txt').write_text('PZ12 FULL 1 1\n');cell=world/'cells'/'0_0.pz10';world_chunk(cell);before=cell.read_bytes()
    game=root/'game';output=root/'spawns.txt'
    for town,anchor in zip(s.base.TOWNS,('posX=1,posY=2,posZ=0','posX=2,posY=2,posZ=0','posX=3,posY=2,posZ=1','posX=1.0,posY=2,posZ=1')):
        maps=game/'media'/'maps'/(town+', KY');maps.mkdir(parents=True);(maps/'spawnpoints.lua').write_text('return { {worldX=0,worldY=0,'+anchor+'} }')
    s.generate(game,world,output,radius=3)
    assert output.read_text().splitlines()==['PZSPAWN1 1 2 1 1','0 1 2','1 1 2','2 1 2','3 1 2']
    assert cell.read_bytes()==before
    old=output.read_bytes()
    for f in game.rglob('spawnpoints.lua'):f.write_text('return {{worldX=100,worldY=100,posX=1,posY=2,posZ=0}}')
    try:s.generate(game,world,output,radius=2);raise AssertionError('unvalidated location accepted')
    except ValueError:pass
    assert output.read_bytes()==old and cell.read_bytes()==before
    (game/'media'/'maps'/'Rosewood, KY'/'spawnpoints.lua').write_text('return {{worldX=0,worldY=0,posX=1,posY=2}}');cell.write_bytes(before[:-1]);
    try:s.generate(game,world,output,radius=2);raise AssertionError('corrupt world accepted')
    except ValueError:pass
    assert output.read_bytes()==old
print('PASS: exact, blocked-neighbor fallback, exterior and upper-floor anchors, decimal parsing, missing chunks and corrupted data; original world and previous output preserved')

with tempfile.TemporaryDirectory() as t:
    root=Path(t);world=root/'world';(world/'cells').mkdir(parents=True);(world/'complete.txt').write_text('PZ12 2 1 301 302 1\n');(world/'full.txt').write_text('PZ12 FULL 1 1\n');cell=world/'cells'/'1_1.pz10';world_chunk(cell);before=cell.read_bytes()
    game=root/'game';output=root/'spawns.txt'
    for town in s.base.TOWNS:
        maps=game/'media'/'maps'/(town+', KY');maps.mkdir(parents=True);(maps/'spawnpoints.lua').write_text('return {{posX=301,posY=302,posZ=0}}',encoding='utf-16')
    s.generate(game,world,output,radius=2)
    assert output.read_text().splitlines()==['PZSPAWN1 301 302 1 1','0 301 302','1 301 302','2 301 302','3 301 302']
    assert cell.read_bytes()==before
print('PASS: absolute-coordinate UTF-16 files validated through World12 reader')
