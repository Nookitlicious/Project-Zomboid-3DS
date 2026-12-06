#!/usr/bin/env python3
"""Experimental PC-only Build 41 ASCII DirectX model/animation renderer.
Produces private, aligned 64x64 PNGs and a manifest; NEVER writes to Steam/SD.
Requires numpy and Pillow. Preview by default; review before making an atlas.
Supports text .x, UV meshes, linear skin weights and TRS/matrix animation keys.
No general FBX, binary/compressed .x or material effects. Selected rigid weapon models use the original prop bone.
"""
import argparse,bisect,json,math,re,sys
from dataclasses import dataclass,field
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

TOKEN=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|#[^\n]*|"(?:\\.|[^"\\])*"|<[^>]*>|[{};,]|[^\s{};,]+')
I=np.eye(4,dtype=np.float64)
@dataclass
class Mesh:
    frame:str;points:np.ndarray;faces:list;uv:np.ndarray|None=None;skin:list=field(default_factory=list)
    name:str="";sections:list=field(default_factory=list)
    uv_source:str="";decl_info:dict=field(default_factory=dict)
@dataclass
class XFile:
    frames:dict=field(default_factory=dict);meshes:list=field(default_factory=list);tracks:dict=field(default_factory=dict)
    ticks:float=4800
class Reader:
    def __init__(self,path):
        raw=path.read_bytes()
        if len(raw)>32*1024*1024 or not re.match(rb'xof \d{4}txt \d{4}',raw[:16]):raise ValueError(f'Unsupported .x encoding (ASCII expected): {path.name}')
        self.ts=[m.group() for m in TOKEN.finditer(raw[16:].decode('utf-8-sig',errors='strict')) if not m.group().startswith(('//','/*','#'))];self.i=0;self.data=XFile()
    def peek(self):return self.ts[self.i] if self.i<len(self.ts) else None
    def take(self):
        if self.i>=len(self.ts):raise ValueError('Unexpected end of .x')
        s=self.ts[self.i];self.i+=1;return s
    def skip_sep(self):
        while self.peek() in (';',','):self.i+=1
    def expect(self,t):
        self.skip_sep()
        if self.take()!=t:raise ValueError('Expected '+t)
    def number(self):
        self.skip_sep();v=float(self.take())
        if not math.isfinite(v):raise ValueError('Non-finite .x numeric value')
        return v
    def integer(self,limit=1000000):
        v=self.number()
        if v<0 or v>limit or v!=int(v):raise ValueError('Invalid .x count/index')
        return int(v)
    def dword(self):
        self.skip_sep();t=self.take()
        try:v=int(t,16) if t.lower().startswith('0x') else int(t,10)
        except ValueError:raise ValueError('Invalid DeclData DWORD') from None
        if not -2147483648<=v<=4294967295:raise ValueError('DeclData DWORD out of range')
        return v & 0xffffffff
    def decldata(self,n):
        # D3DDECLTYPE DWORD widths (0..16); texture coordinates are usage 5, index 0.
        # The .x template stores tightly packed vertex elements, vertex by vertex.
        widths=(1,2,3,4,1,1,1,2,1,1,2,1,2,1,1,1,2)
        self.start();elements=[tuple(self.dword() for _ in range(4)) for _ in range(self.integer(64))]
        count=self.integer(16000000);info={'elements':elements,'dwords':count,'vertices':n}
        if any(t>=len(widths) for t,m,u,i in elements):
            for _ in range(count):self.dword()
            self.end();info['reason']='unsupported declaration type';return None,info
        stride=sum(widths[t] for t,m,u,i in elements);info['stride_dwords']=stride
        candidates=[(sum(widths[a[0]] for a in elements[:j]),t,m) for j,(t,m,u,i) in enumerate(elements) if u==5 and i==0]
        if not stride or count!=n*stride or len(candidates)!=1 or candidates[0][2]!=0:
            for _ in range(count):self.dword()
            self.end();info['reason']='layout mismatch or missing/ambiguous TEXCOORD0';return None,info
        offset,t,_=candidates[0];info['texcoord_type']=t
        arr=np.fromiter((self.dword() for _ in range(count)),dtype='<u4',count=count).reshape(n,stride)
        self.end()
        if t in (1,2,3):uv=arr[:,offset:offset+2].copy().view('<f4').astype(float)
        elif t in (15,16):uv=arr[:,offset:offset+1].copy().view('<f2').reshape(n,2).astype(float)
        elif t in (9,11):
            u=arr[:,offset:offset+1].copy().view('<i2' if t==9 else '<u2').reshape(n,2).astype(float)
            uv=np.maximum(-1,u/32767) if t==9 else u/65535
        else:info['reason']='unsupported TEXCOORD0 encoding';return None,info
        if not np.isfinite(uv).all() or (n and np.max(np.abs(uv))>1024):info['reason']='nonfinite or implausible coordinates';return None,info
        info['decoded']=True;return uv,info
    def vec(self,n):return [self.number() for _ in range(n)]
    def start(self):
        self.skip_sep();name='' if self.peek()=='{' else self.take().strip('"');self.expect('{');return name
    def end(self):self.expect('}')
    def skip_block(self):
        # Called at block name or opening brace. Unknown templates/sections are not executed.
        while self.peek() not in ('{','}',None):self.take()
        if self.peek()!='{':return
        self.take();depth=1
        while depth:
            t=self.take();depth+=(t=='{')-(t=='}')
    def parse(self):
        while self.peek() is not None:
            self.skip_sep()
            if self.peek() is None:break
            t=self.take()
            if t=='Frame':self.frame(None,0)
            elif t=='Mesh':self.mesh('')
            elif t=='AnimationSet':self.animset()
            elif t=='AnimTicksPerSecond':self.start();self.data.ticks=self.number();self.end()
            else:self.skip_block()
        return self.data
    def frame(self,parent,depth):
        if depth>128:raise ValueError('Frame nesting exceeds limit')
        name=self.start()
        if not name or name in self.data.frames:raise ValueError('Duplicate or unnamed frame')
        self.data.frames[name]=(parent,I.copy())
        while True:
            self.skip_sep();t=self.take()
            if t=='}':break
            if t=='FrameTransformMatrix':self.start();m=np.array(self.vec(16)).reshape(4,4);self.end();self.data.frames[name]=(parent,m)
            elif t=='Frame':self.frame(name,depth+1)
            elif t=='Mesh':self.mesh(name)
            else:self.skip_block()
    def mesh(self,parent):
        name=self.start();n=self.integer(100000);p=np.array([self.vec(3) for _ in range(n)]);faces=[]
        for _ in range(self.integer(200000)):
            face=[self.integer(n-1) for _ in range(self.integer(64))]
            if len(face)<3:raise ValueError('Invalid face')
            faces.extend((face[0],face[i],face[i+1]) for i in range(1,len(face)-1))
        mesh=Mesh(parent,p,faces,name=name);decl_uv=None
        while True:
            self.skip_sep();t=self.take()
            if t=='}':break
            mesh.sections.append(t)
            if t=='MeshTextureCoords':
                self.start();nuv=self.integer(100000);mesh.uv=np.array([self.vec(2) for _ in range(nuv)]);self.end()
                if nuv!=n:raise ValueError('UV vertex count mismatch')
                mesh.uv_source='MeshTextureCoords'
            elif t=='DeclData':
                decl_uv,mesh.decl_info=self.decldata(n)
            elif t=='SkinWeights':
                self.start();self.skip_sep();bone=self.take().strip('"');size=self.integer(n);ids=np.array([self.integer(n-1) for _ in range(size)],dtype=np.int64);weights=np.array(self.vec(size));m=np.array(self.vec(16)).reshape(4,4);self.end()
                if len(set(ids))!=len(ids) or np.any(weights<0) or np.any(weights>1.001):raise ValueError('Invalid skin weights')
                mesh.skin.append((bone,ids,weights,m))
            else:self.skip_block()
        if mesh.uv is None and decl_uv is not None:mesh.uv=decl_uv;mesh.uv_source="DeclData"
        if n and faces:self.data.meshes.append(mesh)
    def animset(self):
        self.start()
        while True:
            self.skip_sep();t=self.take()
            if t=='}':break
            if t!='Animation':self.skip_block();continue
            self.start();bone=None;keys={}
            while True:
                self.skip_sep();a=self.take()
                if a=='}':break
                if a=='{':bone=self.take().strip('"');self.end()
                elif a=='AnimationKey':
                    self.start();kind=self.integer(4);count=self.integer(100000);arr=[];expected={0:4,1:3,2:3,3:16,4:16}[kind]
                    for _ in range(count):
                        tick=self.integer(100000000);num=self.integer(16)
                        if num!=expected:raise ValueError('Unsupported key dimension')
                        arr.append((tick,np.array(self.vec(num))))
                    self.end()
                    if not arr or kind in keys or any(arr[j][0]<=arr[j-1][0] for j in range(1,len(arr))):raise ValueError('Duplicate or unordered animation track')
                    keys[kind]=arr
                else:self.skip_block()
            if bone and keys:
                if bone in self.data.tracks:raise ValueError('Multiple tracks for bone')
                self.data.tracks[bone]=keys

