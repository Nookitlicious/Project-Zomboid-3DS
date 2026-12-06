"""Locally add five original item icons to unused space in the UI atlas."""
from pathlib import Path
import argparse
from PIL import Image
from export_extra import extract
import pzmap
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));a=p.parse_args()
slots=[('Item_Pistol','Item_9mmPistol','Item_HandGun'),('Item_Bullets9mm','Item_9mmBullets','Item_Bullets'),('Item_Plank',),('Item_Nails',),('Item_Hammer',)]
needed={n for slot in slots for n in slot};found={}
for name in ('UI2.pack','UI.pack'):
 path=a.game/'media/texturepacks'/name
 if not path.exists():continue
 pack=pzmap.TexturePack.from_path(str(path));lookup={t.name.lower().replace('\\','/').rsplit('/',1)[-1].removesuffix('.png'):t.name for page in pack.pages for t in page.textures};chosen={n:lookup[n.lower()] for n in needed-set(found) if n.lower() in lookup};images=extract(pack,set(chosen.values()));found.update({n:images[v] for n,v in chosen.items() if v in images})
with Image.open(ROOT/'assets/extra.png') as im:atlas=im.convert('RGBA')
assert atlas.size==(512,512)
flags=[]
for i,slot in enumerate(slots):
 x=i*32;atlas.paste((0,0,0,0),(x,448,x+32,480));im=next((found[n] for n in slot if n in found and found[n].getchannel('A').getbbox()),None);flags.append(int(im is not None))
 if im is not None:
  im=im.crop(im.getchannel('A').getbbox());im.thumbnail((30,30),Image.Resampling.LANCZOS);atlas.alpha_composite(im,(x+(32-im.width)//2,448+(32-im.height)//2))
atlas.save(ROOT/'assets/extra.png');(ROOT/'assets/item21.txt').write_text(' '.join(map(str,flags))+'\n',encoding='ascii');print('Original new item icons:',sum(flags),'/ 5')
