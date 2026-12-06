#!/usr/bin/env python3
"""Read-only local Build 41 map export. Does not regenerate World12.
By default draw its actual vector geography, not a hand-drawn map. For an owned
original raster use --image with verified absolute --bounds X0 Y0 X1 Y1.
"""
import argparse, array, math, struct, sys, zlib
from pathlib import Path
from xml.etree import ElementTree as ET
from prepare_spawns import marker, locate_install
from PIL import Image, ImageDraw

def cells(path):
    for _,cell in ET.iterparse(path,events=('end',)):
        if cell.tag.rsplit('}',1)[-1]!='cell':continue
        x,y=int(cell.attrib['x']),int(cell.attrib['y'])
        if not 0<=x<10000 or not 0<=y<10000:raise ValueError('Invalid vector cell coordinate')
        yield x,y,cell
        cell.clear()

def square(bounds):
    x,y,xx,yy=bounds
    side=max(xx-x,yy-y)
    return x,y,x+side,y+side

def render(game,sz):
    base=game/'media'/'maps'/'Muldraugh, KY'
    main=base/'worldmap.xml';forest=base/'worldmap-forest.xml'
    if not main.is_file():raise ValueError('Missing original worldmap.xml (use original raster and verified bounds if necessary)')
    src=[p for p in (forest,main) if p.is_file()];bounds=None
    for p in src:
        for x,y,_ in cells(p):
            a,b,c,d=x*300,y*300,(x+1)*300,(y+1)*300
            bounds=(a,b,c,d) if bounds is None else (min(bounds[0],a),min(bounds[1],b),max(bounds[2],c),max(bounds[3],d))
    if bounds is None:raise ValueError('No map vector cells')
    bounds=square(bounds);x0,y0,x1,y1=bounds
    # Antialias on PC; the console gets a single bounded overview texture.
    res=sz*4;im=Image.new('RGBA',(res,res),(222,218,197,255));draw=ImageDraw.Draw(im);count=0
    for p in src:
        for x,y,cell in cells(p):
            for feature in cell.findall('feature'):
                prop={a.get('name',a.get('key','')):a.get('value','') for a in feature.iter('property')}
                if 'building' in prop:color=(122,111,105,255)
                elif prop.get('natural')=='water' or 'water' in prop or 'waterway' in prop:color=(106,158,181,255)
                elif 'highway' in prop or 'road' in prop:color=(141,137,122,255)
                elif 'railway' in prop:color=(125,119,109,255)
                elif p==forest or prop.get('natural') in ('wood','forest') or prop.get('landuse')=='forest':color=(141,166,114,255)
                elif 'landuse' in prop:color=(195,196,155,255)
                else:continue
                for geom in feature.iter('geometry'):
                    typ=geom.get('type','').lower()
                    groups=list(geom.findall('coordinates')) or [geom]
                    for group in groups:
                        pts=[]
                        for point in group.iter('point'):
                            a,b=float(point.attrib['x']),float(point.attrib['y'])
                            if not math.isfinite(a) or not math.isfinite(b) or abs(a)>1200 or abs(b)>1200:raise ValueError('Unexpected vector geometry')
                            pts.append(((x*300+a-x0)*res/(x1-x0),(y*300+b-y0)*res/(y1-y0)))
                        if len(pts)>=3 and 'polygon' in typ:draw.polygon(pts,fill=color);count+=1
                        elif len(pts)>=2 and ('line' in typ or 'highway' in prop):draw.line(pts,fill=color,width=max(2,res//512));count+=1
    if not count:raise ValueError('No supported original map geometry; no placeholder produced')
    print(f'{count} original vector features drawn (simplified overview, not original paper artwork).')
    return im.resize((sz,sz),Image.Resampling.LANCZOS),bounds

def raw_rgba4(im):
    w,h=im.size
    if w!=h or w not in (256,512):raise ValueError('Expected 256 or 512 square')
    buf=array.array('H',[0])*(w*h)
    for k,(r,g,b,a) in enumerate(im.convert('RGBA').getdata()):
        x,y=k%w,k//w
        pos=((y//8)*(w//8)+x//8)*64+((x&1)|((y&1)<<1)|((x&2)<<1)|((y&2)<<2)|((x&4)<<2)|((y&4)<<3))
        buf[pos]=((r&240)<<8)|((g&240)<<4)|(b&240)|(a>>4)
    if sys.byteorder!='little':buf.byteswap()
    return buf.tobytes()

def export(game,world,out,sz=256,image=None,bounds=None):
    ident=marker(world)
    if image:
        if bounds is None:raise ValueError('Original raster requires known absolute world bounds')
        x,y,xx,yy=bounds
        if not(0<=x<xx<=3000000 and 0<=y<yy<=3000000):raise ValueError('Invalid bounds')
        # Letterbox the source raster into square coordinate bounds, not a stretched map.
        im=Image.open(image).convert('RGBA');side=max(xx-x,yy-y);w=max(1,round(sz*(xx-x)/side));h=max(1,round(sz*(yy-y)/side));canvas=Image.new('RGBA',(sz,sz),(222,218,197,255));canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(0,0));im=canvas;bounds=square(bounds)
    else:im,bounds=render(game,sz)
    if not (bounds[0]<=ident[0]<bounds[2] and bounds[1]<=ident[1]<bounds[3]):raise ValueError('Map bounds exclude current world spawn')
    if world.resolve() in out.resolve().parents or (game and game.resolve() in out.resolve().parents):raise ValueError('Use separate output; never write inside World12 or game')
    raw=raw_rgba4(im);data=struct.pack('<8s9I',b'PZMAP1\0\0',sz,*ident,*bounds)+raw+struct.pack('<I',zlib.crc32(raw))
    out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix(out.suffix+'.tmp');tmp.write_bytes(data);tmp.replace(out);print(f'PASS: {out} ({sz}x{sz}); game and World12 unchanged.')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--game',type=Path);ap.add_argument('--world',type=Path,required=True);ap.add_argument('--output',type=Path,default=Path('map1010.pzm'));ap.add_argument('--image',type=Path);ap.add_argument('--bounds',type=int,nargs=4);ap.add_argument('--size',type=int,choices=(256,512),default=256);ap.add_argument('--confirm-build41',action='store_true',required=True);a=ap.parse_args()
    try:
        game=a.game or (None if a.image else next((g for g in locate_install() if (g/'media'/'maps').is_dir()),None))
        if game is None and not a.image:raise ValueError('Supply --game with local Build 41 path')
        export(game,a.world,a.output,a.size,a.image,a.bounds)
    except (ValueError,OSError,ET.ParseError,KeyError,struct.error) as e:ap.error(str(e))
if __name__=='__main__':main()
