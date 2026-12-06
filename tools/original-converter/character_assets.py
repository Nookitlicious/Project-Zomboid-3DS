"""Import locally rendered transparent original-character PNG/GIF clips.
No game assets are included. Direction names refer to the screen, not world axes.
"""
from pathlib import Path
from PIL import Image, ImageSequence, ImageDraw
import argparse, tempfile, re
BASE=Path(__file__).resolve().parent
STATES=('idle','walk','run'); DIRS=('N','NE','E','SE','S','SW','W','NW')
CAPS=(2,6,6); SIZE=512; SLOT=64; MAX_PAGES=2

def clip(path, cap):
    with Image.open(path) as source:
        if source.width>2048 or source.height>2048: raise ValueError(f'{path.name}: image too large')
        n=getattr(source,'n_frames',1)
        if n>300: raise ValueError(f'{path.name}: too many frames')
        selected=sorted({i*n//min(n,cap) for i in range(min(n,cap))})
        frames=[]
        for i in selected:
            source.seek(i); im=source.convert('RGBA')
            alpha=im.getchannel('A'); box=alpha.getbbox()
            if not box or alpha.getextrema()[0]==255: raise ValueError(f'{path.name}: transparent background required')
            frames.append((im,box))
    # Clip-wide bounding box preserves relative animation shifts.
    union=(min(b[0] for _,b in frames),min(b[1] for _,b in frames),max(b[2] for _,b in frames),max(b[3] for _,b in frames))
    w,h=union[2]-union[0],union[3]-union[1]
    scale=min(60/w,50/h)
    dims=(max(1,round(w*scale)),max(1,round(h*scale)))
    result=[]
    for im,_ in frames:
        im=im.crop(union).resize(dims,Image.Resampling.LANCZOS)
        cell=Image.new('RGBA',(SLOT,SLOT)); cell.paste(im,((SLOT-im.width)//2,60-im.height))
        result.append(cell)
    return result

def export(inputs,out,map_pages):
    if not inputs.is_dir(): raise ValueError('Create player_frames and add idle.png (transparent original survivor render)')
    found={}
    for path in sorted(inputs.iterdir()):
        m=re.fullmatch(r'(idle|walk|run)(?:_(N|NE|E|SE|S|SW|W|NW))?\.(png|gif)',path.name,re.I)
        if not m: continue
        s=STATES.index(m[1].lower()); d=DIRS.index(m[2].upper()) if m[2] else 8
        if (s,d) in found: raise ValueError(f'Duplicate clip: {path.name}')
        found[s,d]=path
    if (0,8) not in found and not all((0,d) in found for d in range(8)):
        raise ValueError('Need idle.png or idle.gif, or all eight directional idle clips')
    pages=[]; rows=[]
    for (s,d),p in sorted(found.items()):
        frames=clip(p,CAPS[s]); print(p.name, len(frames),'frames')
        for i,im in enumerate(frames):
            idx=len(rows); page=idx//64; slot=idx%64
            if page>=MAX_PAGES or map_pages+page+1>8: raise ValueError('Combined texture budget exceeded; use fewer clips')
            if page==len(pages): pages.append(Image.new('RGBA',(SIZE,SIZE)))
            x=slot%8*SLOT; y=slot//8*SLOT
            pages[page].paste(im,(x,y)); rows.append((s,d,i,page,x,y))
    out.mkdir(parents=True,exist_ok=True)
    for old in out.glob('player_*.png'): old.unlink()
    for i,p in enumerate(pages):p.save(out/f'player_{i}.png')
    (out/'player.txt').write_text(f'PZCHAR1 {len(pages)} {len(rows)}\n'+''.join(' '.join(map(str,r))+'\n' for r in rows),encoding='ascii')
    print('Character atlas pages:',len(pages),'frames:',len(rows),'combined texture MiB:',map_pages+len(pages))
    for s,state in enumerate(STATES):
        print(state, 'directional clips:',sum((s,d) in found for d in range(8)), 'generic:',(s,8) in found)
    print('PASS: character atlas exported; source images unchanged')
    return pages,rows

def selftest():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp); src=root/'input'; src.mkdir(); out=root/'out'
        a=Image.new('RGBA',(128,128)); ImageDraw.Draw(a).rectangle((50,20,77,110),fill=(220,60,50,255)); a.save(src/'idle.png')
        b=a.copy(); ImageDraw.Draw(b).rectangle((75,90,84,110),fill=(220,60,50,255)); a.save(src/'walk_E.gif',save_all=True,append_images=[b],duration=100,loop=0,disposal=2)
        pages,rows=export(src,out,3)
        assert len(pages)==1 and len(rows)==3 and rows[0][:3]==(0,8,0)
        assert pages[0].crop((0,0,64,64)).getchannel('A').getbbox()[3]==60
        assert (out/'player.txt').read_text().splitlines()[0]=='PZCHAR1 1 3'
        try:export(src,out,8)
        except ValueError:pass
        else:raise AssertionError('budget not enforced')
        Image.new('RGB',(100,100)).save(src/'run.png')
        try:export(src,out,3)
        except ValueError:pass
        else:raise AssertionError('opaque background accepted')
    print('PASS: transparent frame import, animation sampling, anchor, manifest and memory cap')

def probe(game):
    import pzmap
    from collections import Counter
    p=game/'media/texturepacks/Characters.pack'
    print('Character pack:',p)
    try:
        pack=pzmap.TexturePack.from_path(str(p)); names=[t.name for page in pack.pages for t in page.textures]
        print('Pages:',len(pack.pages),'sprites:',len(names))
        candidates=[n for n in names if re.search(r'idle|walk|run|bob|kate|male|female|zombie',n,re.I)]
        report=BASE/'character-names.txt'; report.write_text('\n'.join(names),encoding='utf-8')
        print('Candidate names:',len(candidates)); print('\n'.join(candidates[:60])); print('Full index:',report)
    except Exception as e: print('Character pack parser unavailable:',repr(e))
    for rel in ('media/models_X/Skinned','media/anims_X/Bob','media/anims_X/Kate'):
        root=game/rel; files=sorted(p.relative_to(game).as_posix() for p in root.rglob('*') if p.is_file()); print(rel,len(files),'files'); print('\n'.join(files[:25]))

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--self-test',action='store_true'); ap.add_argument('--probe',action='store_true'); ap.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid')); args=ap.parse_args()
    if args.self_test:selftest()
    elif args.probe:probe(args.game)
    else:
        header=(BASE/'assets/map.txt').read_text().splitlines()[0].split()
        if header[0]!='PZ3D3':raise ValueError('Export map assets first')
        export(BASE/'player_frames',BASE/'assets',int(header[1]))
