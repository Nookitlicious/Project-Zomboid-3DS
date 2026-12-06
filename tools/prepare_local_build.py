#!/usr/bin/env python3
"""Copy only the local generated build inputs from a verified developer setup.
Never use synthetic fixtures in a playable build. Nothing is sent over a network.
"""
import argparse, hashlib, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dev',type=Path,required=True,help='Existing verified 3.0b developer checkout')
    p.add_argument('--original',type=Path,required=True,help='Original local conversion source directory containing source/game_data.h')
    a=p.parse_args()
    expected='eb1c6c4ead8ac7ee23931f495d5db8eca9f7ef81b2d05a0091b79d0830555dd1'
    if digest(a.dev/'source.sha256')!=expected: raise SystemExit('Expected exact 3.0b developer manifest; use a matching development checkout.')
    entries=[(a.original/'source/game_data.h',ROOT/'source/game_data.h')]
    for n in (109,11,111,112,12,27,28,29):
        f=f'source/catalog{n}_generated.h';entries.append((a.dev/f,ROOT/f))
    for f in ('source/catalog109_generated.sha256','branding/icon.smdh','branding/banner.bnr'):
        entries.append((a.dev/f,ROOT/f))
    for src,dst in entries:
        if not src.is_file() or not src.stat().st_size: raise SystemExit(f'Missing local input: {src}')
        if dst.exists() and digest(src)!=digest(dst):raise SystemExit(f'Existing local input differs: {dst}; preserve it before retrying.')
    if digest(entries[0][0])==digest(ROOT/'tests/synthetic_game_data.h'):raise SystemExit('Refusing synthetic gameplay header.')
    for src,dst in entries:
        if not dst.exists():shutil.copy2(src,dst)
        if digest(src)!=digest(dst):raise SystemExit(f'Copy verification failed: {dst}')
    print('PASS: local build inputs prepared. Do not commit or redistribute them.')
if __name__=='__main__':main()
