import io,struct,json,tempfile,sys,zlib
from pathlib import Path
from PIL import Image
sys.path.insert(0,'tools');sys.path.insert(0,'catalog-tool')
from prepare_icons1012 import make,packed_images
from build_registry import generate

def packed(p,version,name,color):
    def s(x):b=x.encode();return struct.pack('<I',len(b))+b
    im=Image.new('RGBA',(16,16),color); b=io.BytesIO();im.save(b,format='PNG');png=b.getvalue()
    data=(b'PZPK'+struct.pack('<I',1) if version else b'')+struct.pack('<I',1)+s('page')+struct.pack('<II',1,1)+s(name)+struct.pack('<8i',0,0,16,16,0,0,16,16)
    data+=(struct.pack('<I',len(png))+png) if version else png+b'\xef\xbe\xad\xde'
    p.write_bytes(data)

def fixture(root):
    game=root/'game';packs=game/'media'/'texturepacks';packs.mkdir(parents=True)
    packed(packs/'UI.pack',0,'Item_Hammer',(255,0,0,255));packed(packs/'UI2.pack',1,'Item_Food',(0,255,0,255))
    items=[dict(key='Base.HammerTest',display_name='Test Hammer',type='Normal',properties={'Weight':'1.0','DisplayCategory':'Tool'},alternates=[],icon='Hammer'),dict(key='Base.PantryTest',display_name='Test Pantry Food',type='Food',properties={'Weight':'0.2','HungerChange':'-20','DaysTotallyRotten':'1000000'},alternates=[],icon='Food')]
    report=dict(schema=1,build41_user_confirmed=True,parse_errors=[],duplicate_definitions=[],items=items)
    h,d,_,_=generate(report);marker=root/'registry.sha256';marker.write_text(d);out=root/'icons1012.pzi'
    indexes,n=make(game,report,marker,out);assert sorted(indexes)==[1,2] and n==1
    data=out.read_bytes();assert data[:8]==b'PZIC12\0\0' and data[8:40]==bytes.fromhex(d);assert len(data)==48+4+131072+4;assert zlib.crc32(data[52:-4])==int.from_bytes(data[-4:],'little')
    marker.write_text('0'*64)
    try:make(game,report,marker,out);raise AssertionError('mismatched registry accepted')
    except ValueError:pass
    assert out.read_bytes()==data
    return data
with tempfile.TemporaryDirectory() as t:
    data=fixture(Path(t));Path('icons1012.pzi').write_bytes(data)
print('PASS: original PNG pack v0/v1 extraction, ID mapping, CRC and fingerprint rejection (synthetic)')
