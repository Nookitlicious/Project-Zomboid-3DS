#!/usr/bin/env python3
"""Reuse completed local original art; no Steam or SD writes."""
import argparse,datetime,json,os,shutil,struct,subprocess,sys
from pathlib import Path
from pack_actors12 import KEY,pack,verify
ROOT=Path(__file__).resolve().parent.parent

def complete_report(folder):
    report=json.loads((folder/'render-report.json').read_text(encoding='utf-8-sig'))
    if report.get('schema')!=3 or report.get('full') is not True or report.get('status') not in ('complete','complete_with_missing_clips') or report.get('missing_core')!=[] or report.get('omitted_meshes')!=[]:raise ValueError('Not a complete Expansion 2.3 render')
    rows=json.loads((folder/'manifest.json').read_text(encoding='utf-8-sig'))
    if not isinstance(rows,list) or not 1<=len(rows)<=32768 or len(rows)!=report.get('frames'):raise ValueError('Report/manifest frame count mismatch')
    keys=set()
    for row in rows:
        key=tuple(row[k] for k in KEY);a,l,s,d,k=key
        if not all(type(v)==int for v in key) or a not in (0,1) or not 0<=l<(8 if a else 32) or not 0<=s<39 or not 0<=d<8 or not 0<=k<6 or key in keys:raise ValueError('Invalid manifest key')
        keys.add(key)
    if not (folder/'preview.png').is_file():raise ValueError('Missing original render preview')
    if any(a==0 and l in (8,12,16,20,24,28) and s in (0,1,5,12,13,34,37,38) and d in (0,2,4,6) and k in (0,1) for a,l,s,d,k in keys) and not (folder/'weapons-preview.png').is_file():raise ValueError('Missing weapon preview')
    return keys,report

def atlas_keys(atlas):
    verify(atlas,expanded=True)
    with atlas.open('rb') as f:
        _,_,n=struct.unpack('<8sII',f.read(16))
        return {struct.unpack('<5BH2B',f.read(9))[:5] for _ in range(n)}

def candidates(root):return sorted((p for p in root.glob('actor23-full-*') if p.is_dir()),key=lambda p:p.name,reverse=True)

def show(folder,report):
    print('Report:',folder/'render-report.json');print('Preview:',folder/'preview.png')
    if (folder/'weapons-preview.png').is_file():print('Weapons:',folder/'weapons-preview.png')
    profiles=report.get('weapon_profiles',{});print(f"Frames: {report['frames']}; weapon profiles rendered: {sum(isinstance(p,dict) and p.get('status')=='rendered' for p in profiles.values())}/{len(profiles)}; skipped clips: {len(report.get('skips',[]))}")

def run(root,game=None,check=False,retry=False):
    atlas=root/'actors12.pzh';keys=None
    if atlas.is_file():
        try:keys=atlas_keys(atlas)
        except (OSError,ValueError) as e:print('Existing atlas is not verified 2.3:',e,flush=True)
    reports=[]
    for folder in candidates(root):
        try:expected,report=complete_report(folder)
        except (ValueError,OSError,KeyError,TypeError) as e:print(f'SKIP {folder.name}: {e}',flush=True);continue
        if keys==expected:
            show(folder,report);print('PASS: existing verified Expansion 2.3 atlas reused; no conversion or packing needed.');return folder
        reports.append((folder,expected,report))
    if check:raise ValueError('No verified atlas matching a completed Expansion 2.3 report. Run prepare_actors23.ps1 first.')
    if reports:folder,expected,report=reports[0];print('Reusing completed rendered frames:',folder,flush=True)
    else:
        if keys is not None:raise ValueError('Verified expanded atlas exists, but its matching render report/manifest is missing. Recover that folder; no conversion started.')
        if candidates(root) and not retry:raise ValueError('An earlier conversion is incomplete. Inspect its render-report.json before retrying; no conversion started.')
        if game is None:raise ValueError('Build 41 game folder required for new conversion')
        stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f');folder=root/('actor23-full-'+stamp)
        subprocess.run([sys.executable,'-u',str(root/'tools/render_original_actors12.py'),'--game',str(game),'--output',str(folder),'--full'],check=True)
        expected,report=complete_report(folder)
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f');staged=root/('actors12-expanded-'+stamp+'.pzh')
    try:
        pack(folder/'manifest.json',staged)
        if atlas_keys(staged)!=expected:raise ValueError('Packed atlas index does not match completed report manifest')
        if atlas.exists():shutil.copy2(atlas,root/('actors12-before-exp23a-'+stamp+'.pzh'))
        os.replace(staged,atlas)
    finally:
        if staged.exists():staged.unlink()
    show(folder,report);print('PASS: verified Expansion 2.3 atlas prepared. Review original previews before install.');return folder

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--check',action='store_true');p.add_argument('--retry',action='store_true');a=p.parse_args()
    try:run(ROOT,a.game,a.check,a.retry)
    except (OSError,ValueError,KeyError,TypeError,subprocess.CalledProcessError) as e:sys.exit('FAIL: '+str(e))
