#!/usr/bin/env python3
"""Read vanilla Build 41 spawnpoints.lua and validate ground-floor indoor points
against the EXISTING World12 archive. Never modify the archive or game files.
No Lua execution, no invented coordinates, no game assets bundled.
"""
import argparse, random, re, struct, sys, zlib
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'catalog-tool'))
from export_build41 import locate_install
TOWNS=('Rosewood','Riverside','Muldraugh','West Point')
MAX_POINTS=32
MAX_COORD=3000000
MAX_RAW=2404+8192*18
FIELDS=re.compile(r'\b(worldX|worldY|posX|posY|posZ)\s*=\s*(-?\d+)\b')

def points(text):
    text=re.sub(r'--\[\[.*?\]\]|--[^\n]*','',text,flags=re.S)
    for block in re.findall(r'\{([^{}]*)\}',text):
        fields=dict((k,int(v)) for k,v in FIELDS.findall(block))
        if not all(k in fields for k in ('worldX','worldY','posX','posY')) or fields.get('posZ',0)!=0:continue
        if not (0<=fields['posX']<300 and 0<=fields['posY']<300):continue
        x=fields['worldX']*300+fields['posX'];y=fields['worldY']*300+fields['posY']
        if 0<=x<MAX_COORD and 0<=y<MAX_COORD:yield x,y

def marker(world):
    tag,version,pages,x,y,chunks=(world/'complete.txt').read_text().split()
    if tag!='PZ12' or version!='2':raise ValueError('Expected existing World12 v2')
    full=(world/'full.txt').read_text().split()
    if len(full)!=4 or full[:2]!=['PZ12','FULL'] or int(full[2])<=0 or int(full[2])!=int(full[3]):raise ValueError('Expected full Kentucky archive')
    p,x,y,c=map(int,(pages,x,y,chunks))
    if not (0<p<65535 and 0<=x<MAX_COORD and 0<=y<MAX_COORD and c>0):raise ValueError('Invalid world marker')
    return x,y,p,c

def read_chunk(world,cx,cy,pages):
    path=world/'cells'/f'{cx//30}_{cy//30}.pz10'
    if not path.is_file():return None
    with path.open('rb') as f:
        if f.read(4)!=b'PZ12':raise ValueError(f'Invalid cell {path.name}')
        f.seek(4+16*((cx%30)*30+cy%30));raw_entry=f.read(16)
        if len(raw_entry)!=16:raise ValueError(f'Truncated index {path.name}')
        offset,n,raw,crc=struct.unpack('<IIII',raw_entry)
        if not any((offset,n,raw,crc)):return None
        if not (14404<=offset<=0x7fffffff and 0<n<=MAX_RAW+1024 and 2404<=raw<=MAX_RAW):raise ValueError('Invalid chunk index')
        f.seek(offset);compressed=f.read(n)
    if len(compressed)!=n:raise ValueError('Truncated chunk')
    d=zlib.decompressobj();buf=d.decompress(compressed,raw+1)
    if len(buf)!=raw or not d.eof or d.unused_data or d.unconsumed_tail or zlib.crc32(buf)!=crc:raise ValueError('Invalid chunk data')
    count,=struct.unpack_from('<I',buf)
    if count>8192 or raw!=2404+18*count:raise ValueError('Invalid chunk layout')
    if any(v>31 for v in buf[4:404]):raise ValueError('Invalid collision grid')
    # Floor art exists at ground level; don't interpret unpopulated zero metadata as spawnable.
    ground=set()
    for i in range(count):
        x,y,flags,door,page=struct.unpack_from('<BBBBH',buf,2404+i*18)
        if x>=10 or y>=10 or flags>63 or page>=pages:raise ValueError('Invalid tile')
        if flags&1 and not flags>>4:ground.add(y*10+x)
    return buf,ground

def validate(world,candidates,pages):
    grouped=defaultdict(list)
    for x,y in candidates:grouped[x//10,y//10].append((x,y))
    accepted=[]
    for (cx,cy),coords in sorted(grouped.items()):
        chunk=read_chunk(world,cx,cy,pages)
        if chunk is None:continue
        buf,ground=chunk
        for x,y in sorted(set(coords)):
            i=y%10*10+x%10
            if i in ground and not buf[4+i]&4 and buf[404+i]&1:accepted.append((x,y))
    return accepted

def town_file(game,town):
    base=game/'media'/'maps'
    if not base.is_dir():raise ValueError('Missing media/maps directory')
    matches=[p/'spawnpoints.lua' for p in base.iterdir() if p.is_dir() and p.name.split(',')[0].strip().casefold()==town.casefold() and (p/'spawnpoints.lua').is_file()]
    if len(matches)>1:raise ValueError('Ambiguous vanilla spawn file for '+town)
    return matches[0] if matches else None

def generate(game,world,output):
    x,y,pages,chunks=marker(world)
    result=[f'PZSPAWN1 {x} {y} {pages} {chunks}']
    for t,town in enumerate(TOWNS):
        f=town_file(game,town)
        src=set(points(f.read_text(encoding='utf-8-sig'))) if f else set()
        valid=validate(world,src,pages)
        # Fixed seed only for bounded representative subset; actual game chooses using world seed.
        random.Random(1010+t).shuffle(valid)
        result.extend(f'{t} {x} {y}' for x,y in valid[:MAX_POINTS])
        print(f'{town}: {len(src)} original ground-floor points; {len(valid)} valid in World12; {min(len(valid),MAX_POINTS)} retained')
    if len(result)==1:raise ValueError('No valid town spawn points; existing file not changed')
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix(output.suffix+'.tmp');tmp.write_text('\n'.join(result)+'\n',encoding='ascii');tmp.replace(output)
    print(f'PASS: {len(result)-1} validated points in {output}; game and World12 untouched.')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--game',type=Path);ap.add_argument('--world',type=Path,required=True);ap.add_argument('--output',type=Path,default=Path('spawns1010.txt'));ap.add_argument('--confirm-build41',action='store_true',required=True);a=ap.parse_args()
    try:
        game=a.game or next((g for g in locate_install() if (g/'media'/'maps').is_dir()),None)
        if game is None:raise ValueError('Build 41 not found; supply --game with actual install path')
        generate(game,a.world,a.output)
    except (ValueError,OSError,struct.error,zlib.error) as e:ap.error(str(e))
if __name__=='__main__':main()
