"""Explicit developer-only recovery of earlier conversion scripts, not game assets.
Scans only known development folders in Downloads; never uploads or deletes anything.
"""
import datetime, os, zipfile
from pathlib import Path
from tkinter import Tk,messagebox

ALLOWED={'.py','.ps1','.sh','.cmd','.bat','.t3s','.t3s.in','.java','.cs','.cpp','.c'}
CODE_DIRS={'tools','scripts','converter','converters','exporter','exporters','asset-tools','asset_tools','world-tools','world_tools','source'}
SKIP={'game_data.h','synthetic_game_data.h','catalog109_generated.h','catalog11_generated.h','catalog111_generated.h','catalog112_generated.h','catalog12_generated.h','catalog27_generated.h','catalog28_generated.h','catalog29_generated.h'}
KEYWORDS=('export','prepare','convert','pack','extract','render','asset','world','sprite','audio','data','atlas','build','install')
def scripts(downloads):
    for root in downloads.iterdir():
        low=root.name.lower()
        if not root.is_dir() or root.is_symlink() or not ('zomboid' in low and ('026' in low or '0.26' in low or 'prealpha' in low or 'dev3' in low or 'dev10' in low)):continue
        for base in [root]+[root/n for n in CODE_DIRS if (root/n).is_dir()]:
            # Nonrecursive: don't walk giant exported worlds, assets or game files.
            for p in base.iterdir():
                if not p.is_file() or p.is_symlink() or p.suffix.lower() not in ALLOWED or p.name.lower() in SKIP or 'generated' in p.name.lower():continue
                if not any(k in p.stem.lower() for k in KEYWORDS) or p.stat().st_size>1024**2:continue
                yield p

def collect(downloads):
    found=sorted(set(scripts(downloads)));out=downloads/('Zomboid3DS-Original-Converter-Scripts-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.zip')
    if not found:return None,0
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        for p in found:z.write(p,p.relative_to(downloads).as_posix())
        z.writestr('READ-ME.txt','Selected candidate converter source files from known Downloads development folders. Review before sharing. No generated game_data.h, game assets, saves, executables, or packed world were selected.\n'+'\n'.join(p.relative_to(downloads).as_posix() for p in found))
    return out,len(found)
if __name__=='__main__':
    root=Tk();root.withdraw()
    if messagebox.askyesno('Recover conversion scripts','Collect candidate converter code from earlier Zomboid development folders in Downloads? No game assets or saves will be selected, and nothing is uploaded automatically.'):
        try:
            out,n=collect(Path.home()/'Downloads')
            if out:messagebox.showinfo('Done',f'Collected {n} candidate scripts. Review this ZIP before sharing it:\n\n{out}')
            else:messagebox.showinfo('No files found','No matching old development scripts were found in Downloads.')
        except OSError as e:messagebox.showerror('Could not collect scripts',str(e))
    root.destroy()
