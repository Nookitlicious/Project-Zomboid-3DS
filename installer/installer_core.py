"""Expansion 3.1 installer preview: reuse existing local conversion, build 3.0b.
No network, administrator access, formatting, or copying licensed assets into the package.
"""
from __future__ import annotations
import datetime, hashlib, json, os, re, shlex, shutil, subprocess, sys
from pathlib import Path
from dataclasses import dataclass
from contextlib import contextmanager

HERE=Path(__file__).resolve().parent
APP=Path('3ds/zomboid3ds-dev10-gameplay'); OLD=Path('3ds/zomboid3ds261')
CIA='Project-Zomboid-Dev12.0-Expansion3.0b.cia'; EXE='zomboid3ds-dev10-gameplay.3dsx'
PATCH30=HERE/'patches/zomboid-dev120-expansion30-patch'; PATCH30B=HERE/'patches/zomboid-dev120-expansion30b-patch'
class InstallError(Exception): pass

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok,message):
    if not ok:raise InstallError(message)

def nonempty(p):return p.is_file() and p.stat().st_size>0

def read_json(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def valid_game(p):
    return (p/'media/scripts/items.txt').is_file() and (p/'media/maps/Muldraugh, KY').is_dir() and not (p/'media/scripts/generated/items').is_dir()

def steam_games():
    roots=[Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Steam',Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Steam']
    if os.name=='nt':
        import winreg
        for hive,key,value in [(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam','SteamPath'),(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\WOW6432Node\Valve\Steam','InstallPath')]:
            try:
                with winreg.OpenKey(hive,key) as k:roots.append(Path(winreg.QueryValueEx(k,value)[0]))
            except OSError:pass
    libs=list(roots)
    for root in roots:
        try:
            text=(root/'steamapps/libraryfolders.vdf').read_text(encoding='utf-8-sig')
            libs += [Path(x.replace('\\\\','\\')) for x in re.findall(r'"path"\s*"([^"\r\n]+)"',text,re.I)]
        except OSError:pass
    return list(dict.fromkeys(p for r in libs if valid_game(p:=r/'steamapps/common/ProjectZomboid')))

def sd_candidates():
    if os.name!='nt':return []
    import ctypes,string
    mask=ctypes.windll.kernel32.GetLogicalDrives()
    out=[]
    for i,c in enumerate(string.ascii_uppercase):
        if not mask&(1<<i):continue
        p=Path(c+':/');kind=ctypes.windll.kernel32.GetDriveTypeW(str(p))
        # USB readers sometimes report FIXED; require Nintendo or known converted folders.
        if kind in (2,3) and ((p/'Nintendo 3DS').is_dir() or (p/APP/'world12/full.txt').is_file()):out.append(p)
    return out

def find_source():
    roots=[HERE.parent/'zomboid-dev11-integrated',Path.home()/'Downloads/zomboid-dev11-integrated']
    return next((p for p in roots if (p/'source.sha256').is_file()),None)

def find_old(source):
    roots=[source.parent/'zomboid3ds-prealpha0261',Path.home()/'Downloads/zomboid3ds-prealpha0261']
    return next((p for p in roots if nonempty(p/'source/game_data.h')),None)

def find_bash():
    roots=[]
    if os.environ.get('DEVKITPRO') and re.match(r'^[A-Za-z]:',os.environ['DEVKITPRO']):roots.append(Path(os.environ['DEVKITPRO']))
    for drive in ('C:','D:','E:'):roots += [Path(drive+'/devkitPro'),Path(drive+'/devkitpro')]
    return next((p for r in roots for p in (r/'msys2/usr/bin/bash.exe',r/'msys2/bin/bash.exe') if p.is_file()),None)

def source_version(source):
    m=source/'source.sha256';require(nonempty(m),'Choose the existing Zomboid development folder.')
    digest=sha(m);a=read_json(PATCH30/'variants.json');b=read_json(PATCH30B/'variants.json')
    if digest==b['after']:return '3.0b',[]
    if digest in {v['manifest'] for v in b['versions'].values()}:return '3.0 / 3.0a',[(PATCH30B,'apply130b.py')]
    if digest in {v['manifest'] for v in a['versions'].values()}:return '2.7 / 2.8',[(PATCH30,'apply130.py'),(PATCH30B,'apply130b.py')]
    raise InstallError('This installer needs exact Expansion 2.7, 2.8, 3.0, 3.0a or 3.0b source. Nothing was patched.')

def verify_source(source):
    root=source.resolve();seen=set()
    for line in (root/'source.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);p=(root/name).resolve()
        require(re.fullmatch('[0-9a-f]{64}',digest) and p.is_relative_to(root) and p not in seen,'Invalid source manifest.')
        require(nonempty(p) or p.is_file(),f'Missing source file: {name}');require(sha(p)==digest,f'Modified source file: {name}. Restore it before updating.');seen.add(p)
    require(len(seen)>100,'Incomplete source manifest.')

def check_world(sd):
    w=sd/APP/'world12';old=sd/OLD
    require(all(nonempty(p) for p in [w/'complete.txt',w/'full.txt',old/'world261/complete.json',old/'player.txt']),'This preview needs your existing converted Kentucky map and original 3DS art. A blank SD cannot be installed yet.')
    t=(w/'complete.txt').read_text().split();f=(w/'full.txt').read_text().split()
    require(len(t)==6 and t[:2]==['PZ12','2'] and len(f)==4 and f[:2]==['PZ12','FULL'] and f[2].isdigit() and int(f[2])>0 and f[2]==f[3] and t[5].isdigit() and int(t[5])>0,'The existing full Kentucky map is incomplete. Restore your converted assets first.')
    require((w/'pages').is_dir() and (w/'cells').is_dir(),'World12 files are missing.')
    require(any((w/'pages').glob('*.pzt')) and any((w/'cells').glob('*.pz10')),'World12 files are missing.')
    # This is a marker/presence check, not a full scan of millions of chunks.
    require(nonempty(old/'world261/sprites.bin') and nonempty(old/'world261/atlases.bin') and (old/'world261/cells').is_dir(),'Original World261 archive is incomplete.')
    return w

def msys(p):
    s=str(p).replace('\\','/');require(bool(re.match(r'^[A-Za-z]:/',s)),'Use a local Windows drive, not a network folder.')
    return '/'+s[0].lower()+s[2:]

def python_console():
    p=Path(sys.executable)
    if p.name.lower()=='pythonw.exe':p=p.with_name('python.exe')
    require(p.is_file(),'Python 3.11 or newer is needed on the developer PC.')
    return str(p)

@dataclass(frozen=True)
class Config:
    game:Path; sd:Path; source:Path; old:Path; bash:Path

class Runner:
    def __init__(self,log,notify):self.log=log;self.notify=notify
    def write(self,s):
        with self.log.open('a',encoding='utf-8') as f:f.write(s+'\n')
    def step(self,name,index):self.write('\n=== '+name+' ===');self.notify('step',(name,index))
    def run(self,argv,cwd,env=None):
        argv=list(map(str,argv));self.write('> '+repr(argv))
        e=os.environ.copy();e.update(env or {});e['PYTHONUNBUFFERED']='1';e['PYTHONIOENCODING']='utf-8'
        flags=getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0
        with subprocess.Popen(argv,cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',creationflags=flags) as p:
            for line in p.stdout:
                line=line.rstrip();self.write(line)
                if line:self.notify('detail',line[-180:])
            if p.wait()!=0:raise InstallError('A preparation or build step failed. Open the installation log for the exact error. Existing saves have not been deleted.')
    def py(self,c,*args):self.run([python_console(),'-u',*args],c.source)
    def shell(self,c,command):
        prefix='export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"; export DEVKITARM="${DEVKITARM:-$DEVKITPRO/devkitARM}"; export PATH="$DEVKITARM/bin:$DEVKITPRO/tools/bin:$PATH"; set -euo pipefail; '
        self.run([c.bash,'--login','-c',prefix+command],c.source,{'MSYSTEM':'MSYS','CHERE_INVOKING':'1'})

def preflight(c):
    require(sys.version_info>=(3,11),'Install Python 3.11 or newer on the developer PC.')
    require(valid_game(c.game),'Choose the Steam Project Zomboid Build 41 game folder, not Build 42.')
    require(c.sd.resolve()==Path(c.sd.anchor).resolve() and c.sd.anchor,'Choose the SD drive itself, such as G:\\.')
    require(c.sd.resolve()!=Path(os.environ.get('SystemDrive','C:')+'/').resolve(),'Do not select the Windows system drive.')
    check_world(c.sd)
    version,patches=source_version(c.source);verify_source(c.source)
    require(nonempty(c.old/'source/game_data.h'),'The original local game_data.h is missing. Choose the original 0.26.1 source folder.')
    require(c.bash.is_file(),'devkitPro MSYS2 was not found on this developer PC.')
    for path in ['Build41-items.json','source/catalog109_generated.h','source/catalog109_generated.sha256','source/catalog112_generated.h','Dev112-action-report.json','actors12.pzh']:
        require(nonempty(c.source/path),f'Existing local conversion is missing: {path}. Recover it before using this preview.')
    marker=c.sd/APP/'catalog109.sha256';local=(c.source/'source/catalog109_generated.sha256').read_text().strip()
    require(re.fullmatch('[0-9a-f]{64}',local),'Invalid local item registry fingerprint.')
    if marker.exists():require(marker.read_text().strip()==local,'The selected SD card belongs to a different item registry. Saves are protected.')
    elif any((c.sd/APP).glob('survivor12-*.sav*')):raise InstallError('A save exists without the original item registry fingerprint. Restore the matching registry first.')
    if (c.sd/APP/'actors25.pzh').exists():require(nonempty(c.source/'actors25.pzh') and nonempty(c.source/'appearance25-report.json'),'Restore the matching local appearance atlas and report; saved looks are protected.')
    # Native install creates an SD backup + replacement copies. Include free space for audio and fence sidecars.
    paths=[c.source/'actors12.pzh',c.source/'actors25.pzh',c.source/'icons1012.pzi',c.sd/APP/'actors12.pzh',c.sd/APP/'actors25.pzh',c.sd/APP/'actors1010.pzh',c.sd/APP/'icons1012.pzi']
    saves=list((c.sd/APP).glob('survivor12-*.sav*'))
    need=sum(p.stat().st_size for p in paths+saves if p.is_file())+512*1024**2
    require(shutil.disk_usage(c.sd).free>=need,f'Not enough SD space for a safe update. Free at least {need//1024**2+1:,} MB before trying again.')
    return version,patches

def fences_ready(world):
    d=world/'fences30b'
    try:
        r=read_json(d/'report.json');files=list(d.glob('*.pzf'))
        if not files or r['usable_tall_edges']<=0 or r['sidecar_cells']!=len(files):return False
        for p in files:
            if p.stat().st_size!=4+900*33:return False
            with p.open('rb') as f:
                if f.read(4)!=b'PZFT':return False
        return True
    except (OSError,ValueError,KeyError,TypeError):return False

@contextmanager
def install_lock(path):
    with path.open('a+b') as f:
        if f.tell()==0:f.write(b'0');f.flush()
        f.seek(0)
        if os.name=='nt':
            import msvcrt
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:raise InstallError('Another installer is running. Close it before retrying.') from None
            try:yield
            finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError:raise InstallError('Another installer is running. Close it before retrying.') from None
            try:yield
            finally:fcntl.flock(f,fcntl.LOCK_UN)

def install(c,r):
    r.step('Checking your game and SD card',0);version,patches=preflight(c)
    # Probe the real build environment before writing source or SD assets.
    r.shell(c,'test -d "$DEVKITARM"; for t in arm-none-eabi-gcc make makerom 3dsxtool python; do command -v "$t" || exit 1; done; python -c '+shlex.quote('import sys; assert sys.version_info >= (3,11)'))
    r.write('Source version: '+version)
    r.step('Updating the game engine',1)
    for folder,script in patches:r.py(c,folder/script,c.source)
    require(source_version(c.source)[0]=='3.0b','The engine update did not complete.');verify_source(c.source)
    r.step('Preparing items and crafting',2)
    # Exact game registry comparison is done by existing prepare_items27.py.
    r.py(c,'catalog-tool/prepare_items27.py','--game',c.game,'--sd',c.sd)
    r.py(c,'catalog-tool/prepare_survival28.py');r.py(c,'catalog-tool/prepare_rooms29.py','--game',c.game)
    r.step('Checking your character art and sound',3)
    r.py(c,'tools/prepare_equipment23a.py','--check')
    if nonempty(c.source/'actors25.pzh'):r.py(c,'tools/prepare_appearance25.py','--verify')
    r.py(c,'tools/prepare_audio28.py','--game',c.game,'--sd',c.sd)
    r.step('Preparing climbable fences',4)
    world=c.sd/APP/'world12'
    if fences_ready(world):r.write('Existing fence sidecar passed structural checks; retained.')
    else:r.py(c,'tools/prepare_fences30b.py','--game',c.game,'--world',world)
    r.step('Building and copying the game',5)
    r.shell(c,'cd '+shlex.quote(msys(c.source))+'; bash install11.sh '+shlex.quote(msys(c.sd).rstrip('/') or '/')+' '+shlex.quote(msys(c.old)))
    # A success screen requires matching newly built files, not merely an old CIA on SD.
    for local,remote,magic in [(c.source/CIA,c.sd/'cias'/CIA,None),(c.source/EXE,c.sd/APP/EXE,b'3DSX')]:
        require(nonempty(local) and nonempty(remote) and sha(local)==sha(remote),'Installed file verification failed: '+remote.name)
        if magic:
            with remote.open('rb') as f:require(f.read(4)==magic,'Invalid installed 3DSX.')
    r.step('Ready to play',6);r.write('PASS: native installer completed and installed outputs match. Hardware test still required.')
    return c.sd/'cias'/CIA