def readx(p):return Reader(p).parse()
def qrow(q):
    # DirectX stores wxyz with inverse rotation convention for animation keys.
    q=np.asarray(q,dtype=float);norm=np.linalg.norm(q)
    if norm<1e-9:raise ValueError("Degenerate animation quaternion")
    w,x,y,z=q/norm;x,y,z=-x,-y,-z
    return np.array([[1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)],[2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)],[2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)]])
def sample(keys,t,quat=False):
    if not keys:return None
    j=bisect.bisect_right([k[0] for k in keys],t)
    if j==0:return keys[0][1]
    if j==len(keys):return keys[-1][1]
    a,x=keys[j-1];b,y=keys[j];f=(t-a)/(b-a)
    if quat:
        x=x/np.linalg.norm(x);y=y/np.linalg.norm(y);dot=float(x@y)
        if dot<0:y=-y;dot=-dot
        if dot<.9995:
            theta=math.acos(max(-1,min(1,dot)));return (math.sin((1-f)*theta)*x+math.sin(f*theta)*y)/math.sin(theta)
    out=x+(y-x)*f
    return out/np.linalg.norm(out) if quat else out

def world_matrices(skeleton,clip,t):
    # Explicit parent-relative row-vector matrices. Prefer clip hierarchy when present;
    # canonical skeleton supplies unanimated ancestors and missing bind names.
    frames=dict(skeleton.frames);frames.update(clip.frames);out={};visiting=set()
    def get(name):
        if name in out:return out[name]
        if name in visiting or name not in frames:raise ValueError('Missing/cyclic bone '+name)
        visiting.add(name);parent,base=frames[name];m=base.copy();tr=clip.tracks.get(name,{})
        if 3 in tr or 4 in tr:m=sample(tr.get(3,tr.get(4)),t).reshape(4,4)
        elif tr:
            scale=np.linalg.norm(m[:3,:3],axis=1)
            if np.any(scale<1e-9):raise ValueError('Degenerate bone')
            rot=m[:3,:3]/scale[:,None]
            if 0 in tr:rot=qrow(sample(tr[0],t,True))
            if 1 in tr:scale=sample(tr[1],t)
            m[:3,:3]=scale[:,None]*rot
            if 2 in tr:m[3,:3]=sample(tr[2],t)
        if parent:m=m@get(parent)
        out[name]=m;visiting.remove(name);return m
    for name in frames:get(name)
    return out

