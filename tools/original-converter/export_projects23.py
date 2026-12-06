"""Extract original construction and crop sprites, plus additional item icons.
No copyrighted texture bytes are included in the source release."""
import argparse, tempfile
from pathlib import Path
from PIL import Image
import export_assets as art
from export_extra import extract
from import_gameplay import parse_items
ROOT=Path(__file__).resolve().parent
NAMES=['walls_exterior_wooden_01_45','walls_exterior_wooden_01_44','carpentry_02_41','carpentry_02_40','carpentry_02_58']+[f'vegetation_farming_01_{i}' for i in (16,17,18,19,20,22,21)]
ITEMS=['CabbageBagSeed','HandShovel','Cabbage','Saw','Screwdriver','Bread','Cheese','CheeseSandwich','TunaTin','TunaTinOpen','TinOpener','Potato','Carrots','Sheet','Splint','Twine']
def pack(sprites,out):
    old=art.LIMIT
    try:
        art.LIMIT=1
        pages,coords=art.build_atlases({n:sprites[n] for n in NAMES if n in sprites})
    finally: art.LIMIT=old
    if not pages:pages=[Image.new('RGBA',(512,512))]
    if set(NAMES)-coords.keys():print('Unavailable project artwork:',sorted(set(NAMES)-coords.keys()))
    pages[0].save(out/'projects23.png')
    (out/'projects23.txt').write_text('PZPROJ1\n'+''.join(' '.join(map(str,coords.get(n,(0,0,0,0,0,0,0))[1:]))+'\n' for n in NAMES),encoding='ascii')
def icon_pack(base,images):
    assert base.size==(512,512)
    flags=[]
    for i,name in enumerate(ITEMS):
        x=i*32;base.paste((0,0,0,0),(x,480,x+32,512));im=images.get(name)
        box=im.getchannel('A').getbbox() if im is not None else None;flags.append(int(bool(box)))
        if box:
            im=im.crop(box);im.thumbnail((30,30),Image.Resampling.LANCZOS);base.alpha_composite(im,(x+(32-im.width)//2,480+(32-im.height)//2))
    return flags
def run(game,out):
    import pzmap
    defs={}
    for p in sorted((game/'media/scripts').rglob('*.txt')):defs.update(parse_items(p.read_text(encoding='utf-8-sig',errors='replace')))
    names={k:'Item_'+defs[k]['Icon'] for k in ITEMS};found={}
    for packname in ('UI2.pack','UI.pack'):
        path=game/'media/texturepacks'/packname
        if not path.exists():continue
        pkg=pzmap.TexturePack.from_path(str(path));lookup={t.name.lower().replace('\\','/').rsplit('/',1)[-1].removesuffix('.png'):t.name for page in pkg.pages for t in page.textures};chosen={k:lookup[v.lower()] for k,v in names.items() if k not in found and v.lower() in lookup};images=extract(pkg,set(chosen.values()));found.update({k:images[v] for k,v in chosen.items() if v in images})
    with Image.open(out/'extra.png') as im:base=im.convert('RGBA')
    flags=icon_pack(base,found)
    with tempfile.TemporaryDirectory(dir=out) as td:
        stage=Path(td);base.save(stage/'extra.png');(stage/'item23.txt').write_text(' '.join(map(str,flags))+'\n',encoding='ascii')
        for f in stage.iterdir():f.replace(out/f.name)
    print('Original additional item icons:',sum(flags),'/',len(flags),flush=True)
    with tempfile.TemporaryDirectory(dir=out) as td:
        stage=Path(td)
        try:sprites=art.extract(game,set(NAMES))
        except ValueError as e:print(e);sprites={}
        pack(sprites,stage)
        for f in stage.iterdir():f.replace(out/f.name)
    print('PASS: construction atlas; extracted',len(sprites),'of 12 source sprites')
def selftest():
    with tempfile.TemporaryDirectory() as td:
        stage=Path(td);sprites={n:Image.new('RGBA',(64,128),(12,50,40,255)) for n in NAMES};pack(sprites,stage)
        assert len((stage/'projects23.txt').read_text().splitlines())==13
        pack({},stage);assert (stage/'projects23.txt').read_text().splitlines()[1]=='0 0 0 0 0 0'
        base=Image.new('RGBA',(512,512),(7,8,9,255));flags=icon_pack(base,{n:Image.new('RGBA',(32,32),(1,2,3,255)) for n in ITEMS});assert sum(flags)==16 and base.getpixel((256,479))==(7,8,9,255)
        assert base.getpixel((1,481))==(1,2,3,255)
    print('PASS: synthetic construction sprite atlas, 16 icon slots, preserved previous UI rows')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game,ROOT/'assets')
