import tempfile, unittest, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
import installer_core as c

def val(b):return len(b),hashlib.sha256(b).hexdigest()
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve();self.sd=self.root/'sd';self.sd.mkdir();self.back=self.root/'backup';self.z=self.root/'dist.zip';self.data={c.CANON+'/layout50.ready':c.MARKER,c.CANON+'/gameplay/world261/required.bin':b'needed',c.CIA:b'cia'}
  with zipfile.ZipFile(self.z,'w') as z:
   for n,b in self.data.items():z.writestr(n,b)
  self.release=({'archive_bytes':self.z.stat().st_size,'archive_sha256':c.sha(self.z)}, {n:val(b) for n,b in self.data.items()})
 def tearDown(self):self.tmp.cleanup()
 def put(self,n,b):
  p=self.sd/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return p
 def run_install(self,other=()):return c.install(self.sd,self.z,self.back,other,lambda x:None,self.release)
 def test_cleanup_save_and_required(self):
  self.put('3ds/zomboid3ds261/old.bin',b'old');self.put('3ds/zomboid3ds-dev10-gameplay/survivor12-1.sav',b'save');self.put('3ds/zomboid-custom/other.bin',b'x');self.put('3ds/unrelated/keep',b'keep')
  r=self.run_install(('zomboid-custom',));self.assertEqual(len(r['legacy_removed']),3);self.assertFalse((self.sd/'3ds/zomboid3ds261').exists());self.assertFalse((self.sd/'3ds/zomboid-custom').exists());self.assertEqual((self.sd/c.CANON/'gameplay/survivor12-1.sav').read_bytes(),b'save');self.assertTrue((self.sd/c.CANON/'gameplay/world261/required.bin').exists());self.assertTrue((self.back/'zomboid3ds261/old.bin').exists());self.assertTrue((self.sd/'3ds/unrelated/keep').exists())
 def test_conflicting_saves(self):
  a=self.put('3ds/zomboid3ds-dev10-gameplay/survivor12-1.sav',b'a');b=self.put(c.CANON+'/gameplay/survivor12-1.sav',b'b');self.assertRaisesRegex(ValueError,'Conflicting',self.run_install);self.assertTrue(a.exists() and b.exists());self.assertFalse(self.back.exists())
 def test_settings_conflict_preserves_both(self):
  self.put('3ds/zomboid3ds-dev10-gameplay/view14.txt',b'legacy zoom');self.put(c.CANON+'/gameplay/view14.txt',b'canonical zoom')
  r=c.install(self.sd,self.z,self.back,progress=lambda x:None,release=self.release,full_backup=False)
  self.assertEqual(r['resolved_setting_conflicts'],1)
  self.assertEqual((self.sd/c.CANON/'gameplay/view14.txt').read_bytes(),b'canonical zoom')
  self.assertEqual((self.back/'zomboid3ds-dev10-gameplay/view14.txt').read_bytes(),b'legacy zoom')
  self.assertEqual((self.back/'zomboid3ds/gameplay/view14.txt').read_bytes(),b'canonical zoom')
  self.assertFalse((self.sd/'3ds/zomboid3ds-dev10-gameplay').exists())
 def test_stream_skips_legacy_asset_hashes(self):
  retired=self.put('3ds/zomboid3ds261/large.bin',b'x'*10000);save=self.put('3ds/zomboid3ds261/slot.sav',b'save');real=c.sha;calls=[];messages=[]
  def observed(p,*args,**kwargs):calls.append(p);return real(p,*args,**kwargs)
  with patch.object(c,'sha',observed):r=c.install(self.sd,self.z,self.back,progress=messages.append,release=self.release,full_backup=False)
  self.assertNotIn(retired,calls);self.assertIn(save,calls);self.assertFalse(retired.exists());self.assertEqual((self.back/'zomboid3ds261/slot.sav').read_bytes(),b'save')
  self.assertTrue(any(x.startswith('Checking existing installation:') for x in messages));self.assertTrue(any(x.startswith('Verifying installed files:') for x in messages))
 def test_stream_save_conflict_still_stops(self):
  a=self.put('3ds/zomboid3ds-dev10-gameplay/survivor12-1.sav',b'a');b=self.put(c.CANON+'/gameplay/survivor12-1.sav',b'b')
  with self.assertRaisesRegex(ValueError,'Conflicting save:'):c.install(self.sd,self.z,self.back,progress=lambda x:None,release=self.release,full_backup=False)
  self.assertTrue(a.exists() and b.exists());self.assertFalse(self.back.exists())
 def test_stream_final_hash_failure_rolls_back(self):
  a=self.put('3ds/zomboid3ds261/old.bin',b'old');b=self.put(c.CANON+'/gameplay/world261/required.bin',b'previous');real=c.sha
  def observed(p,*args,**kwargs):
   if p==b and p.read_bytes()==b'needed':return '0'*64
   return real(p,*args,**kwargs)
  with patch.object(c,'sha',observed):
   with self.assertRaisesRegex(ValueError,'Final verification failed'):c.install(self.sd,self.z,self.back,progress=lambda x:None,release=self.release,full_backup=False)
  self.assertEqual(a.read_bytes(),b'old');self.assertEqual(b.read_bytes(),b'previous');self.assertFalse((self.sd/c.CIA).exists())
 def test_unknown_preserved(self):
  p=self.put('3ds/zomboid-custom/keep',b'x');r=self.run_install();self.assertTrue(p.exists());self.assertEqual(r['unselected_other'],['zomboid-custom'])
 def test_bad_zip(self):
  p=self.put('3ds/zomboid3ds261/keep',b'x');self.z.write_bytes(b'bad');self.assertRaisesRegex(ValueError,'hash mismatch',self.run_install);self.assertTrue(p.exists())
 def test_symlink(self):
  p=self.root/'outside';p.mkdir();(self.sd/'3ds').mkdir()
  try:(self.sd/'3ds/zomboid3ds261').symlink_to(p,target_is_directory=True)
  except OSError as e:
   if getattr(e,'winerror',None)==1314:self.skipTest('Windows account cannot create symbolic links')
   raise
  self.assertRaisesRegex(ValueError,'Redirected',self.run_install)
 def test_rollback(self):
  p=self.put('3ds/zomboid3ds261/keep',b'x');old=self.put(c.CANON+'/old.bin',b'y');real=Path.rename
  def fail(src,dst):
   if src.name=='alpha.cia':raise OSError('simulated publication failure')
   return real(src,dst)
  with patch.object(Path,'rename',fail):self.assertRaisesRegex(OSError,'simulated',self.run_install)
  self.assertTrue(p.exists() and old.exists());self.assertFalse((self.sd/c.CIA).exists());self.assertTrue((self.back/'zomboid3ds261/keep').exists())
 def test_low_space(self):
  p=self.put('3ds/zomboid3ds261/keep',b'x')
  with patch.object(c.shutil,'disk_usage',return_value=type('D',(),{'free':0})()):self.assertRaisesRegex(ValueError,'Not enough destination',self.run_install)
  self.assertTrue(p.exists());self.assertFalse(self.back.exists())
 def test_release_manifest(self):
  r,e=c.load_release();self.assertEqual(len(e),17730);self.assertFalse(r['public_redistribution_approved'])
 def test_incremental_reuse_and_repair(self):
  marker=self.put(c.CANON+'/layout50.ready',c.MARKER);before=marker.stat().st_mtime_ns
  self.put(c.CANON+'/gameplay/world261/required.bin',b'broken');self.put(c.CIA,b'cia');self.put(c.CANON+'/gameplay/survivor12-1.sav',b'save');self.put(c.CANON+'/unused.bin',b'old')
  r=self.run_install();self.assertEqual(r['reused_files'],2);self.assertEqual(r['written_files'],1);self.assertEqual(r['removed_canonical_files'],1);self.assertEqual(marker.stat().st_mtime_ns,before);self.assertEqual((self.back/'zomboid3ds/gameplay/world261/required.bin').read_bytes(),b'broken');self.assertEqual((self.back/'zomboid3ds/unused.bin').read_bytes(),b'old');self.assertEqual((self.back/'zomboid3ds/gameplay/survivor12-1.sav').read_bytes(),b'save')
 def test_no_change_update(self):
  for n,b in self.data.items():self.put(n,b)
  r=self.run_install();self.assertEqual(r['written_files'],0);self.assertEqual(r['reused_files'],2)
 def test_incremental_rollback(self):
  marker=self.put(c.CANON+'/layout50.ready',c.MARKER);old=self.put(c.CANON+'/gameplay/world261/required.bin',b'old');self.put(c.CIA,b'oldcia');old_extra=self.put(c.CANON+'/extra.bin',b'extra');real=Path.rename
  def fail(src,dst):
   if src.name=='alpha.cia':raise OSError('publication failure')
   return real(src,dst)
  with patch.object(Path,'rename',fail):self.assertRaisesRegex(OSError,'publication failure',self.run_install)
  self.assertEqual(old.read_bytes(),b'old');self.assertEqual(old_extra.read_bytes(),b'extra');self.assertEqual((self.sd/c.CIA).read_bytes(),b'oldcia');self.assertTrue(marker.exists())
 def test_interrupted_stage_blocks(self):
  (self.sd/'.alpha1-stage-leftover').mkdir();self.assertRaisesRegex(ValueError,'Previous staging',self.run_install);self.assertFalse(self.back.exists())
 def test_incremental_space(self):
  big=b'x'*3000000;self.data[c.CANON+'/gameplay/large.bin']=big
  with zipfile.ZipFile(self.z,'w') as z:
   for n,b in self.data.items():z.writestr(n,b)
  self.release=({'archive_bytes':self.z.stat().st_size,'archive_sha256':c.sha(self.z)}, {n:val(b) for n,b in self.data.items()})
  self.put(c.CANON+'/gameplay/large.bin',big)
  with patch.object(c.shutil,'disk_usage',return_value=type('D',(),{'free':2000000})()):r=self.run_install()
  self.assertEqual(r['reused_bytes'],len(big));self.assertEqual(r['written_files'],3)
if __name__=='__main__':unittest.main(verbosity=2)
