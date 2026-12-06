"""Extract fixture locations and item artwork locally, using original tile properties.
No game artwork is included with the source package."""
from pathlib import Path
import argparse,re
from PIL import Image
from export_assets import map_tiles
from export_extra import extract
import collision
ROOT=Path(__file__).resolve().parent

def fixture_type(props):
    p={str(k).lower():str(v).lower().strip() for k,v in props.items()}
    names=' '.join(p.get(k,'') for k in ('customname','groupname','name','container','type','objecttype'))
    keys={k for k,v in p.items() if v not in ('false','0','no')}
    if re.search(r'\b(sink|washbasin|basin|toilet|bathtub|bath tub|shower)\b',names) or keys & {'waterpiped','wateramount','waterpipedn','waterpipedw'}:return 1
    if re.search(r'\b(bed|bunk bed|mattress)\b',names) or 'bed' in keys:return 2
    if re.search(r'\b(stove|oven)\b',names) or keys & {'stove','oven'}:return 3
    return 0

def records(tiles,defs,drawable):
    return sorted({(x,y,z,k) for x,y,n,z,r in tiles if (x,y,z) in drawable and (k:=fixture_type(defs.get(n,{})))})[:512]

def run(game):
    import pzmap
    assets=ROOT/'assets';region=int((assets/'rooms.txt').read_text().split()[2]);defs,_=collision.read_definitions(game)
    drawable={(int(r[0]),int(r[1]),int(r[10])) for l in (assets/'map.txt').read_text().splitlines()[1:] if (r:=l.split())}
    fixtures=records(map_tiles(game,region,True),defs,drawable)
    icons=[('Item_WaterBottle_Empty','WaterBottle_Empty'),('Item_Egg','Egg'),('Item_Egg','Egg'),('Item_PillsPainkiller','PillsPainkiller'),('Item_Alcohol','Alcohol')]
    needed={x for g in icons for x in g};found={};present=[0]*5
    for name in ('UI2.pack','UI.pack'):
        p=game/'media/texturepacks'/name
        if p.exists():
            pack=pzmap.TexturePack.from_path(str(p));lookup={t.name.lower().replace('\\','/').rsplit('/',1)[-1].removesuffix('.png'):t.name for page in pack.pages for t in page.textures}
            chosen={n:lookup[n.lower()] for n in needed-set(found) if n.lower() in lookup};images=extract(pack,set(chosen.values()))
            found.update({n:images[v] for n,v in chosen.items() if v in images})
    if (assets/'extra.png').is_file():
        with Image.open(assets/'extra.png') as im:atlas=im.convert('RGBA')
        for i,g in enumerate(icons):
            x=128+(i%4)*32;y=320+(i//4)*32;atlas.paste((0,0,0,0),(x,y,x+32,y+32))
            img=next((found[n] for n in g if n in found and found[n].getchannel('A').getbbox()),None)
            if img is not None:
                img=img.crop(img.getchannel('A').getbbox());img.thumbnail((30,30),Image.Resampling.LANCZOS);atlas.alpha_composite(img,(x+(32-img.width)//2,y+(32-img.height)//2));present[i]=1
        atlas.save(assets/'extra.png')
    (assets/'fixtures.txt').write_text('PZFIX1 '+str(len(fixtures))+'\n'+''.join(' '.join(map(str,f))+'\n' for f in fixtures)+' '.join(map(str,present))+'\n',encoding='ascii')
    print('Original fixtures: water / beds / stoves:',*[sum(f[3]==k for f in fixtures) for k in (1,2,3)],'new item art:',sum(present),'/ 5')
    if not fixtures:print('WARNING: no matching original fixture properties in this map; fixture actions unavailable')

def selftest():
    tiles=[(1,2,'a',0,1),(2,3,'b',1,2),(3,4,'c',0,1),(4,5,'d',0,1)]
    defs={'a':{'CustomName':'Sink'},'b':{'Bed':''},'c':{'Container':'stove'},'d':{'CustomName':'Chair'}}
    assert records(tiles,defs,{(1,2,0),(2,3,1),(3,4,0)})==[(1,2,0,1),(2,3,1,2),(3,4,0,3)]
    assert fixture_type({'Bed':'false'})==0
    print('PASS: original property classification and drawable fixture coordinates')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game)