def posed(mesh,world,rest):
    p=np.column_stack((mesh.points,np.ones(len(mesh.points))))
    if not mesh.skin:
        return (p@rest.get(mesh.frame,I))[:,:3]
    out=np.zeros((len(p),3));total=np.zeros(len(p))
    for bone,ids,weights,inv in mesh.skin:
        if bone not in world:raise ValueError('Skin bone missing from rig: '+bone)
        out[ids]+=((p[ids]@inv@world[bone])[:,:3])*weights[:,None];total[ids]+=weights
    if np.any(total<.8) or np.any(total>1.2):raise ValueError('Incomplete skin binding')
    return out/total[:,None]

def texture(path,overlays=()):
    with Image.open(path) as im:base=im.convert('RGBA')
    for p in overlays:
        with Image.open(p) as im:layer=im.convert('RGBA').resize(base.size,Image.Resampling.BILINEAR)
        if layer.getextrema()[3][0]==255:raise ValueError('Clothing overlay has no transparency: '+p.name)
        base=Image.alpha_composite(base,layer)
    return np.array(base)

def raster(parts,dir,ground,height,front=0):
    # 2x supersampling, same foot anchor as original 3DS sprites. Orthographic projection.
    size=128;rgba=np.zeros((size,size,4),dtype=np.uint8);depth=np.full((size,size),-np.inf);a=(dir-4)*math.pi/4+math.radians(front);c,s=math.cos(a),math.sin(a);right=np.array([c,0,-s]);toward=np.array([s,0,c]);pitch=math.radians(30);up=np.array([0,math.cos(pitch),0])-toward*math.sin(pitch);cam=toward*math.cos(pitch)+np.array([0,math.sin(pitch),0]);scale=96/height
    for mesh,pts,tex in parts:
        if mesh.uv is None:raise ValueError('Textured mesh has no UVs: '+(mesh.name or mesh.frame or '<unnamed>'))
        p=pts-ground;xy=np.column_stack((64+p@right*scale,120-p@up*scale));z=p@cam
        if not np.isfinite(xy).all() or np.max(np.abs(xy))>4096:raise ValueError('Pose is outside plausible actor bounds')
        for face in mesh.faces:
            ids=list(face);v=xy[ids];minx,maxx=max(0,int(math.floor(v[:,0].min()))),min(size-1,int(math.ceil(v[:,0].max())));miny,maxy=max(0,int(math.floor(v[:,1].min()))),min(size-1,int(math.ceil(v[:,1].max())))
            if minx>maxx or miny>maxy:continue
            v0,v1=v[1]-v[0],v[2]-v[0];den=v0[0]*v1[1]-v0[1]*v1[0]
            if abs(den)<1e-8:continue
            yy,xx=np.mgrid[miny:maxy+1,minx:maxx+1];dx=xx+.5-v[0,0];dy=yy+.5-v[0,1];b=(dx*v1[1]-dy*v1[0])/den;d=(v0[0]*dy-v0[1]*dx)/den;w=1-b-d;zz=w*z[ids[0]]+b*z[ids[1]]+d*z[ids[2]];sl=np.s_[miny:maxy+1,minx:maxx+1];valid=(w>=-1e-7)&(b>=-1e-7)&(d>=-1e-7)&(zz>depth[sl])
            if not valid.any():continue
            uv=w[...,None]*mesh.uv[ids[0]]+b[...,None]*mesh.uv[ids[1]]+d[...,None]*mesh.uv[ids[2]];tx=np.clip((uv[...,0]*(tex.shape[1]-1)).astype(int),0,tex.shape[1]-1);ty=np.clip((uv[...,1]*(tex.shape[0]-1)).astype(int),0,tex.shape[0]-1);color=tex[ty,tx].copy();valid&=color[...,3]>=128
            normal=np.cross(pts[ids[1]]-pts[ids[0]],pts[ids[2]]-pts[ids[0]]);length=np.linalg.norm(normal);shade=.72+.28*abs(normal@np.array([.3,.9,.3]))/length if length>1e-10 else 1; color[...,:3]=(color[...,:3]*min(1,shade)).astype(np.uint8);rgba[sl][valid]=color[valid];depth[sl][valid]=zz[valid]
    im=Image.fromarray(rgba).resize((64,64),Image.Resampling.LANCZOS);box=im.getbbox()
    if box is None or box[3]-box[1]<4 or box[2]-box[0]<3:raise ValueError('Empty or implausibly small actor frame')
    return im

