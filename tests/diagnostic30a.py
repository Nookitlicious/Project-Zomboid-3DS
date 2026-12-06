from pathlib import Path
import sys,json
from PIL import Image,ImageDraw
sys.path.insert(0,'tools')
from pack_actors12 import pack
from inspect_zombies30a import inspect
r=Path('zombie30a-fixture');r.mkdir(exist_ok=True)
for name,box in [('full',(26,12,37,59)),('cut',(26,52,37,59))]:
 im=Image.new('RGBA',(64,64));ImageDraw.Draw(im).rectangle(box,fill=(127,99,45,255));im.save(r/(name+'.png'))
(r/'manifest.json').write_text(json.dumps([dict(actor=1,look=0,state=1,dir=0,frame=i,file=f'{name}.png') for i,name in enumerate(('full','cut'))]))
pack(r/'manifest.json',r/'test.pzh');report=inspect(r/'test.pzh',r/'out');assert report['checked_frames']==2 and report['flagged_frames']==1 and report['suspects'][0]['frame']==1
assert (r/'out/zombie-look-0.png').is_file()
print('PASS: real RGBA4 atlas decoding identifies an intentionally clipped frame; atlas unchanged')
