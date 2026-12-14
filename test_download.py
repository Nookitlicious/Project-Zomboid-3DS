import io, tempfile, unittest, hashlib
from pathlib import Path
from installer_download import fetch, validate_url, HTTPSRedirect
class Response(io.BytesIO):
 def __init__(self,b,status=200,headers=None,url='https://example.test/assets.zip'):
  super().__init__(b);self.status=status;self.headers=headers or {};self.url=url
 def geturl(self):return self.url
class Opener:
 def __init__(self,r):self.r=r;self.request=None
 def open(self,request,timeout):self.request=request;return self.r
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.cache=Path(self.tmp.name);self.data=b'abcdefghij';self.digest=hashlib.sha256(self.data).hexdigest();self.report={'archive_bytes':len(self.data),'archive_sha256':self.digest};self.part=self.cache/(self.digest+'.part');self.url='https://example.test/assets.zip'
 def tearDown(self):self.tmp.cleanup()
 def fetch(self,r):
  o=Opener(r);return fetch(self.url,self.cache,self.report,opener=o),o
 def test_download_and_reuse(self):
  p,o=self.fetch(Response(self.data));self.assertEqual(p.read_bytes(),self.data);self.assertFalse(self.part.exists());self.assertEqual(fetch(self.url,self.cache,self.report,opener=None),p)
 def test_resume(self):
  self.part.write_bytes(self.data[:4]);p,o=self.fetch(Response(self.data[4:],206,{'Content-Range':'bytes 4-9/10','Content-Length':'6'}));self.assertEqual(o.request.get_header('Range'),'bytes=4-');self.assertEqual(p.read_bytes(),self.data)
 def test_server_ignores_range(self):
  self.part.write_bytes(self.data[:4]);p,o=self.fetch(Response(self.data));self.assertEqual(p.read_bytes(),self.data)
 def test_short_response_resume(self):
  with self.assertRaisesRegex(ValueError,'interrupted'):self.fetch(Response(self.data[:4]))
  self.assertEqual(self.part.read_bytes(),self.data[:4]);p,o=self.fetch(Response(self.data[4:],206,{'Content-Range':'bytes 4-9/10'}));self.assertEqual(p.read_bytes(),self.data)
 def test_wrong_range(self):
  self.part.write_bytes(self.data[:4]);self.assertRaisesRegex(ValueError,'range',self.fetch,Response(self.data[3:],206,{'Content-Range':'bytes 3-9/10'}));self.assertEqual(self.part.read_bytes(),self.data[:4])
 def test_corrupt_download(self):
  self.assertRaisesRegex(ValueError,'hash mismatch',self.fetch,Response(b'xxxxxxxxxx'));self.assertFalse(self.part.exists())
 def test_oversize(self):self.assertRaisesRegex(ValueError,'exceeds',self.fetch,Response(self.data+b'x'))
 def test_invalid_transport(self):
  for url in ['http://example.test/a','file:///etc/passwd','https://user:pass@example.test/a']:
   self.assertRaises(ValueError,validate_url,url)
  self.assertRaises(ValueError,self.fetch,Response(self.data,url='http://example.test/a'))
 def test_lock(self):
  (self.cache/(self.digest+'.lock')).write_text('123');self.assertRaisesRegex(ValueError,'locked',self.fetch,Response(self.data))
 def test_wrong_length(self):self.assertRaisesRegex(ValueError,'length',self.fetch,Response(self.data,headers={'Content-Length':'11'}))
 def test_bad_encoding(self):self.assertRaisesRegex(ValueError,'encoding',self.fetch,Response(self.data,headers={'Content-Encoding':'gzip'}))
if __name__=='__main__':unittest.main()