def locate(root,relative):
    p=root
    for component in relative.split('/'):
        q=p/component
        if not q.exists():
            matches=[v for v in p.iterdir() if v.name.casefold()==component.casefold()]
            if len(matches)!=1:raise ValueError('Missing original asset '+relative)
            q=matches[0]
        p=q
    if not p.is_file():raise ValueError('Missing original asset '+relative)
    return p

# Numeric states match character.h. All paths selected from the user's Build 41 scan.
PLAYER=(('Idle', 0, True), ('Walk', 1, True), ('Run', 2, True), ('IdleSneak', 3, True), ('WalkSneak', 4, True), ('IdleAim1Hand', 5, True), ('AttackPunch01_Hit', 6, False), ('ClimbWindow', 7, False), ('EndDeath', 8, False), ('Sprint', 9, True), ('Shove', 10, False), ('ClimbFence', 11, False), ('AttackBat01_Hit', 12, False), ('Attack2H_Heavy01_Hit', 13, False), ('AttackFloorStamp', 14, False), ('WalkLightLimpL', 15, True), ('IdleEating1Hand', 16, True), ('DrinkFromBottle', 17, True), ('BandageLeftArm', 18, True), ('IdleLooting_Mid', 19, True), ('SitGround_Idle', 20, True), ('WalkAim1Hand', 21, True), ('WalkBwdAim1Hand', 22, True), ('IdleMaking', 23, True), ('IdleLeverOpenMid', 24, False), ('WindowStruggleSuccess', 25, False), ('WindowCloseSuccess', 26, False), ('WindowSmash', 27, False), ('Asleep', 28, True), ('SitGround_In', 29, False), ('SitGround_Out', 30, False), ('HitReact_01', 31, False), ('ClimbWindow', 32, False), ('ClimbFence', 33, False), ('IdleAimHandgun', 34, True), ('WalkAimHandgun', 35, True), ('WalkBwdAimHandgun', 36, True), ('AttackHandgun', 37, False), ('Reload_Handgun', 38, False))
ZOMBIE=(('Idle', 0, True), ('Walk', 1, True), ('Bite', 6, False), ('Crawl', 4, True), ('Idle_FloorOnBack', 8, True), ('ShoveStaggerFall_2m', 10, False), ('GetUp', 31, False), ('Idle_FloorOnFront', 20, True))
MOVEMENT={1,2,4,9,15,21,22,35,36}
CORE_PLAYER={0,1,2,3,4,9}
CORE_ZOMBIE={0,1}

