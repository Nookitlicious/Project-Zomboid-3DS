import importlib.util, tempfile, struct, zlib
from pathlib import Path
spec=importlib.util.spec_from_file_location('spawns',Path(__file__).resolve().parents[1]/'tools'/'prepare_spawns.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
with tempfile.TemporaryDirectory() as t:
    root=Path(t);world=root/'world';(world/'cells').mkdir(parents=True);(world/'complete.txt').write_text('PZ12 2 1 1 2 1\n');(world/'full.txt').write_text('PZ12 FULL 1 1\n')
    # Three actual ground tiles; one blocked, one exterior, one valid.
    raw=bytearray(2404+3*18);struct.pack_into('<I',raw,0,3)
    raw[404+21]=1;raw[404+22]=1;raw[4+22]=4
    for i,x in enumerate((1,2,3)):struct.pack_into('<BBBBHHHHHhh',raw,2404+i*18,x,2,1,0,0,0,0,64,32,0,0)
    c=zlib.compress(raw);idx=bytearray(14404);idx[:4]=b'PZ12';struct.pack_into('<IIII',idx,4,14404,len(c),len(raw),zlib.crc32(raw));(world/'cells'/'0_0.pz10').write_bytes(idx+c)
    game=root/'game';maps=game/'media'/'maps'/'Rosewood, KY';maps.mkdir(parents=True)
    (maps/'spawnpoints.lua').write_text('return { {worldX=0,worldY=0,posX=1,posY=2,posZ=0}, {worldX=0,worldY=0,posX=2,posY=2,posZ=0}, {worldX=0,worldY=0,posX=3,posY=2,posZ=0}, {worldX=0,worldY=0,posX=1,posY=2,posZ=1} }')
    output=root/'spawns.txt';s.generate(game,world,output);assert output.read_text().splitlines()==['PZSPAWN1 1 2 1 1','0 1 2']
    before=output.read_bytes();(world/'cells'/'0_0.pz10').write_bytes(idx+c[:-1]);
    try:s.generate(game,world,output);raise AssertionError('Truncated world accepted')
    except ValueError:pass
    assert output.read_bytes()==before
print('PASS: original Lua points parsed without execution, blocked/outdoor/upper-floor points rejected, CRC/truncation failure preserves previous table')
