"""Create a separate 0.23 region project, with isolated SD folder and saves.
No runtime streaming; original base project is never modified.
"""
import argparse,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def validate(name,region):
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,15}',name):raise ValueError('Use a short lowercase region name (letters, digits, underscore).')
    r=tuple(map(int,region.split(',')))
    if len(r)!=4 or min(r)<0 or max(r[2:])>252:raise ValueError('Use cellX,cellY,offsetX,offsetY; offsets 0..252 for a 48x48 request.')
    return r

def copy_project(src,dst,name):
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('sd','*.elf','*.3dsx','*.cia','*.sav','*.sav.bak','*.sav.tmp','__pycache__','build.log','.git'))
    target='zomboid3ds024_'+name
    for n in ('source/main.c','Makefile','install_sd.sh'):
        p=dst/n;p.write_text(p.read_text().replace('zomboid3ds024',target),encoding='utf-8')
    return target

def run(name,region,game):
    r=validate(name,region);dest=ROOT.parent/('zomboid3ds-prealpha024-'+name)
    if dest.exists():raise FileExistsError(str(dest)+' already exists; pick a new name to preserve its data.')
    if not (ROOT/'assets/player.txt').is_file():raise ValueError('Prepare the normal 0.23 first.')
    env=dict(os.environ,PZ_REGION=','.join(map(str,r)),PZ_ALLOW_NO_DOORS='1')
    with tempfile.TemporaryDirectory(dir=ROOT.parent,prefix='pz-region-') as tmp:
        work=Path(tmp)/'project';target=copy_project(ROOT,work,name)
        for script in ('export_world.py','export_interactions.py','export_floors.py','export_fixtures.py','export_region_containers.py'):
            subprocess.run([sys.executable,str(work/script),'--game',str(game.resolve())],cwd=work,env=env,check=True)
        (work/'region-origin.txt').write_text(','.join(map(str,r))+'\n',encoding='ascii')
        work.rename(dest)
    print('PASS: separate region source:',dest,'\nSD folder:',target,'\nBuild inside the new folder; separate survivor and world save.')

def selftest():
    assert validate('east','44,6,48,0')==(44,6,48,0)
    for name,region in [('..','44,6,0,0'),('test','44,6,253,0'),('test','44,6,0')]:
        try:validate(name,region)
        except ValueError:pass
        else:raise AssertionError((name,region))
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);src=p/'base';(src/'source').mkdir(parents=True);(src/'assets').mkdir();(src/'sd').mkdir();(src/'sd/world.sav').write_bytes(b'save')
        for n in ('source/main.c','Makefile','install_sd.sh'):(src/n).write_text('zomboid3ds024')
        (src/'assets/player.txt').write_text('keep')
        dest=p/'east';assert copy_project(src,dest,'east')=='zomboid3ds024_east'
        assert (dest/'source/main.c').read_text()=='zomboid3ds024_east' and (src/'source/main.c').read_text()=='zomboid3ds024' and not (dest/'sd').exists() and (dest/'assets/player.txt').read_text()=='keep'
    print('PASS: region argument validation, isolated source/install identifiers and asset reuse')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--name');p.add_argument('--region');p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:selftest()
    elif a.name and a.region:run(a.name,a.region,a.game)
    else:p.error('--name and --region required')
