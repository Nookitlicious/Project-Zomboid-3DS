from pathlib import Path
import sys, tempfile, struct, zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_fences30b import flags, definitions, header, scan_pack, filter_mask, run
I=lambda *x:struct.pack('<'+'i'*len(x),*x)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);g=p/'game';media=g/'media';maps=media/'maps'/'Muldraugh, KY';maps.mkdir(parents=True);w=p/'world';(w/'cells').mkdir(parents=True)
 (media/'newtiledefinitions.tiles').write_bytes(b'tdef'+I(1,1)+b'fence\nfence.png\n'+I(8,8,1,3)+I(2)+b'TallHoppableW\n\nWallW\n\n'+I(1)+b'WallW\n\n'+I(2)+b'TallHoppableN\n\nCantClimb\n\n')
 assert list(definitions(media/'newtiledefinitions.tiles'))[0][0]=='fence_0';assert flags({'tallhoppablen':'','cantclimb':''})==(0,3)
 (maps/'0_0.lotheader').write_bytes(I(0,3)+b'fence_0\nfence_1\nfence_2\n\0'+I(10,10,8))
 assert header(maps/'0_0.lotheader')==['fence_0','fence_1','fence_2']
 # First block: x1/y2 tall west; x1/y3 mixed ordinary wall, denied; x1/y4 no-climb.
 first=I(-1,12,2,-1,0,3,-1,0,1,2,-1,2,-1,785)
 empty=I(-1,800);base=7208;data=I(0,900)+I(base,0)+I(base+len(first),0)*899+first+empty
 (maps/'world_0_0.lotpack').write_bytes(data)
 rows=list(scan_pack(data,[(2,0),(0,2),(0,3)]));assert len(rows)==1 and rows[0][0]==0 and sum(b.bit_count() for b in rows[0][1])==1
 raw=bytearray(2404);raw[4+21]=2;assert any(filter_mask(rows[0][1],raw));raw[4+21]=18;assert not any(filter_mask(rows[0][1],raw));raw[4+21]=2;raw[404+21]=64;assert not any(filter_mask(rows[0][1],raw));raw[404+21]=0
 comp=zlib.compress(raw);(w/'cells/0_0.pz10').write_bytes(b'PZ12'+I(14404,len(comp),len(raw))+struct.pack('<I',zlib.crc32(raw))+bytes(899*16)+comp)
 (w/'complete.txt').write_text('PZ12 2 1 1 1 1\n');(w/'full.txt').write_text('PZ12 FULL 1 1\n');before=(w/'cells/0_0.pz10').read_bytes();run(g,w);assert before==(w/'cells/0_0.pz10').read_bytes();assert (w/'fences30b/0_0.pzf').read_bytes()[:4]==b'PZFT'
 print('PASS: exact tall flags, no-climb and ordinary wall exclusion, original map coordinates, doors/glass rejected, CRC-bound sidecar, existing world unchanged')