def select_meshes(asset,x,full,omissions,required=False,skinned=False):
    """Preview only: omit untexturable geometry without inventing UV coordinates."""
    good=[]
    for i,m in enumerate(x.meshes):
        if m.uv is not None and (not skinned or m.skin):
            good.append(m);continue
        why='no UV coordinates' if m.uv is None else 'no skin weights'
        item=dict(asset=asset,index=i,mesh=m.name,frame=m.frame,vertices=len(m.points),triangles=len(m.faces),sections=sorted(set(m.sections)),decl_data=m.decl_info,reason=why)
        if item not in omissions:
            omissions.append(item)
            print(f'WARNING: {asset} mesh {i} ({m.name or m.frame or "unnamed"}): {why}; omitted from preview',flush=True)
        if full:raise ValueError(f'{asset}: mesh {i} {why}; full conversion blocked')
    if not good and (required or full):
        raise ValueError(f'{asset}: no usable '+('skinned ' if skinned else '')+'UV mesh; see render-report.json')
    return good

# Slots 8..31: three exact equipped weapon profiles, each retaining all 8 outfits.
# Use original prop attachment when available; no guessed grip offset.
WEAPONS={
  1: ('2handed/Baseballbat.X','2handed/BaseballBat.png',{0:'IdleBat',1:'WalkBat',2:'RunBat',3:'IdleSneak_Bat',4:'WalkSneak_Bat',5:'IdleAimBat',9:'Sprint_Bat',12:'AttackBat01_Hit',21:'WalkAimBat',22:'WalkBwdAimBat',10:'Shove_Bat',14:'AttackFloorStamp_Bat',15:'WalkLightLimpL_Bat'}),
  2: ('2handed/FireAxe.x','2handed/FireAxe.png',{0:'Idle2H_Heavy',1:'Walk2H_Heavy',2:'Run2H_Heavy',3:'IdleSneak_2H_Heavy',4:'WalkSneak_2H_Heavy',5:'IdleAim2H_Heavy',9:'Sprint2H_Heavy',13:'Attack2H_Heavy01_Hit',21:'WalkAim2H_Heavy',22:'WalkBwdAim2H_Heavy',10:'Shove_2H_Heavy',15:'WalkLightLimpL_2H_Heavy'}),
  3: ('firearm/Handgun.x','firearm/Handgun.png',{0:'IdleHandgun',1:'WalkHandgun',2:'Run_Handgun',3:'IdleSneak_Handgun',4:'WalkSneak_Handgun',9:'Sprint_Handgun',10:'Shove_Handgun',34:'IdleAimHandgun',35:'WalkAimHandgun',36:'WalkBwdAimHandgun',37:'AttackHandgun',38:'Reload_Handgun'}),
}
def prop_bone(world):
    matches=[k for k in world if re.sub(r'[^a-z0-9]','',k.lower()) in ('bip01prop1','prop1')]
    if len(matches)!=1:raise ValueError('No unique original Prop1 attachment bone; inspect rig names')
    return matches[0]

def weapon_points(mesh,local,world,bone,height):
    if mesh.skin:raise ValueError('Expected rigid weapon mesh')
    pts=posed(mesh,local,local);span=np.linalg.norm(np.ptp(pts,axis=0))
    if not .01*height<span<1.5*height:raise ValueError('Weapon model scale outside plausible range')
    result=(np.column_stack((pts,np.ones(len(pts))))@world[bone])[:,:3]
    if np.max(np.linalg.norm(result-world[bone][3,:3],axis=1))>1.5*height:raise ValueError('Weapon grip outside plausible range')
    return result

