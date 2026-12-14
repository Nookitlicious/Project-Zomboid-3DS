import hashlib, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
import installer, installer_core as core
from embedded_archive import COOKIE,MAGIC,locate
from importlib.machinery import SourceFileLoader
import importlib.util
spec=importlib.util.spec_from_file_location('native_assembly',Path(__file__).with_name('Assemble-Native.py'));a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
class Native(unittest.TestCase):
 def test_linux_assembly(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);stub=p/'stub';arc=p/'archive.zip';out=p/'out.run';stub.write_bytes(b'\x7fELF'+b'\0'*12+b'TOC!'+COOKIE.pack(MAGIC,4+COOKIE.size,0,4,313,b'libpython.so'));arc.write_bytes(b'test archive');r={'archive_bytes':arc.stat().st_size,'archive_sha256':core.sha(arc)}
   with patch.object(a,'archive_info',return_value=(r,{})):a.linux(stub,arc,out)
   self.assertEqual(core.sha(locate(out)),r['archive_sha256'])
 def test_cia_verified(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);arc=p/'a.zip';out=p/'a.cia';b=b'cia test';entries={core.CIA:(len(b),hashlib.sha256(b).hexdigest())}
   with zipfile.ZipFile(arc,'w') as z:z.writestr(core.CIA,b)
   with patch.object(a,'archive_info',return_value=({},entries)):a.cia(arc,out)
   self.assertEqual(out.read_bytes(),b)
 def test_cia_bad_hash(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);arc=p/'a.zip';out=p/'a.cia';b=b'cia test'
   with zipfile.ZipFile(arc,'w') as z:z.writestr(core.CIA,b)
   with patch.object(a,'archive_info',return_value=({},{core.CIA:(len(b),'0'*64)})):
    with self.assertRaises(ValueError):a.cia(arc,out)
   self.assertFalse(out.exists())
 def test_copy_verification(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);s=p/'a';t=p/'b';s.write_bytes(b'test');a.copy_verified(s,t,core.sha(s));self.assertEqual(t.read_bytes(),s.read_bytes())
 def test_mac_resource_lookup(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);here=p/'frameworks';here.mkdir();(here/'embedded-required.txt').write_text('mac-resource-v1');app=p/'Installer.app/Contents';(app/'MacOS').mkdir(parents=True);(app/'Resources').mkdir();archive=app/'Resources/installation-data.zip';archive.write_bytes(b'1234')
   with patch.object(core,'HERE',here),patch.object(core,'load_release',return_value=({'archive_bytes':4,'archive_sha256':core.sha(archive)},{})),patch.object(installer.sys,'frozen',True,create=True),patch.object(installer.sys,'platform','darwin'),patch.object(installer.sys,'executable',str(app/'MacOS/Installer')):
    self.assertEqual(core.sha(installer.bundled_package()),core.sha(archive))


 def test_mac_sibling_lookup_and_picker(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);here=p/'frameworks';here.mkdir();(here/'embedded-required.txt').write_text('mac-resource-v1');app=p/'Installer.app/Contents';(app/'MacOS').mkdir(parents=True);archive=p/'installation-data.zip';archive.write_bytes(b'1234');digest=core.sha(archive)
   with patch.object(core,'HERE',here),patch.object(core,'load_release',return_value=({'archive_bytes':4,'archive_sha256':digest},{})),patch.object(installer.sys,'frozen',True,create=True),patch.object(installer.sys,'platform','darwin'),patch.object(installer.sys,'executable',str(app/'MacOS/Installer')):
    self.assertEqual(core.sha(installer.bundled_package()),digest)
    moved=p/'moved.zip';archive.rename(moved)
    with self.assertRaises(ValueError):installer.bundled_package()
    with patch.object(installer.filedialog,'askopenfilename',return_value=str(moved)):
     self.assertEqual(core.sha(installer.bundled_package(allow_picker=True)),digest)
    moved.write_bytes(b'bad')
    with patch.object(installer.filedialog,'askopenfilename',return_value=str(moved)):
     with self.assertRaises(ValueError):installer.bundled_package(allow_picker=True)
