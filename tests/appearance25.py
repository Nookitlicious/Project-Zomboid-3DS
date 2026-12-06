from pathlib import Path
import sys,json,struct,zlib
sys.path.insert(0,'tools')
from prepare_appearance25 import merge,read_index,validate,options,ROW,HDR,PAGE,digest
from pack_actors12 import verify
# Minimal valid synthetic indexed pages with all core animations and a weapon profile.
base=Path('appearance-base.pzh');st1=Path('appearance-custom-1.pzh');st2=Path('appearance-custom-2.pzh');out=Path('appearance-merged.pzh')
rows=[(a,l,s,d,k) for a,ls,ss in ((0,range(8),(0,1,2,3,4,9)),(1,range(8),(0,1))) for l in ls for s in ss for d in range(8) for k in range(6 if s in (1,2,4,9) else 1)]
rows.extend((0,8,1,d,k) for d in range(8) for k in range(6));rows.sort()
def fixture(path,keys):
    import itertools
    pages=[];idx=[]
    for _,group in itertools.groupby(keys,key=lambda k:k[:4]):
        clip=list(group)
        if not pages or len(pages[-1])+len(clip)>16:pages.append([])
        for key in clip:
            i=len(pages[-1]);pages[-1].append(key);idx.append((*key,len(pages)-1,i%4,i//4))
    raw=bytes(131072);crc=struct.pack('<I',zlib.crc32(raw))
    with path.open('wb') as f:
        f.write(HDR.pack(b'PZHD3\0\0\0',len(pages),len(idx)));f.write(b''.join(ROW.pack(*r) for r in idx));
        for _ in pages:f.write(raw);f.write(crc)
fixture(base,rows);player=[r for r in rows if r[0]==0];fixture(st1,player);fixture(st2,player)
before=digest(base);n,p=merge(base,[st1,st2],out);assert digest(base)==before and n==len(rows)+2*len(player)
_,r=read_index(out);keys={x[:5] for x in r};assert all((0,l+32*i,s,d,k) in keys for _,l,s,d,k in player for i in (1,2));assert {r for r in read_index(base)[1]}=={x for x in r if x[0] or x[1]<32}
# Verify failed incomplete style never replaces prior valid output.
fixture(Path('appearance-incomplete.pzh'),player[1:]);h=digest(out)
try:merge(base,[Path('appearance-incomplete.pzh'),st2],out)
except ValueError:pass
else:raise AssertionError('Missing original clip accepted')
assert digest(out)==h
# Copy to installer filenames; validate report, original page bytes and options.
base.rename('actors12.pzh');out.rename('actors25.pzh')
config=options(Path('appearance25-options.json'))
Path('appearance25-report.json').write_text(json.dumps(dict(schema=1,options=config,base_sha256=before,atlas_sha256=h,frames=n,pages=p)))
validate(Path('.'))
print('PASS: custom atlas merge, baseline bytes preserved, complete per-style frame coverage, incomplete style rejection, install verification')
