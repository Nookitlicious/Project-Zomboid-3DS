"""Index all available original map cells and bounded 48x48 export windows.
Offline foundation for streaming; runtime still loads a single prepared region.
The output is a local index, not a copy of original map data.
"""
from pathlib import Path
import argparse,re,csv
ROOT=Path(__file__).resolve().parent

def enumerate_cells(root):
    cells=[]
    for p in root.glob('*.lotheader'):
        m=re.fullmatch(r'(\d+)_(\d+)\.lotheader',p.name)
        if not m:continue
        x,y=map(int,m.groups())
        if (root/f'world_{x}_{y}.lotpack').is_file():cells.append((x,y))
    return sorted(set(cells))

def windows(cells):
    # 48-tile bounded windows cover each 300-tile cell. Last windows overlap
    # 36 tiles rather than dropping the last 12 tiles or crossing cell bounds.
    starts=[0,48,96,144,192,240,252]
    for x,y in cells:
        for a in starts:
            for b in starts:yield (x,y,a,b,x*300+a,y*300+b,48)

def run(game):
    cells=enumerate_cells(game/'media/maps/Muldraugh, KY')
    if not cells:raise ValueError('No original map cell pairs found')
    with (ROOT/'world-index24.csv').open('w',newline='',encoding='ascii') as f:
        w=csv.writer(f);w.writerow(('cell_x','cell_y','offset_x','offset_y','world_x','world_y','size'));w.writerows(windows(cells))
    print(f'Indexed {len(cells)} original map cells / {len(cells)*49} candidate export windows. Not runtime streaming.')

def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);(p/'44_6.lotheader').touch();(p/'world_44_6.lotpack').touch();(p/'45_6.lotheader').touch()
        assert enumerate_cells(p)==[(44,6)];r=list(windows([(44,6)]));assert len(r)==49 and max(v[2]+v[6] for v in r)==300
        assert all(any(a<=i<a+48 for a in {v[2] for v in r}) for i in range(300))
    print('PASS: paired cell discovery, world coordinates and full cell coverage')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game)
