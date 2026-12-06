import tempfile, unittest
from pathlib import Path
from export_build41 import parse_items,export
class CatalogTests(unittest.TestCase):
 def test_parse(self):
  data='''module Base { /* item Fake {} */ item Apple { Type = Food, DisplayName = "Apple, red", Weight = 0.2, Icon = Apple, } recipe X { item NotAnItem { } } item Hammer { Type = Weapon, Weight = 1, } } module Other { item Apple { Type = Normal, } }'''
  parsed=dict(parse_items(data));self.assertEqual(set(parsed),{'Base.Apple','Base.Hammer','Other.Apple'});self.assertEqual(parsed['Base.Apple']['DisplayName'],'Apple, red');self.assertEqual(parsed['Base.Apple']['Weight'],'0.2')
 def test_export(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t); scripts=root/'media/scripts';scripts.mkdir(parents=True);tex=root/'media/textures';tex.mkdir();lua=root/'media/lua/server';lua.mkdir(parents=True)
   (scripts/'a.txt').write_text('module Base { item Apple {Type=Food, Icon=Apple,} }');(scripts/'b.txt').write_text('module Base { item Apple {Type=Food, Weight=0.2,} item Hammer { Type=Weapon, } }');(scripts/'bad.txt').write_text('module Base { item Bad {');(tex/'Item_Apple.png').touch();(lua/'Distributions.lua').touch()
   r=export(root);self.assertEqual(r['item_count'],2);self.assertEqual(len(r['duplicate_definitions']),1);self.assertEqual(len(r['parse_errors']),1);self.assertEqual(r['items'][0]['loose_icon_candidates'],['media/textures/Item_Apple.png']);self.assertEqual(len(r['loot_distribution_files']),1);self.assertFalse(r['build_version_verified'])
 def test_empty(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(ValueError):export(Path(t))
if __name__=='__main__':unittest.main()
