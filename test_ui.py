"""Requires a display (Linux CI: xvfb-run -a python -m unittest -v test_ui)."""
import unittest
from unittest.mock import patch
from installer import App
class UI(unittest.TestCase):
 def setUp(self):
  with patch('installer.find_game',return_value=None),patch('installer.find_destinations',return_value=[]):self.app=App()
  self.app.root.update()
 def tearDown(self):self.app.root.destroy()
 def test_language(self):
  a=self.app;self.assertIn('INSTALL',a.go['text']);a.language.set('Español');a.refresh();a.root.update();self.assertIn('INSTALAR',a.go['text']);self.assertIn('Instalador universal Beta 1.0',a.root.title());self.assertTrue(a.status.get().startswith('Se respaldan'));a.language.set('English');a.refresh();self.assertIn('INSTALL',a.go['text'])
 def test_busy_controls(self):
  a=self.app;a.running(True);self.assertTrue(a.go.instate(['disabled']));self.assertTrue(all(w.instate(['disabled']) for w in a.controls));a.running(False);self.assertFalse(a.go.instate(['disabled']))
 def test_download_progress(self):
  a=self.app;a.events.put(('download',(50,100)));a.poll();self.assertEqual(float(a.bar['value']),50)
if __name__=='__main__':unittest.main()

class BundledUI(unittest.TestCase):
 def test_bundled_package_is_not_selectable(self):
  from pathlib import Path
  with patch('installer.find_game',return_value=None),patch('installer.find_destinations',return_value=[]),patch('installer.bundled_package',return_value=Path('included.zip')):
   app=App()
  try:
   self.assertEqual(len(app.controls),6)
   self.assertEqual(app.package.get(),'included.zip')
   self.assertNotIn('Built-in game distribution',[k for w,k,p in app.localized])
   app.language.set('Español');app.refresh();self.assertNotIn('Distribución del juego incluida',[w['text'] for w,k,p in app.localized])
  finally:app.root.destroy()