def write_preview(out,rows):
    cells=[r for r in rows if r['frame']==0]
    if not cells:return
    if len(cells)>512:
        cells=[r for r in cells if (r['actor']==0 and r['look'] in (0,4,8,16,24) and r['state'] in ((0,1,5,12,13,34,37,38) if r['look']>=8 else (0,1,2,3,4,6,7,8,9,10,12,13,14,34,35,37,38))) or (r['actor']==1 and r['look'] in (0,1,4,5))]
    width=8*64;sheet=Image.new('RGBA',(width,math.ceil(len(cells)/8)*82),(45,47,50,255));draw=ImageDraw.Draw(sheet)
    for i,r in enumerate(cells):
        x,y=i%8*64,i//8*82
        with Image.open(out/r['file']) as im:sheet.alpha_composite(im,(x,y))
        draw.text((x+1,y+64),f'{r["actor"]}/{r["look"]}/{r["state"]}/{r["dir"]}',fill='white')
    sheet.save(out/'preview.png')
    equipment=[r for r in rows if r['actor']==0 and r['look'] in (8,12,16,20,24,28) and r['state'] in (0,1,5,12,13,34,37,38) and r['dir'] in (0,2,4,6) and r['frame'] in (0,1)]
    if equipment:
        sheet=Image.new('RGBA',(8*128,math.ceil(len(equipment)/8)*146),(45,47,50,255));draw=ImageDraw.Draw(sheet)
        for i,r in enumerate(equipment):
            x,y=i%8*128,i//8*146
            with Image.open(out/r['file']) as im:sheet.alpha_composite(im.convert('RGBA').resize((128,128),Image.Resampling.NEAREST),(x,y))
            draw.text((x+2,y+128),f'{r["look"]}/{r["state"]}/{r["dir"]}/{r["frame"]}',fill='white')
        sheet.save(out/'weapons-preview.png')

