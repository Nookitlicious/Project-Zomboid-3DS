"""Prepare local original assets; reuse complete 0.16 world and audio."""
import argparse,subprocess,sys,os
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument("--region",help="cellX,cellY,offsetX,offsetY; re-export local map");a=p.parse_args()
if a.region:os.environ["PZ_REGION"]=a.region
if not (a.game/'media').is_dir():p.error('Original game not found; use --game with your installation path.')
assets=ROOT/'assets';assets.mkdir(exist_ok=True)
def run(script):
    print('\n=== '+script+' ===',flush=True);subprocess.run([sys.executable,str(ROOT/script),'--game',str(a.game.resolve())],cwd=ROOT,check=True)
def size_ok(path,size):
    try:
        with Image.open(path) as im:return im.size==size
    except (OSError,ValueError):return False
zombies=None
try:
    player=(assets/'player.txt').read_text().splitlines();extra=(assets/'extra.txt').read_text().splitlines()
    looks=[assets/(f'player_{i}.png' if look==0 else f'look{look}_{i}.png') for look in range(8) for i in range(5)]
    if player[0] in ('PZCHAR1 5 320','PZCHAR1 7 448','PZCHAR1 10 624') and len(player) in (321,449,625) and extra[0]=='PZEXTRA4' and extra[1].split()==['4']*8 and all(size_ok(x,(512,512)) for x in looks) and size_ok(assets/'zombie_alt.png',(512,256)) and size_ok(assets/'extra.png',(512,512)):
        with Image.open(assets/'extra.png') as im:zombies=im.convert('RGBA').crop((0,0,512,256))
except (OSError,IndexError,ValueError):pass
run('import_gameplay.py')
# Normal upgrade only needs new animation pages, not a new map or soundtrack.
try:
    magic,n_pages,n_rows=(assets/'map.txt').read_text().splitlines()[0].split();n_pages=int(n_pages)
    reuse=zombies is not None and magic=='PZ3D4' and 1<=n_pages<=9 and all(size_ok(assets/f'atlas_{i}.png',(512,512)) for i in range(n_pages)) and all((assets/n).is_file() and (assets/n).stat().st_size for n in ('collision.txt','rooms.txt','floors.txt','interactions.txt','surfaces.txt','containers.txt','zombie_combat.png'))
except (OSError,ValueError,IndexError):reuse=False
if a.region:reuse=False
if not reuse:
    for script in ('export_world.py','export_extra.py','export_interactions.py','export_floors.py'):run(script)
if zombies is None:run('modern_characters.py')
elif not reuse:
    with Image.open(assets/'extra.png') as im:atlas=im.convert('RGBA')
    atlas.paste(zombies,(0,0));atlas.save(assets/'extra.png');lines=(assets/'extra.txt').read_text().splitlines();lines[1]='4 4 4 4 4 4 4 4';(assets/'extra.txt').write_text('\n'.join(lines)+'\n',encoding='ascii');print('PASS: reused all 0.15 survivor appearance atlases and modern walking zombies',flush=True)
def has_frames(header,pages):
    try:return (assets/'player.txt').read_text().splitlines()[0]==header and all(size_ok(assets/(f'player_{i}.png' if look==0 else f'look{look}_{i}.png'),(512,512)) for look in range(8) for i in range(pages))
    except (OSError,IndexError):return False
if not has_frames('PZCHAR1 10 624',10):
    if not has_frames('PZCHAR1 7 448',7):
        subprocess.run([sys.executable,str(ROOT/'modern_characters.py'),'--game',str(a.game.resolve()),'--extend'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(ROOT/'modern_characters.py'),'--game',str(a.game.resolve()),'--interactions'],cwd=ROOT,check=True)
if not size_ok(assets/'zombie_action.png',(512,256)):
    subprocess.run([sys.executable,str(ROOT/'export_zombie_combat.py'),'--game',str(a.game.resolve()),'--actions'],cwd=ROOT,check=True)
if not reuse:run('export_zombie_combat.py');run('export_audio.py')
else:print('PASS: reused existing world, zombie combat and audio assets',flush=True)
run('export_fixtures.py')
run('export_new_audio.py')
run('export_item21.py')
if not size_ok(assets/'zombie_crawl.png',(512,256)):
    subprocess.run([sys.executable,str(ROOT/'export_zombie_combat.py'),'--game',str(a.game.resolve()),'--crawl'],cwd=ROOT,check=True)
run('export_barricades.py')
if not all(size_ok(assets/f'gunlook{i}.png',(512,512)) for i in range(8)):
    subprocess.run([sys.executable,str(ROOT/'modern_characters.py'),'--game',str(a.game.resolve()),'--firearms'],cwd=ROOT,check=True)
print('PASS: 0.22 asset preparation completed. Build in devkitPro MSYS2.',flush=True)
