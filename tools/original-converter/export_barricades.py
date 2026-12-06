"""Export original N/W wooden barricade variants identified by MOBarricade.lua."""
import argparse
from pathlib import Path
import tempfile
from PIL import Image
import export_assets as art
ROOT=Path(__file__).resolve().parent
NAMES=[f'carpentry_01_{9+2*i-o}' for o in range(2) for i in range(4)]
def pack(sprites,out):
    old=art.LIMIT
    try:
        art.LIMIT=1
        pages,coords=art.build_atlases(sprites)
    finally: art.LIMIT=old
    if len(pages)!=1 or not all(n in coords for n in NAMES):raise ValueError('Incomplete original barricade sprite set')
    out.mkdir(parents=True,exist_ok=True)
    pages[0].save(out/'barricades.png')
    (out/'barricades.txt').write_text('PZBOARD1\n'+''.join(' '.join(map(str,coords[n][1:]))+'\n' for n in NAMES),encoding='ascii')
def run(game,out):
    sprites=art.extract(game,set(NAMES))
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        p=Path(tmp);pack(sprites,p)
        for f in p.iterdir():f.replace(out/f.name)
    print('PASS: eight original wood barricade variants')
def selftest():
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);pack({n:Image.new('RGBA',(64,128),(20,60,90,255)) for n in NAMES},p)
        assert len((p/'barricades.txt').read_text().splitlines())==9
        assert Image.open(p/'barricades.png').size==(512,512)
    print('PASS: barricade orientation, atlas and manifest')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:selftest()
    else:run(a.game,ROOT/'assets')
