"""Local-only asset exporter for the first 3DS rendering experiment."""
from pathlib import Path
from io import BytesIO
import argparse, tempfile, struct, os
from PIL import Image

BASE = Path(__file__).resolve().parent
SIZE = 512
LIMIT = 8
PACKS = ('Tiles1x.floor.pack','Tiles1x.pack','JumboTrees1x.pack','Overlays1x.pack','Erosion.pack','Tiles2x.floor.pack','Tiles2x.pack','JumboTrees2x.pack','Overlays2x.pack')

def map_tiles(game, side=24, all_layers=False):
    import pzmap
    root = game / 'media/maps/Muldraugh, KY'
    region=tuple(map(int,os.environ.get('PZ_REGION','44,6,0,0').split(',')))
    if len(region)!=4 or min(region)<0 or region[2]+side>300 or region[3]+side>300:raise ValueError('Region must be cellX,cellY,offsetX,offsetY within a 300x300 cell')
    cellx,celly,ox,oy=region
    h = root/f'{cellx}_{celly}.lotheader' 
    raw = h.read_bytes()
    version, count = struct.unpack_from('<II', raw)
    if version != 0 or not 0 < count < 100000:
        raise ValueError('Expected verified legacy version-0 map header')
    with tempfile.TemporaryDirectory() as tmp:
        fixed = Path(tmp)/h.name
        fixed.write_bytes(raw[4:])
        header = pzmap.LotHeader.from_path(str(fixed),cellx,celly,pzmap.Build.B41)
        cell = pzmap.Cell.from_path(str(root/f'world_{cellx}_{celly}.lotpack'),cellx,celly,pzmap.Build.B41,header.min_layer,header.max_layer)
        names = list(header.strings)
        assert len(names)==count
        indices = cell.tiles_bytes()
        offsets = cell.offsets_bytes()
        tiles = []
        squares = set()
        for i,(block,layer,x,y,room) in enumerate(struct.iter_unpack('<IiIIi',cell.squares_bytes())):
            if layer < 0 or layer > (3 if all_layers else 0): continue
            bx,by = divmod(block,30)
            x,y = bx*10+x-ox,by*10+y-oy
            if not (0<=x<side and 0<=y<side): continue
            squares.add((x,y))
            start,end=struct.unpack_from('<QQ',offsets,i*8)
            if not 0<=start<=end<=len(indices)//4: raise ValueError('Bad tile offsets')
            for j in range(start,end):
                t=struct.unpack_from('<i',indices,j*4)[0]
                if not 0<=t<len(names): raise ValueError(f'Bad tile index {t}')
                tiles.append((x,y,names[t],layer,room) if all_layers else (x,y,names[t]))
    if not tiles or len(tiles)>50000 or len(squares)>side*side: raise ValueError('Unexpected tile count')
    print('Map squares:',len(squares),'placements:',len(tiles))
    return sorted(tiles,key=lambda t:(t[0]+t[1],t[0]))

