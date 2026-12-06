"""Optional local-only UI + zombie art and furniture placement export. No PC assets bundled."""
from pathlib import Path
from collections import defaultdict
from io import BytesIO
import argparse,re,tempfile,math
from PIL import Image
from import_gameplay import parse_items
from export_assets import map_tiles
import collision
ROOT=Path(__file__).resolve().parent
GAME=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid')
DIRECTIONS='89632147'
ITEMS=('Apple','WaterBottleFull','Bandage','BaseballBat','Axe','RippedSheets','Jacket_Black','Bag_Schoolbag','Torch','Battery','Chocolate','Orange')
MOODLES=('Hungry','Thirsty','Endurance','Bleeding','Sick','Pain','HeavyLoad','Injured')
BODY_PARTS=('left-hand','right-hand','lower-left-arm','lower-right-arm','upper-left-arm','upper-right-arm','chest','abdomen','head','neck','groin','left-thigh','right-thigh','left-calf','right-calf','left-foot','right-foot')

def compose_health(panels):
    # PZ body-part textures share an original untrimmed canvas; do not crop each part independently.
    parts=[panels.get('part'+str(i)) for i in range(17)]
    if any(im is None or not im.getchannel('A').getbbox() for im in parts):return None,[]
    size=parts[0].size
    if any(im.size!=size for im in parts):return None,[]
    canvas=Image.new('RGBA',size)
    for im in parts:canvas.alpha_composite(im)
    outline=panels.get('outline')
    if outline is not None and outline.size==size:canvas.alpha_composite(outline)
    bounds=canvas.getchannel('A').getbbox()
    if not bounds:return None,[]
    l,t,r,b=bounds;scale=min(79/(r-l),110/(b-t));w,h=max(1,round((r-l)*scale)),max(1,round((b-t)*scale));ox=(79-w)//2;oy=(110-h)//2
    result=Image.new('RGBA',(79,110));result.alpha_composite(canvas.crop(bounds).resize((w,h),Image.Resampling.LANCZOS),(ox,oy));regions=[]
    for im in parts:
        a,c,d,e=im.getchannel('A').getbbox();x=ox+math.floor((a-l)*w/(r-l));y=oy+math.floor((c-t)*h/(b-t));xx=ox+math.ceil((d-l)*w/(r-l));yy=oy+math.ceil((e-t)*h/(b-t));regions.append((10+x,29+y,max(1,xx-x),max(1,yy-y)))
    return result,regions


