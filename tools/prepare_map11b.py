#!/usr/bin/env python3
"""Export actual local Build 41 vector geography as 256px cell maps + overview.
No gameplay assets or World12 files are rewritten. No synthetic geography.
"""
import argparse, math, struct, sys, tempfile, zlib, shutil, os
from pathlib import Path
from PIL import Image, ImageDraw
from prepare_visuals1010 import raw_rgba4, cells
from prepare_spawns import marker

BG=(222,218,195,255)
SIZE=256

def tag(e): return e.tag.rsplit('}',1)[-1]
def color_for(p,forest):
    if 'building' in p: return (145,124,95,255)
    if p.get('natural')=='water' or 'water' in p or 'waterway' in p: return (93,135,160,255)
    if 'highway' in p or 'road' in p: return (172,164,140,255)
    if 'railway' in p: return (113,107,94,255)
    if forest or p.get('natural') in ('wood','forest') or p.get('landuse')=='forest': return (129,151,91,255)
    if p.get('landuse') or p.get('leisure'): return (190,191,142,255)
    return None

def draw_cell(im,cell,forest):
    draw=ImageDraw.Draw(im); count=0; scale=im.width/300
    for feature in cell:
        if tag(feature)!='feature': continue
        prop={e.get('name',e.get('key','')):e.get('value','') for e in feature.iter() if tag(e)=='property'}
        c=color_for(prop,forest)
        if c is None: continue
        for geom in feature.iter():
            if tag(geom)!='geometry': continue
            typ=geom.get('type','').lower()
            groups=[g for g in geom if tag(g)=='coordinates'] or [geom]
            for group in groups:
                pts=[]
                for p in group.iter():
                    if tag(p)!='point': continue
                    x,y=float(p.attrib['x']),float(p.attrib['y'])
                    if not math.isfinite(x) or not math.isfinite(y) or abs(x)>1200 or abs(y)>1200: raise ValueError('Unexpected map geometry; refusing inaccurate conversion')
                    pts.append((x*scale,y*scale))
                if len(pts)>=3 and 'polygon' in typ:
                    draw.polygon(pts,fill=c);count+=1
                    if 'building' in prop:draw.line(pts+[pts[0]],fill=(113,98,77,255),width=1)
                elif len(pts)>=2 and ('line' in typ or 'highway' in prop):
                    width=max(1,round(scale*(6 if prop.get('highway') in ('primary','secondary','trunk','motorway') else 3)))
                    draw.line(pts,fill=(126,121,105,255),width=width+2);draw.line(pts,fill=c,width=width);count+=1
    return count

def write_map(path,ident,bounds,im):
    raw=raw_rgba4(im);path.write_bytes(struct.pack('<8s9I',b'PZMAP1\0\0',SIZE,*ident,*bounds)+raw+struct.pack('<I',zlib.crc32(raw)))

def export(game,world,out):
    ident=marker(world);base=game/'media/maps/Muldraugh, KY';main=base/'worldmap.xml';forest=base/'worldmap-forest.xml'
    if not main.is_file(): raise ValueError('Original worldmap.xml not found in media/maps/Muldraugh, KY; no substitute generated')
    if out.resolve()==world.resolve() or world.resolve() in out.resolve().parents or out.resolve()==game.resolve() or game.resolve() in out.resolve().parents:raise ValueError('Output must be outside World12 and the PC game')
    if out.exists():raise ValueError(f'{out} already exists; move the old map11b folder aside if you want to regenerate only the map')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='pzmap11b-') as temp:
        tmp=Path(temp); png=tmp/'png';png.mkdir(); tiles=set(); count=0; main_count=0
        for src in (forest,main):
            if not src.is_file():continue
            for x,y,cell in cells(src):
                p=png/f'{x}_{y}.png';im=Image.open(p).convert('RGBA') if p.exists() else Image.new('RGBA',(SIZE*2,SIZE*2),BG)
                n=draw_cell(im,cell,src==forest);count+=n
                if src==main:main_count+=n
                if n or p.exists(): im.save(p);tiles.add((x,y))
        if not main_count or not tiles:raise ValueError('No supported original map geometry parsed; no placeholder produced')
        x0=min(x for x,y in tiles);y0=min(y for x,y in tiles);side=max(max(x for x,y in tiles)-x0+1,max(y for x,y in tiles)-y0+1)
        bounds=(x0*300,y0*300,(x0+side)*300,(y0+side)*300)
        if not(bounds[0]<=ident[0]<bounds[2] and bounds[1]<=ident[1]<bounds[3]):raise ValueError('Original map bounds exclude World12 spawn; verify same Build 41 map')
        stage=Path(tempfile.mkdtemp(prefix='.map11b-',dir=out.parent))
        try:
            # Overview is composed from the same original geometry, not the collision grid.
            res=max(SIZE,min(2048,side*32));overview=Image.new('RGBA',(res,res),BG)
            for i,(x,y) in enumerate(sorted(tiles)):
                with Image.open(png/f'{x}_{y}.png') as full:im=full.convert('RGBA').resize((SIZE,SIZE),Image.Resampling.LANCZOS)
                write_map(stage/f'{x}_{y}.pzm',ident,(x*300,y*300,(x+1)*300,(y+1)*300),im)
                a,b=round((x-x0)*res/side),round((y-y0)*res/side);c,d=round((x-x0+1)*res/side),round((y-y0+1)*res/side)
                if c>a and d>b:overview.paste(im.resize((c-a,d-b),Image.Resampling.LANCZOS),(a,b))
                if i and i%250==0:print(f'Encoded {i}/{len(tiles)} original map cells',flush=True)
            write_map(stage/'overview.pzm',ident,bounds,overview.resize((SIZE,SIZE),Image.Resampling.LANCZOS))
            (stage/'report.txt').write_text(f'Original Build 41 vector map\nFeatures: {count}\nDetailed cells: {len(tiles)}\nBounds: {bounds}\nWorld identity: {ident}\n',encoding='utf-8')
            stage.rename(out)
        except BaseException:
            shutil.rmtree(stage,ignore_errors=True);raise
    print(f'PASS: {count} original vector features; {len(tiles)} detailed map cells and overview. World12 unchanged.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--game',type=Path,required=True);ap.add_argument('--world',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--confirm-build41',action='store_true',required=True);a=ap.parse_args()
    try:export(a.game,a.world,a.out)
    except (OSError,ValueError,KeyError,OverflowError) as e:sys.exit('FAIL: '+str(e))
