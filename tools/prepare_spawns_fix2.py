#!/usr/bin/env python3
"""Dev10.10 spawn repair: read-only validation of real vanilla spawn anchors.
Keep the original importer and release manifest unchanged. No native rebuild.
"""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import random
import re
import struct
import sys
import zlib
import prepare_spawns as base

RADIUS = 24


def anchor_records(text):
    # Parse literal Lua records only, never execute game scripts. Support both
    # cell-relative and map-wide formats; do not mix a partial cell pair.
    text = re.sub(r'--\[(=*)\[.*?\]\1\]|--[^\r\n]*', '', text, flags=re.S)
    key = r'(?:\b(worldX|worldY|posX|posY|posZ)\b|\[\s*["\'](worldX|worldY|posX|posY|posZ)["\']\s*\])'
    fields_re = re.compile(key + r'\s*=\s*([+-]?\d+(?:\.0+)?)(?=\s*[,;}]|\s*$)')
    for block in re.findall(r'\{([^{}]*)\}', text):
        fields = {}
        duplicates = False
        for k1,k2,v in fields_re.findall(block):
            k = k1 or k2
            if k in fields: duplicates = True
            try: fields[k] = int(v.split('.')[0])
            except ValueError: duplicates = True
        if duplicates or not all(k in fields for k in ('posX','posY')):
            continue
        x,y = fields['posX'],fields['posY']
        if 'worldX' in fields or 'worldY' in fields:
            if not all(k in fields for k in ('worldX','worldY')) or not (0 <= x < 300 and 0 <= y < 300):
                continue
            x += fields['worldX']*300; y += fields['worldY']*300
            mode = 'cell-relative'
        else:
            # Both coordinates must be map-wide to avoid interpreting a malformed
            # relative record as a point near the origin.
            if x < 300 or y < 300: continue
            mode = 'absolute'
        z=fields.get('posZ',0)
        if 0<=x<base.MAX_COORD and 0<=y<base.MAX_COORD and 0<=z<8:
            yield x,y,z,mode


def anchors(text):
    for x,y,z,_ in anchor_records(text): yield x,y,z


def read_lua(path):
    raw=path.read_bytes()
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')): return raw.decode('utf-16')
    if b'\0' in raw[:256]:
        return raw.decode('utf-16-le' if raw[:2][1:]==b'\0' else 'utf-16-be')
    return raw.decode('utf-8-sig',errors='replace')


def find_game(explicit):
    if explicit is not None:
        return explicit.resolve()
    candidates = list(dict.fromkeys(p.resolve() for p in base.locate_install() if (p/'media'/'maps').is_dir()))
    if not candidates:
        raise ValueError('No Steam installation found; use --game with the Build 41 installation path')
    scored = [(sum(base.town_file(p,t) is not None for t in base.TOWNS),p) for p in candidates]
    best = max(n for n,p in scored)
    winners = [p for n,p in scored if n == best]
    if len(winners) != 1:
        raise ValueError('Multiple possible installs; use --game: '+ '; '.join(str(p) for p in winners))
    return winners[0]