def select_zombies(names):
    idx=defaultdict(list)
    for name in names:
        m=re.fullmatch(r'(BobZ[23]?|KateZ[23]?)_([12346789])_(\w+)_(\d+)',name,re.I)
        if m: idx[m[1],m[2],m[3]].append((int(m[4]),name))
    for prefix in ('BobZ','BobZ2','BobZ3','KateZ','KateZ2','KateZ3'):
        # Legacy clips vary by installation. Prefer locomotion, never attack or death frames.
        for state in ('Walk','ZombieWalk','ZombieWalk1','Walk1','Run'):
            seq=[sorted(idx[prefix,d,state]) for d in DIRECTIONS]
            if all(len(q)>=2 for q in seq):
                return [[q[k*len(q)//min(4,len(q))][1] for k in range(min(4,len(q)))] for q in seq]
    return [[] for _ in DIRECTIONS]

def extract(pack,needed):
    result={}
    for page in pack.pages:
        matches=[t for t in page.textures if t.name in needed and t.name not in result]
        if not matches:continue
        atlas=Image.open(BytesIO(page.png)).convert('RGBA')
        for t in matches:
            if not (0<t.ow<=2048 and 0<t.oh<=2048 and 0<=t.ox<=t.ow-t.w and 0<=t.oy<=t.oh-t.h and 0<=t.x<t.x+t.w<=atlas.width and 0<=t.y<t.y+t.h<=atlas.height):continue
            im=Image.new('RGBA',(t.ow,t.oh));im.paste(atlas.crop((t.x,t.y,t.x+t.w,t.y+t.h)),(t.ox,t.oy));result[t.name]=im
    return result

def build_atlas(zseq,zimages,icons,panels=None,moodles=None):
    atlas=Image.new('RGBA',(512,512));counts=[0]*8;present=[0]*16
    if all(zseq) and all(n in zimages and zimages[n].getchannel('A').getbbox() for q in zseq for n in q):
        # Match survivor exporter: fixed bottom-center anchor and one common scale.
        bounds=[]
        for q in zseq:
            for n in q:
                im=zimages[n];l,t,r,b=im.getchannel('A').getbbox();bounds.append((l-im.width//2,t-im.height,r-im.width//2,b-im.height))
        half=max(max(-v[0],v[2]) for v in bounds);top=min(v[1] for v in bounds);bottom=max(v[3] for v in bounds);w=max(2*half,1);h=max(bottom-top,1);scale=min(60/w,50/h);dims=(max(1,round(w*scale)),max(1,round(h*scale)))
        for d,q in enumerate(zseq):
            counts[d]=len(q)
            for k,n in enumerate(q):
                im=zimages[n];cell=Image.new('RGBA',(w,h));cell.alpha_composite(im,(half-im.width//2,-top-im.height));cell=cell.resize(dims,Image.Resampling.LANCZOS);slot=d*4+k;atlas.paste(cell,(slot%8*64+(64-dims[0])//2,slot//8*64+60-dims[1]))
    for i,im in icons.items():
        if not 0<=i<16 or not im.getchannel('A').getbbox():continue
        im=im.crop(im.getchannel('A').getbbox());im.thumbnail((30,30),Image.Resampling.LANCZOS);atlas.paste(im,(i*32+(32-im.width)//2,256+(32-im.height)//2));present[i]=1
    panels=panels or {}
    for key,box in {"body":(0,288,128,128),"title":(128,288,128,32)}.items():
        im=panels.get(key)
        if im is not None and im.getchannel("A").getbbox():
            x,y,w,h=box
            if key=="body":
                im=im.resize((w,h),Image.Resampling.LANCZOS);atlas.alpha_composite(im,(x,y))
            else:atlas.alpha_composite(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
    for (kind,level),im in (moodles or {}).items():
        if not (0<=kind<8 and 0<=level<4) or not im.getchannel('A').getbbox():continue
        im=im.crop(im.getchannel('A').getbbox());im.thumbnail((30,30),Image.Resampling.LANCZOS)
        atlas.alpha_composite(im,(256+kind*32+(32-im.width)//2,320+level*32+(32-im.height)//2))
    return atlas,counts,present

def furniture_type(props):
    kind=next((str(v).lower() for k,v in props.items() if k.lower()=='container'),'')
    if kind in ('fridge','freezer'):return 1
    if kind in ('medicine','medical','bathroomcabinet'):return 2
    if kind in ('wardrobe','dresser','clothingrack'):return 3
    if kind in ('counter','cupboard','crate','shelves','cabinet'):return 4
    return 0

def run(game,project):
    import pzmap
    out=project/'assets';map_lines=(out/'map.txt').read_text().splitlines();mp=int(map_lines[0].split()[1]);cp=int((out/'player.txt').read_text().split()[1]);
    if mp+cp+2>21:raise ValueError('No spare texture page for art; original assets unchanged')
    items={}
    for p in sorted((game/'media/scripts').rglob('*.txt')):items.update(parse_items(p.read_text(encoding='utf-8-sig',errors='replace')))
    candidates={i:['Item_'+items[name]['Icon'],items[name]['Icon']] for i,name in enumerate(ITEMS) if 'Icon' in items[name]}
    candidates[7]=['Item_Backpack_Black','Item_Backpack_Blue','Backpack_Black','Backpack_Blue','Item_Bag_Schoolbag']
    candidates.update({13:["Icon_InventoryBasic"],14:["Container_Shelf"],15:["Panel_Icon_Pin"]})
    panel_names={"outline":["bps_male_outlines"],"title":["Panel_TitleBar"]};panel_names.update({"part"+str(i):["bps_male_"+name] for i,name in enumerate(BODY_PARTS)})
    panels={};icons={};found={};allnames=[];moodles={};moodle_found={}
    for filename in ('UI2.pack','UI.pack'):
        p=game/'media/texturepacks'/filename
        if not p.exists():continue
        pack=pzmap.TexturePack.from_path(str(p));names={t.name.lower().replace("\\","/"):t.name for page in pack.pages for t in page.textures};allnames.extend(names.values());choice={i:next((names[n.lower()] for n in ns if n.lower() in names),None) for i,ns in candidates.items() if i not in icons};images=extract(pack,{v for v in choice.values() if v})
        for i,n in choice.items():
            if n in images:icons[i]=images[n];found[i]=n
        basenames={k.rsplit("/",1)[-1].removesuffix(".png"):v for k,v in names.items()}
        moodle_names={}
        for k,name in enumerate(MOODLES):
            for level in range(4):
                if (k,level) in moodles:continue
                opts=[f'Moodle_Icon_{name}{level+1}',f'Moodle_Icon_{name}_{level+1}',f'Moodle_Icon_{name}']
                n=next((basenames.get(o.lower()) for o in opts if basenames.get(o.lower())),None)
                if n:moodle_names[k,level]=n
        moodle_images=extract(pack,set(moodle_names.values())) if moodle_names else {}
        for key,n in moodle_names.items():
            im=moodle_images.get(n)
            if im is not None and im.getchannel('A').getbbox():moodles[key]=im;moodle_found[key]=n
        # Some packs use paths or .png suffixes in names.
        for i,opts in candidates.items():
            if i in icons:continue
            n=next((basenames.get(o.lower()) for o in opts if basenames.get(o.lower())),None)
            if n:
                im=extract(pack,{n}).get(n)
                if im is not None:icons[i]=im;found[i]=n
        for key,opts in panel_names.items():
            if key in panels:continue
            n=next((names.get(o.lower()) or basenames.get(o.lower()) for o in opts if names.get(o.lower()) or basenames.get(o.lower())),None)
            if n:
                im=extract(pack,{n}).get(n)
                if im is not None:panels[key]=im
    for key,opts in panel_names.items():
        if key in panels:continue
        for n in opts:
            for path in (game/"media/ui"/(n+".png"),game/"media/ui/BodyParts"/(n+".png")):
                if path.is_file():panels[key]=Image.open(path).convert("RGBA");break
            if key in panels:break
    for k,name in enumerate(MOODLES):
        for level in range(4):
            if (k,level) in moodles:continue
            for n in (f'Moodle_Icon_{name}{level+1}',f'Moodle_Icon_{name}_{level+1}',f'Moodle_Icon_{name}'):
                path=game/'media/ui'/(n+'.png')
                if path.is_file():moodles[k,level]=Image.open(path).convert('RGBA');moodle_found[k,level]=n;break
    body,regions=compose_health(panels)
    if body is not None:panels["body"]=body
    else:print("HEALTH ART INCOMPLETE: missing or incompatible masks:", [BODY_PARTS[i] for i in range(17) if "part"+str(i) not in panels]);print("Using fallback health diagram; send ui-names.txt if this occurs.")
    pack=pzmap.TexturePack.from_path(str(game/'media/texturepacks/Characters.pack'));znames=[t.name for p in pack.pages for t in p.textures];seq=select_zombies(znames);zimages=extract(pack,{n for q in seq for n in q});atlas,counts,present=build_atlas(seq,zimages,icons,panels,moodles)
    # Keep only furniture on exported map coordinates. Original tile defs identify container type.
    coords={(int(l.split()[0]),int(l.split()[1])) for l in map_lines[1:] if len(l.split())==10 or int(l.split()[10])==0};defs,_=collision.read_definitions(game);furniture=sorted({(x,y,k) for x,y,n in map_tiles(game,side=48) if (x,y) in coords and (k:=furniture_type(defs.get(n,{})))})[:128]
    with tempfile.TemporaryDirectory(dir=project) as tmp:
        stage=Path(tmp);atlas.save(stage/'extra.png');(stage/'extra.txt').write_text('PZEXTRA4\n'+' '.join(map(str,counts))+'\n'+' '.join(map(str,present))+'\n'+' '.join(str(int(k in panels and bool(panels[k].getchannel('A').getbbox()))) for k in ('body','title'))+'\n'+str(int(bool(regions)))+'\n'+''.join(' '.join(map(str,r))+'\n' for r in regions)+' '.join(str(int((k,l) in moodles and bool(moodles[k,l].getchannel('A').getbbox()))) for l in range(4) for k in range(8))+'\n',encoding='ascii');(stage/'containers.txt').write_text('PZFURN1 '+str(len(furniture))+'\n'+''.join(' '.join(map(str,f))+'\n' for f in furniture),encoding='ascii');
        for p in stage.iterdir():p.replace(out/p.name)
    (project/'extra-art-preview.png').write_bytes((out/'extra.png').read_bytes());(project/'ui-names.txt').write_text('\n'.join(sorted(set(allnames))),encoding='utf-8');print('Health body masks:',sum('part'+str(i) in panels for i in range(17)),'/ 17; aligned:',bool(regions));print('Original panels:',list(panels));print('Original icons:',found);print('Original moodle slots:',len(moodles),'/ 32',moodle_found);print('Zombie frames per direction:',counts);print('Furniture containers:',len(furniture));print('Combined texture MiB:',mp/2+cp/2+1);print('PASS: local export; missing artwork uses previous fallback')

def selftest():
    names=[f'BobZ_{d}_Walk_{i}' for d in DIRECTIONS for i in range(9)];q=select_zombies(names);assert all(len(x)==4 for x in q);im=Image.new('RGBA',(80,100));im.paste((200,50,40,255),(20,10,60,90));a,c,p=build_atlas(q,{n:im for n in names},{0:im});assert sum(c)==32 and p[0] and a.crop((0,0,64,64)).getchannel('A').getbbox()[3]==60;a2,_,_=build_atlas(q,{n:im for n in names},{0:im},{'body':im,'title':im});assert a2.crop((0,288,128,416)).getchannel('A').getbbox() and a2.crop((128,288,256,320)).getchannel('A').getbbox();assert furniture_type({'container':'fridge'})==1;assert furniture_type({'container':'dresser'})==3;assert not furniture_type({'container':'unknown'});parts={}
    for i in range(17):
        mask=Image.new('RGBA',(100,200));x=10+(i%4)*20;y=10+(i//4)*30;mask.paste((180,180,180,255),(x,y,x+10,y+20));parts['part'+str(i)]=mask
    body,regions=compose_health(parts);assert body.size==(79,110) and len(regions)==17 and all(10<=x<89 and 29<=y<139 and x+w<=89 and y+h<=139 for x,y,w,h in regions);del parts['part1'];assert compose_health(parts)==(None,[]);print('PASS: zombie selection, atlas placement, original-mask alignment, icon slots and furniture classification')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--game',type=Path,default=GAME);ap.add_argument('--self-test',action='store_true');a=ap.parse_args();selftest() if a.self_test else run(a.game,ROOT)
