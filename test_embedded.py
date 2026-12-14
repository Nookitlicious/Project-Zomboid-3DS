import hashlib,tempfile,unittest,zipfile
from pathlib import Path
from embedded_archive import COOKIE,MAGIC,assemble,locate
import installer_core as core
class EmbeddedTests(unittest.TestCase):
 def test_stream_install(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);stub=root/'stub';arc=root/'original.zip';out=root/'installer.exe';sd=root/'sd';sd.mkdir()
   # Synthetic PyInstaller layout: 16 bytes of launcher and 4-byte TOC.
   stub.write_bytes(b'MZ'+b'\0'*14+b'TOC!'+COOKIE.pack(MAGIC,4+COOKIE.size,0,4,313,b'python313.dll'))
   data={core.CANON+'/layout50.ready':core.MARKER,core.CANON+'/gameplay/world261/test':b'abc'*1000,core.CIA:b'cia'}
   with zipfile.ZipFile(arc,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n,b in data.items():z.writestr(n,b)
   h=core.sha(arc);n=arc.stat().st_size;assemble(stub,arc,out,n,h);emb=locate(out);self.assertEqual(core.sha(emb),h)
   arc.unlink();legacy=sd/'3ds/zomboid3ds261';legacy.mkdir(parents=True);(legacy/'old.bin').write_bytes(b'x'*10000);(legacy/'slot.sav').write_bytes(b'save')
   release=({'archive_bytes':n,'archive_sha256':h},{k:(len(b),hashlib.sha256(b).hexdigest()) for k,b in data.items()})
   result=core.install(sd,emb,root/'backup',progress=lambda x:None,release=release,full_backup=False)
   self.assertEqual(result['status'],'installed_verified');self.assertFalse((root/'backup/zomboid3ds261/old.bin').exists());self.assertEqual((root/'backup/zomboid3ds261/slot.sav').read_bytes(),b'save');self.assertFalse(legacy.exists());self.assertFalse(arc.exists())
 def test_reject_corrupt_input(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);stub=root/'stub';arc=root/'a';out=root/'o';stub.write_bytes(b'MZ'+b'\0'*14+b'TOC!'+COOKIE.pack(MAGIC,4+COOKIE.size,0,4,313,b'python313.dll'));arc.write_bytes(b'abc')
   with self.assertRaisesRegex(ValueError,'checksum'):assemble(stub,arc,out,3,'0'*64)
   self.assertFalse(out.exists())
