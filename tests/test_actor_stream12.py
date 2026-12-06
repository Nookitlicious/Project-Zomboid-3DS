from pathlib import Path
import sys,json,struct,zlib
from PIL import Image
sys.path.insert(0,'tools')
from pack_actors12 import pack,verify
root=Path('actor-fixture');root.mkdir(exist_ok=True);Image.new('RGBA',(64,64),(90,120,180,255)).save(root/'frame.png')
rows=[dict(actor=0,look=0,state=s,dir=d,frame=k,file='frame.png') for s in (0,1,2,3,4) for d in range(8) for k in range(6)]
(root/'manifest.json').write_text(json.dumps(rows));pack(root/'manifest.json',Path('actor12-test.pzh'))
verify(Path('actor12-test.pzh'));b=Path('actor12-test.pzh').read_bytes();_,p,n=struct.unpack_from('<8sII',b);assert n==240 and p==20 and len(b)==16+9*n+p*(131072+4)
for i in range(p):
    j=16+9*n+i*(131072+4);assert zlib.crc32(b[j:j+131072])==struct.unpack_from('<I',b,j+131072)[0]
# Damage one texture page, not its CRC.
bad=bytearray(b);bad[16+9*n]^=1;Path('actor12-corrupt.pzh').write_bytes(bad)
try:verify(Path('actor12-corrupt.pzh'))
except ValueError:pass
else:raise AssertionError('corrupt atlas accepted')
# Invalid duplicate atlas cell.
bad=bytearray(b);bad[16+9+5:16+9+9]=bad[16+5:16+9];Path('actor12-invalid.pzh').write_bytes(bad)
(root/'manifest.json').write_text(json.dumps(rows[1:]));
try:pack(root/'manifest.json',Path('actor12-invalid-output.pzh'))
except ValueError:pass
else:raise AssertionError('gap accepted')
try:verify(Path('actor12-test.pzh'),expanded=True)
except ValueError as e:assert 'required original clips' in str(e)
else:raise AssertionError('preview accepted as expanded atlas')
print('PASS: expanded installer rejects 240-frame preview')
print('PASS: 240-frame atlas, clip-contiguous pages, CRCs and incomplete clip rejection')

# Required expanded coverage, generated from a tiny non-game fixture.
required=[dict(actor=a,look=l,state=s,dir=d,frame=k,file='frame.png') for a,looks,states in ((0,range(8),(0,1,2,3,4,9)),(1,range(8),(0,1))) for l in looks for s in states for d in range(8) for k in range(6 if s in (1,2,4,9) else 1)]
(root/'manifest-expanded.json').write_text(json.dumps(required));pack(root/'manifest-expanded.json',Path('actor12-expanded-test.pzh'));verify(Path('actor12-expanded-test.pzh'),expanded=True)
# Old runtime load functions may remain for historic tests, but must not execute.
source=Path('source/dev10_main.c').read_text();main=source.split('int main(void){',1)[1]
for call in ('load_character10(', 'load_gun_look(', 'switch_look10(', 'hd1010_load(', 'zombie_alt_load(', 'combat_art_load(', 'zombie_action_load(', 'zombie_crawl_load('):assert call not in main,call
for name in ('draw_character10','draw_zombie'):
    draw=source.split('static void '+name+'(',1)[1].split('\n',1)[0]
    for call in ('hd1010_draw(', 'combat_art_draw(', 'extra_zombie_tinted(', 'zombie_action_draw(', 'zombie_crawl_draw('):assert call not in draw,call
print('PASS: full core coverage accepted; no legacy actor texture loading or draw routes in gameplay')

# Weapon slot and zombie slot remain distinct; new index supports extra variants.
more=rows+[dict(actor=a,look=l,state=0,dir=0,frame=0,file='frame.png') for a,l in ((0,8),(0,31),(1,0),(1,7))]
more += [dict(actor=1,look=0,state=s,dir=0,frame=k,file='frame.png') for s,n in ((1,6),(4,6),(6,4)) for k in range(n)]
more += [dict(actor=1,look=0,state=8,dir=0,frame=0,file='frame.png')]
more += [dict(actor=0,look=8,state=1,dir=0,frame=k,file='frame.png') for k in range(6)]
(root/'manifest-weapon.json').write_text(json.dumps(more));pack(root/'manifest-weapon.json',Path('actor23-weapon-test.pzh'));verify(Path('actor23-weapon-test.pzh'))