def extract(game,needed):
    import pzmap
    sprites={}
    for filename in PACKS:
        path=game/'media/texturepacks'/filename
        if not path.exists(): continue
        pack=pzmap.TexturePack.from_path(str(path))
        for page in pack.pages:
            matches=[t for t in page.textures if t.name in needed and t.name not in sprites]
            if not matches: continue
            atlas=Image.open(BytesIO(page.png)).convert('RGBA')
            for t in matches:
                sprite=atlas.crop((t.x,t.y,t.x+t.w,t.y+t.h))
                restored=Image.new('RGBA',(t.ow,t.oh))
                restored.paste(sprite,(t.ox,t.oy))
                if '2x' in filename:
                    restored=restored.resize((max(1,(t.ow+1)//2),max(1,(t.oh+1)//2)),Image.Resampling.LANCZOS)
                    print('2x fallback:',t.name)
                sprites[t.name]=restored
        print('Scanned:',filename)
        if needed.issubset(sprites): break
    missing=needed-sprites.keys()
    if missing: print('Missing texture names:',sorted(missing))
    if not sprites: raise ValueError('No sprites extracted')
    return sprites

class AtlasLimit(ValueError):
    pass

def split_free(rects, used):
    ux,uy,uw,uh=used
    result=[]
    for x,y,w,h in rects:
        if ux>=x+w or ux+uw<=x or uy>=y+h or uy+uh<=y:
            result.append((x,y,w,h)); continue
        if ux>x: result.append((x,y,ux-x,h))
        if ux+uw<x+w: result.append((ux+uw,y,x+w-ux-uw,h))
        if uy>y: result.append((x,y,w,uy-y))
        if uy+uh<y+h: result.append((x,uy+uh,w,y+h-uy-uh))
    result=list(dict.fromkeys(result))
    return [r for i,r in enumerate(result) if not any(
        i!=j and q[0]<=r[0] and q[1]<=r[1] and
        q[0]+q[2]>=r[0]+r[2] and q[1]+q[3]>=r[1]+r[3]
        for j,q in enumerate(result))]

def build_atlases(sprites):
    cropped=[]
    for name,im in sprites.items():
        box=im.getchannel('A').getbbox()
        if box is None: continue
        x,y,_,_=box
        cropped.append((name,im.crop(box),x-im.width//2,y+16-im.height))
    pages=[]; free=[]; coords={}
    for name,im,dx,dy in sorted(cropped,key=lambda t:(-max(t[1].size),-t[1].width*t[1].height,t[0])):
        w,h=im.size; rw,rh=w+2,h+2
        if rw>SIZE or rh>SIZE: raise AtlasLimit('Sprite too large: '+name)
        choices=[]
        for i,rects in enumerate(free):
            for x,y,fw,fh in rects:
                if rw<=fw and rh<=fh:
                    choices.append((min(fw-rw,fh-rh),max(fw-rw,fh-rh),i,y,x))
        if choices:
            _,_,i,y,x=min(choices)
        else:
            if len(pages)>=LIMIT: raise AtlasLimit('Atlas memory cap exceeded')
            i=len(pages); x=y=0
            pages.append(Image.new('RGBA',(SIZE,SIZE)))
            free.append([(0,0,SIZE,SIZE)])
        free[i]=split_free(free[i],(x,y,rw,rh))
        pages[i].paste(im,(x+1,y+1))
        coords[name]=(i,x+1,y+1,w,h,dx,dy)
    return pages,coords

def open_door_candidates(defs,door_map):
    # Legacy door sheets normally use closed N/W then open N/W. Require the
    # local metadata's explicit open flag before using the +2 variant.
    import collision
    result={}
    for name,flag in door_map.items():
        if not flag or not name.startswith('fixtures_doors_'):continue
        prefix,num=name.rsplit('_',1)
        if not num.isdigit():continue
        props={k.lower():v for k,v in defs.get(name,{}).items()}
        try:offset=int(props.get('opentileoffset','2'))
        except ValueError:offset=2
        other=f'{prefix}_{int(num)+offset}'
        candidate={k.lower():v for k,v in defs.get(other,{}).items()};ck=collision.property_keys(defs.get(other,{}));attached='attachedn' if flag==collision.DOOR_W else 'attachedw'
        confirmed=bool('opentileoffset' in props or 'open' in ck or ('doorsound' in props and candidate.get('doorsound')==props['doorsound'] and attached in ck and not ck&{'doorn','doorw','colliden','collidew','walln','wallw','solid','solidtrans'}))
        if other!=name and other in defs and confirmed:
            result[name]=other
    return result

def write_assets(out,tiles,sprites,door_map=None,open_map=None):
    door_map=door_map or {}; open_map=open_map or {}
    # Keep the original region if possible; never exceed the Old 3DS cap.
    for side in (24,20,16,12,8):
        lo=(24-side)//2; hi=lo+side
        selected=[t for t in tiles if lo<=t[0]<hi and lo<=t[1]<hi]
        needed={t[2] for t in selected}; needed.update(open_map[n] for n in tuple(needed) if n in open_map and open_map[n] in sprites)
        try:
            pages,coords=build_atlases({n:im for n,im in sprites.items() if n in needed})
        except AtlasLimit as e:
            print(f'{side}x{side} region: {e}; trying smaller region')
            continue
        rows=[]
        for x,y,name in selected:
            if name not in coords:continue
            flag=door_map.get(name,0)
            rows.append((x,y,*coords[name],flag))
            if flag and open_map.get(name) in coords:rows.append((x,y,*coords[open_map[name]],flag*4))
        if rows: break
    else: raise ValueError('No drawable region within the atlas cap')
    out.mkdir(parents=True,exist_ok=True)
    for old in out.glob('atlas_*.png'): old.unlink()
    for i,p in enumerate(pages): p.save(out/f'atlas_{i}.png')
    with (out/'map.txt').open('w',encoding='ascii',newline='\n') as f:
        f.write(f'PZ3D3 {len(pages)} {len(rows)}\n')
        for r in rows: f.write(' '.join(map(str,r))+'\n')
    print('Export region:',f'{side}x{side}',f'({lo}..{hi-1})')
    print('Unique drawable sprites:',len(coords))
    print('Atlas pages:',len(pages),'GPU texture budget MiB:',len(pages))
    print('Draw placements:',len(rows),'missing/transparent placements:',sum(n not in coords for _,_,n in selected))
    print('Missing texture names in exported region:',sorted(needed-sprites.keys()))
    return pages,coords,rows

def selftest():
    from PIL import ImageDraw
    sprites={}
    for i in range(70):
        im=Image.new('RGBA',(256,256)); ImageDraw.Draw(im).rectangle((20+i%5,90,83+i%5,121),fill=(i+1,2,3,255)); sprites[str(i)]=im
    # The previous full-size packer needed 70 pages; crop retains original placement.
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)
        placements=[(i%24,i//24,str(i)) for i in range(70)]
        pages,coords,rows=write_assets(out,placements,sprites)
        assert len(pages)==1 and len(rows)==70
        for n,(p,x,y,w,h,dx,dy) in coords.items():
            im=sprites[n]; orig=Image.new('RGBA',(512,512)); actual=orig.copy()
            orig.alpha_composite(im,(256-im.width//2,256+16-im.height))
            actual.alpha_composite(pages[p].crop((x,y,x+w,y+h)),(256+dx,256+dy))
            assert orig.tobytes()==actual.tobytes()
        assert (out/'map.txt').read_text().splitlines()[0]=='PZ3D3 1 70'
        assert all(len(line.split())==10 for line in (out/'map.txt').read_text().splitlines()[1:])
        # Dense opaque sprites force smaller-region fallback without raising budget.
        dense={str(i):Image.new('RGBA',(250,250),(i+1,10,20,255)) for i in range(45)}
        dense_tiles=[(0,i%24,str(i)) for i in range(44)]+[(12,12,'44')]
        pages,coords,rows=write_assets(out,dense_tiles,dense)
        assert len(pages)<=LIMIT and len(rows)==1 and rows[0][:2]==(12,12)
        import collision
        door_tiles=[(2,2,'floor'),(2,2,'frame'),(2,2,'door'),(3,2,'floor'),(3,2,'wall')]
        door_sprites={n:Image.new('RGBA',(8,8),(10,20,30,255)) for n in ('floor','frame','door','wall')}
        definitions={'floor':{},'frame':{'DoorWallW':'','collideW':''},'door':{'doorW':'','collideW':''},'wall':{'WallN':''}}
        _,_,rows=write_assets(out,door_tiles,door_sprites,{'door':collision.DOOR_W})
        collision.write_collision(BASE,out,door_tiles,rows,(definitions,1))
        lines=(out/'collision.txt').read_text().splitlines()
        assert lines[0].startswith('PZCOL2 1 ')
        assert int(lines[3].split()[2])==collision.DOOR_W
        assert int(lines[3].split()[3])==collision.N
        assert sum(r[-1]==collision.DOOR_W for r in rows)==1
        defs={'fixtures_doors_01_0':{'doorW':''},'fixtures_doors_01_2':{'open':''}}
        assert open_door_candidates(defs,{'fixtures_doors_01_0':collision.DOOR_W})=={'fixtures_doors_01_0':'fixtures_doors_01_2'}
        door_sprites['open']=door_sprites['door'];_,_,rows=write_assets(out,door_tiles,door_sprites,{'door':collision.DOOR_W},{'door':'open'})
        assert sum(r[-1]==collision.DOOR_W*4 for r in rows)==1
    print('PASS: cropped atlas, alignment, budget fallback and door manifest integration')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'))
    ap.add_argument('--self-test',action='store_true')
    ap.add_argument('--check-doors',action='store_true',help='Inspect actual door properties and collision before exporting')
    args=ap.parse_args()
    if args.self_test:
        selftest()
        import collision
        collision.selftest()
    else:
        tiles=map_tiles(args.game)
        import collision
        definitions=collision.read_definitions(args.game)
        door_map={n:collision.door_flags(p) for n,p in definitions[0].items()}
        candidates=[(x,y,n) for x,y,n in tiles if n.startswith('fixtures_doors_')]
        for n in sorted({n for x,y,n in candidates}):
            print('Original door sprite:',n,'properties:',definitions[0].get(n,'NOT FOUND'),'flags:',door_map.get(n,0))
        print('Door sprite placements:',len(candidates),'recognized:',sum(bool(door_map.get(n,0)) for x,y,n in candidates))
        def check_grid(grid):
            valid=[]
            for i,v in enumerate(grid):
                x,y=i%24,i//24
                for door,wall,neighbor in ((collision.DOOR_N,collision.N,i-24 if y else -1),(collision.DOOR_W,collision.W,i-1 if x else -1)):
                    if v&door and not v&(wall|collision.SOLID) and neighbor>=0 and not grid[neighbor]&collision.SOLID:
                        valid.append((x,y,'N' if door==collision.DOOR_N else 'W'))
            print('Unobstructed door edges:',len(valid),valid)
            if not valid: raise ValueError('No usable door edges. Do not compile or install; send this log.')
            return valid
        with tempfile.TemporaryDirectory() as tmp:
            # Validate real map collision before creating textures or SD files.
            grid=collision.write_collision(args.game,Path(tmp),tiles,tiles,definitions)
            check_grid(grid)
        if args.check_doors:
            print('PASS: door preflight; no game or project assets modified')
        else:
            open_map=open_door_candidates(definitions[0],door_map)
            names={t[2] for t in tiles};open_map={k:v for k,v in open_map.items() if k in names}
            print('Open door candidates:',open_map)
            sprites=extract(args.game,names|set(open_map.values()))
            print('Open door artwork available:',{k:v for k,v in open_map.items() if v in sprites})
            # Reserve two character pages and one extra-art page.
            LIMIT=5
            with tempfile.TemporaryDirectory(dir=BASE) as tmp:
                staged=Path(tmp)
                _,_,rows=write_assets(staged,tiles,sprites,door_map,open_map)
                grid=collision.write_collision(args.game,staged,tiles,rows,definitions)
                check_grid(grid)
                if not any(r[-1] for r in rows): raise ValueError('No visible door panels exported')
                # Publish only after real collision and rendering manifest pass.
                dest=BASE/'assets'; dest.mkdir(exist_ok=True)
                for old in dest.glob('atlas_*.png'): old.unlink()
                for f in staged.iterdir(): f.replace(dest/f.name)
            print('PASS: local asset export complete; original installation unchanged')
