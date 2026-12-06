import sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,'tools')
from render_original_actors12 import readx, world_matrices, posed, raster, XFile, I, qrow
identity='1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1;;'
# A synthetic tall rectangle split into two triangles and skinned to a single animated bone.
text=f'''xof 0303txt 0032
Frame Root {{ FrameTransformMatrix {{ {identity} }}
 Frame Bone {{ FrameTransformMatrix {{ {identity} }} }}
 Mesh Test {{ 4; -0.25;0;0;, 0.25;0;0;, 0.25;1;0;, -0.25;1;0;;
 2; 3;0,1,2;,3;0,2,3;;
 MeshTextureCoords {{ 4;0;1;,1;1;,1;0;,0;0;; }}
 SkinWeights {{ "Bone";4;0,1,2,3;1,1,1,1;{identity} }}
 }}
}}
AnimationSet Walk {{ Animation {{ {{ Bone }}
 AnimationKey {{ 2;2;0;3;0,0,0;;,100;3;.1,0,0;;; }}
 AnimationKey {{ 0;2;0;4;1,0,0,0;;,100;4;1,0,0,0;;; }}
}} }}'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'fixture.x';p.write_text(text);x=readx(p);assert len(x.meshes)==1 and len(x.frames)==2 and len(x.tracks)==1
    rest=world_matrices(x,XFile(),0);world=world_matrices(x,x,50);mesh=x.meshes[0];a=posed(mesh,rest,rest);b=posed(mesh,world,rest);assert np.allclose(b-a,[.05,0,0]);tex=np.zeros((8,8,4),dtype=np.uint8);tex[:]=[180,120,90,255];im=raster([(mesh,b,tex)],4,np.array([0,0,0]),1);assert im.size==(64,64) and im.getbbox() and im.getbbox()[3]>=58
    p.write_bytes(b'xof 0303bin 0032');
    try:readx(p)
    except ValueError:pass
    else:raise AssertionError('unsupported binary accepted')
assert np.allclose(qrow([1,0,0,0]),np.eye(3));print('PASS: synthetic ASCII X parser, UVs, bone transforms, skinned animation and 64px raster output; binary rejected')
# UV-less mesh regression: preview may omit only with usable geometry; full must fail.
import json
from unittest.mock import patch
import render_original_actors12 as renderer
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'fixture.x';p.write_text(text);good=readx(p).meshes[0]
    p.write_text(text.replace('MeshTextureCoords { 4;0;1;,1;1;,1;0;,0;0;; }','').replace('Mesh Test','Mesh NoUV'))
    bad=readx(p).meshes[0];assert bad.uv is None and bad.name=='NoUV' and 'SkinWeights' in bad.sections
    x=XFile(meshes=[bad,good]);omissions=[]
    assert renderer.select_meshes('body.x',x,False,omissions,True,True)==[good]
    assert omissions[0]['mesh']=='NoUV' and omissions[0]['reason']=='no UV coordinates'
    for candidate,full in [(x,True),(XFile(meshes=[bad]),False)]:
        try:renderer.select_meshes('body.x',candidate,full,[],True,True)
        except ValueError as e:assert 'body.x' in str(e)
        else:raise AssertionError('unsafe geometry accepted')
    root=Path(d);(root/'media/scripts').mkdir(parents=True);(root/'media/scripts/items.txt').touch()
    def fake_render(root,out,full,front,rows,report,save):
        report['omitted_meshes'].extend(omissions);Image.new('RGBA',(64,64),(10,20,30,255)).save(out/'frame.png');rows.append(dict(actor=0,look=0,state=0,dir=0,frame=0,file='frame.png'))
    with patch.object(renderer,'render_models',fake_render):renderer.convert(root,root/'partial')
    assert (root/'partial/preview.png').is_file() and not (root/'partial/manifest.json').exists()
    assert json.loads((root/'partial/render-report.json').read_text())['status']=='partial_preview'
    def fail_render(*args):raise ValueError('test failed asset')
    with patch.object(renderer,'render_models',fail_render):
        try:renderer.convert(root,root/'failed')
        except ValueError:pass
        else:raise AssertionError('expected failure')
    report=json.loads((root/'failed/render-report.json').read_text());assert report['status']=='failed' and report['error']=='test failed asset'
print('PASS: UV-less mesh diagnostics, safe preview omissions, full-conversion rejection and persistent failure report')

# Interleaved DWORD normal, FLOAT2 UV and tangent; explicit UVs take precedence.
import struct
def bits(f):return str(struct.unpack('<I',struct.pack('<f',f))[0])
uvs=[[0,1],[1,1],[1,0],[0,0]]
words=[bits(v) for uv in uvs for v in (0,0,1,*uv,1,0,0)]
decl='DeclData { 3; 2;0;3;0;,1;0;5;0;,2;0;6;0;; 32;'+','.join(words)+';; }'
explicit='MeshTextureCoords { 4;0;1;,1;1;,1;0;,0;0;; }'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'decl.x';p.write_text(text.replace(explicit,decl));mesh=readx(p).meshes[0]
    assert mesh.uv_source=='DeclData' and np.allclose(mesh.uv,uvs) and mesh.decl_info['decoded']
    p.write_text(text.replace(explicit,decl+explicit));assert readx(p).meshes[0].uv_source=='MeshTextureCoords'
    p.write_text(text.replace(explicit,decl.replace('1;0;5;0','1;0;5;1')));mesh=readx(p).meshes[0];assert mesh.uv is None and 'reason' in mesh.decl_info
    packed=[str(struct.unpack('<I',struct.pack('<ee',*uv))[0]) for uv in uvs]
    p.write_text(text.replace(explicit,'DeclData {1;15;0;5;0;;4;'+','.join(packed)+';;}'));assert np.allclose(readx(p).meshes[0].uv,uvs)
    p.write_text(text.replace(explicit,decl.replace('32;', '31;',1).replace(','+words[-1]+';; }',';; }')));assert readx(p).meshes[0].uv is None
print('PASS: interleaved DeclData FLOAT2/half UV, explicit priority, missing UV and bad stride')

# Rigid weapon uses the authored prop bone, not a fabricated hand offset.
from render_original_actors12 import prop_bone,weapon_points,Mesh
wm=Mesh('Weapon',np.array([[0.,0.,0.],[.2,0.,0.],[0.,.1,0.]]),[(0,1,2)],np.array([[0.,0.],[1.,0.],[0.,1.]]))
transform=np.eye(4);transform[3,:3]=[.1,.5,.2];world={'Bip01_Prop1':transform};bone=prop_bone(world)
assert np.allclose(weapon_points(wm,{},world,bone,1),wm.points+transform[3,:3])
try:prop_bone({'Root':I})
except ValueError:pass
else:raise AssertionError('missing original attachment accepted')
print('PASS: rigid weapon prop attachment, scale and missing bone guard')