def generate(game, world, output, radius=RADIUS):
    x,y,pages,chunks = base.marker(world)
    game,world,output = game.resolve(),world.resolve(),output.resolve()
    if any(output == p or p in output.parents for p in (game,world)):
        raise ValueError('Output must be outside original game and World12 directories')
    print('Game:',game,flush=True)
    print('World12:',world,'default:',x,y,'pages:',pages,'chunks:',chunks,flush=True)
    @lru_cache(maxsize=256)
    def get(cx,cy):
        return base.read_chunk(world,cx,cy,pages)
    def check(x,y):
        if not (0<=x<base.MAX_COORD and 0<=y<base.MAX_COORD):return 'outside coordinate bounds'
        c=get(x//10,y//10)
        if c is None:return 'chunk absent'
        raw,ground=c;i=(y%10)*10+x%10
        if i not in ground:return 'no ground artwork'
        if raw[4+i]&4:return 'solid tile'
        if not raw[404+i]&1:return 'outside/room flag absent'
        if (raw[404+i]>>2)&7:return 'container fixture tile'
        return 'valid'
    # Distances sorted by squared radius. Search closest original anchor first;
    # no town-center guesses, cross-town substitutions, or edits to World12.
    offsets=sorted(((dx,dy) for dx in range(-radius,radius+1) for dy in range(-radius,radius+1)
                    if 0<dx*dx+dy*dy<=radius*radius),key=lambda p:(p[0]*p[0]+p[1]*p[1],p))
    result=[f'PZSPAWN1 {x} {y} {pages} {chunks}']
    available=[]
    for t,town in enumerate(base.TOWNS):
        f=base.town_file(game,town)
        if f is None:
            print(f'{town}: MISSING spawnpoints.lua',flush=True);continue
        lua=read_lua(f)
        records=list(anchor_records(lua))
        formats=Counter(r[3] for r in records)
        print('  Coordinate formats:',dict(formats),flush=True)
        if formats.get('absolute'): print('  NOTE: absolute coordinates may come from a newer game build; confirm source version separately.',flush=True)
        src=sorted(set(r[:3] for r in records))
        counts=Counter(); exact=set(); failed=[]
        for ax,ay,z in src:
            reason=check(ax,ay);counts[reason]+=1
            if z==0 and reason=='valid':exact.add((ax,ay))
            else:failed.append((ax,ay,z))
        print(f'{town}: {len(src)} anchors ({sum(z==0 for _,_,z in src)} ground floor); exact indoor ground points {len(exact)}; {dict(counts)}',flush=True)
        if not src:
            print('  No numeric Lua spawn records parsed from',f,flush=True)
            print('  First nonblank lines:',repr('\n'.join(l for l in lua.splitlines() if l.strip())[:600]),flush=True)
        # Retain original exact points before filling with validated local alternatives.
        rng=random.Random(1010+t); direct=sorted(exact);rng.shuffle(direct)
        retained=direct[:base.MAX_POINTS]; seen=set(retained); nearby=0
        # Try all original anchors (including upper-floor anchors, checking only ground below).
        # Do not repeat radius scans for identical x/y positions.
        candidates=sorted(set((a,b) for a,b,_ in failed));rng.shuffle(candidates)
        for ax,ay in candidates:
            if len(retained)>=base.MAX_POINTS:break
            for dx,dy in [(0,0)]+offsets:
                p=(ax+dx,ay+dy)
                if p in seen:continue
                if check(*p)=='valid':
                    retained.append(p);seen.add(p);nearby+=1;break
        print(f'  Retained {len(retained)}: {len(retained)-nearby} exact, {nearby} nearby indoor (within {radius} tiles).',flush=True)
        if retained:available.append(town)
        result.extend(f'{t} {a} {b}' for a,b in retained)
    if len(result)==1:
        raise ValueError('No validated indoor town spawn points. Existing output unchanged. Send the town diagnostics above.')
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix(output.suffix+'.tmp')
    tmp.write_text('\n'.join(result)+'\n',encoding='ascii');tmp.replace(output)
    print('PASS:',len(result)-1,'validated points;',len(available),'/ 4 towns:',', '.join(available),flush=True)
    if len(available)<4:print('WARNING: missing towns remain unavailable; send diagnostics.',flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game',type=Path);ap.add_argument('--world',type=Path,required=True)
    ap.add_argument('--output',type=Path,default=Path('spawns1010.txt'))
    ap.add_argument('--confirm-build41',action='store_true',required=True)
    ap.add_argument('--radius',type=int,default=RADIUS,choices=range(1,33),metavar='1..32')
    a=ap.parse_args()
    try:generate(find_game(a.game),a.world,a.output,a.radius)
    except (ValueError,OSError,struct.error,zlib.error) as e:ap.error(str(e))
if __name__=='__main__':main()