def convert(game,out,full=False,front=0,appearance=None):
    root=game/'media'
    if not (root/'scripts/items.txt').is_file() or (root/'scripts/generated/items').is_dir():raise ValueError('Use genuine Build 41')
    if out.exists():raise ValueError('Choose a new output directory; existing previews are never overwritten')
    out.mkdir(parents=True)
    report=dict(schema=3,status='running',frames=0,full=full,front=front,skips=[],omitted_meshes=[],model_inventory={},weapon_profiles={},optional_cosmetics=[])
    rows=[]
    if appearance is not None:report["appearance"]=appearance
    def save_report():
        report['frames']=len(rows)
        (out/'render-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    save_report()
    try:
        render_models(root,out,full,front,rows,report,save_report,appearance) if appearance is not None else render_models(root,out,full,front,rows,report,save_report)
        write_preview(out,rows)
        report['status']='partial_preview' if report['omitted_meshes'] or report['skips'] else 'complete'
        if full:
            coverage={(r['actor'],r['look'],r['state'],r['dir']) for r in rows}
            missing=[(a,l,s,d) for a,looks,states in (((0,range(8),CORE_PLAYER),) if appearance is not None else ((0,range(8),CORE_PLAYER),(1,range(8),CORE_ZOMBIE))) for l in looks for s in sorted(states) for d in range(8) if (a,l,s,d) not in coverage]
            report['missing_core']=missing
            if missing or report['omitted_meshes']:raise ValueError('Expanded atlas missing required original clips or geometry; see report')
            report['status']='complete_with_missing_clips' if report['skips'] else 'complete'
        # An incomplete preview is deliberately not installable.
        if report['status'] in ('complete','complete_with_missing_clips'):
            (out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
        save_report()
        print(('PASS: expanded atlas manifest created; inspect report and preview before packing.' if full else 'PASS: local preview created; inspect preview.png before packing or installing.') if report['status'] in ('complete','complete_with_missing_clips') else 'PARTIAL: preview created with omissions; do not pack or install.',flush=True)
    except Exception as e:
        report['status']='failed';report['error']=str(e);report['error_type']=type(e).__name__
        save_report()
        try:write_preview(out,rows)
        except Exception as preview_error:
            report['preview_error']=str(preview_error);save_report()
        raise

def render_models(root,out,full,front,rows,report,save_report,appearance=None):
    skips=report['skips'];omissions=report['omitted_meshes'];cache={};texcache={}
    def model(name):
        if name not in cache:
            report['last_asset']=name;save_report()
            try:
                path=locate(root,name);x=readx(path)
            except (OSError,ValueError,IndexError,UnicodeError) as e:raise ValueError(f'{name}: {e}') from e
            cache[name]=x
            if x.meshes:
                report['model_inventory'][name]=[dict(name=m.name,frame=m.frame,vertices=len(m.points),triangles=len(m.faces),uv=m.uv is not None,uv_source=m.uv_source,decl_data=m.decl_info,skin_bones=len(m.skin),sections=sorted(set(m.sections))) for m in x.meshes]
                save_report()
        return cache[name]
    def art(name,overlays=()):
        k=(name,overlays)
        if k not in texcache:
            report['last_asset']=name;save_report()
            texcache[k]=texture(locate(root,name),[locate(root,p) for p in overlays])
        return texcache[k]
    for actor,looks in (((0,range(32) if full else (0,4)),) if appearance is not None else ((0,range(32) if full else (0,4,3)),(1,range(8) if full else (0,1)))):
        for look in looks:
            profile=look//8 if actor==0 else 0;base_look=look%8;female=base_look//4 if actor==0 else look%2;gender='Female' if female else 'Male';prefix='Kate' if female else 'Bob';rig=model(f'models_X/Skinned/{gender}_Skeleton.x');bodypath=f'models_X/Skinned/{gender}Body.x';body=model(bodypath);rest=world_matrices(rig,XFile(),0)
            bodymeshes=select_meshes(bodypath,body,full,omissions,required=True,skinned=True);save_report()
            cosmetic=appearance['female' if female else 'male'] if appearance is not None else None
            shirt=('Grey','ArmyGreen','Black','SportBlue')[look//2] if actor else cosmetic['shirt'] if cosmetic else 'Grey'
            overlays=(f'textures/Clothes/Shirt_Tshirt_Textures/TShirt_{shirt}.png',f'textures/Clothes/Shoes_Socks_Textres/{cosmetic["shoes"] if cosmetic else "Sneakers"}.png')
            bodytex=art(f'textures/Body/{gender}Body{cosmetic["skin"] if cosmetic else 1:02d}.png' if actor==0 else f'textures/Body/{"F" if female else "M"}_ZedBody0{1+look//2}.png',overlays)
            meshes=[(m,bodytex) for m in bodymeshes]
            def add(name,tex):
                x=model(name);selected=select_meshes(name,x,full,omissions);save_report()
                if not selected:
                    if not x.meshes:
                        if full:raise ValueError('No meshes in '+name)
                        omissions.append(dict(asset=name,reason='no mesh geometry'));save_report()
                    return
                a=art(tex);meshes.extend((m,a) for m in selected)
            add(f'models_X/Skinned/Clothes/{prefix}_Trousers.x',f'textures/Clothes/Trousers_Mesh/Trousers_{cosmetic["trousers"] if cosmetic else "Denim"}.png')
            if actor==0 and base_look&1:add(f'models_X/Skinned/Clothes/{prefix}_Jacket.x','textures/Clothes/Jacket/Jacket_Denim.png')
            if actor==0 and base_look&2:add(f'models_X/Skinned/BackPacks/{"F" if female else "M"}_SchoolBag.x','textures/schoolbag_blue.png')
            # Custom looks must render every selected cosmetic; never silently omit it.
            if cosmetic:
                def add_cosmetic(path,tex):
                    x=model(path);msh=select_meshes(path,x,True,[],required=True,skinned=True)
                    for m in msh:posed(m,rest,rest)
                    t=art('textures/'+tex+'.png');meshes.extend((m,t) for m in msh)
                if cosmetic['hair']!='None':add_cosmetic(f'models_X/Skinned/Hair/{prefix}_Hair_{cosmetic["hair"]}.x',cosmetic['hair_texture'])
                if not female and cosmetic['beard']!='None':add_cosmetic(f'models_X/Skinned/Beards/Bob_Beard_{cosmetic["beard"]}.x',cosmetic['hair_texture'])
            # Original default hair remains unchanged.
            elif full:
                hair=f'models_X/Skinned/Hair/{"Kate_Hair_Bob" if female else "Bob_Hair_Short"}.x'
                try:
                    hx=model(hair);hm=select_meshes(hair,hx,True,[],required=True,skinned=True)
                    for m in hm:posed(m,rest,rest)
                    ht=art('textures/F_Hair_Brown.png' if female else 'textures/HairShort.png');meshes.extend((m,ht) for m in hm)
                except (OSError,ValueError,IndexError,UnicodeError) as e:report['optional_cosmetics'].append(dict(actor=actor,look=look,asset=hair,reason=str(e)))
            base=np.concatenate([posed(m,rest,rest) for m in bodymeshes]);mn,mx=base.min(0),base.max(0);height=mx[1]-mn[1]
            if not .05<height<100 or height<max(mx[0]-mn[0],mx[2]-mn[2])*.65:raise ValueError('Unexpected body axis or bind pose')
            ground=np.array([(mn[0]+mx[0])*.5,mn[1],(mn[2]+mx[2])*.5]);clips=(ZOMBIE if actor else PLAYER);clips=clips if full else clips[:2]
            weapon=None
            if profile:
                asset,texname,mapping=WEAPONS[profile]
                try:
                    wp='models_X/weapons/'+asset;wx=model(wp);wm=select_meshes(wp,wx,True,[],required=True)
                    wt=art('textures/weapons/'+texname);local=world_matrices(wx,XFile(),0);bone=prop_bone(rest)
                    for m in wm:weapon_points(m,local,rest,bone,height)
                    weapon=(wm,wt,local,bone)
                    report['weapon_profiles'][str(look)]=dict(asset=wp,bone=bone,status='rendering')
                    clips=[(mapping[state],state,loop) for _,state,loop in PLAYER if state in mapping]
                except (OSError,ValueError,IndexError,UnicodeError) as e:
                    report['weapon_profiles'][str(look)]=dict(asset=asset,status='skipped',reason=str(e),rig_bones=sorted(rest));save_report();print(f'WARNING: weapon profile {look}: {e}',flush=True);continue
            rendered={}
            for name,state,loop in clips:
                cp='Zombie' if actor else prefix
                cliprows=[]
                try:
                    clip_path=f'anims_X/{cp}/{cp}_{name}.x'
                    if female and not actor:
                        try:locate(root,clip_path)
                        except (OSError,ValueError):clip_path=f'anims_X/Bob/Bob_{name}.x'
                    if name in rendered:
                        rows.extend(dict(row,state=state) for row in rendered[name]);continue
                    clip=model(clip_path)
                    report['last_pose']=dict(actor=actor,look=look,state=state,clip=clip_path);save_report()
                    if not clip.tracks:raise ValueError('No animation tracks: '+name)
                    if len(set(clip.tracks)&set(rig.frames))<max(1,len(rig.frames)//5):raise ValueError('Animation rig does not match original skeleton: '+name)
                    duration=max((k[-1][0] for t in clip.tracks.values() for k in t.values() if k),default=0)
                    if duration<=0 and state not in (8,20,28):raise ValueError('Empty animation duration: '+name)
                    n=(1 if state in (20,28) or (actor and state==8) else 6 if state in MOVEMENT else 4) if full else 3
                    for k in range(n):
                        t=duration*(k/(n if loop else max(1,n-1)))
                        world=world_matrices(rig,clip,t);parts=[(m,posed(m,world,rest),tex) for m,tex in meshes]
                        if weapon:
                            wm,wt,local,bone=weapon;parts.extend((m,weapon_points(m,local,world,bone,height),wt) for m in wm)
                        for d in range(8):
                            im=raster(parts,d,ground,height,front);fn=f'a{actor}-l{look}-s{state}-d{d}-f{k}.png';im.save(out/fn);cliprows.append(dict(actor=actor,look=look,state=state,dir=d,frame=k,file=fn))
                    rows.extend(cliprows);rendered[name]=cliprows
                    print(f'PASS: actor {actor} look {look}, {name}, {n*8} frames',flush=True)
                except (OSError,ValueError,IndexError,UnicodeError,ZeroDivisionError) as e:
                    skips.append({'look':look,'actor':actor,'state':state,'clip':name,'reason':str(e)});save_report()
                    print(f'WARNING: actor {actor} look {look} {name}: {e}',flush=True)
                    if not full or (not profile and state in (CORE_ZOMBIE if actor else CORE_PLAYER)):raise
            if profile:
                got=sorted({r['state'] for r in rows if r['actor']==0 and r['look']==look});report['weapon_profiles'][str(look)].update(status='rendered' if got else 'skipped',rendered_states=got,missing_states=sorted(set(mapping)-set(got)));save_report()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('actor12-preview'));p.add_argument('--full',action='store_true');p.add_argument('--front',type=float,default=0,help='Optional direction correction in degrees after preview');a=p.parse_args()
    try:convert(a.game.resolve(),a.output.resolve(),a.full,a.front)
    except (ValueError,IndexError,OSError,UnicodeError,ZeroDivisionError) as e:
        print('FAIL: '+str(e),file=sys.stderr);print('Diagnostics: '+str(a.output.resolve()/'render-report.json'),file=sys.stderr);sys.exit(1)
