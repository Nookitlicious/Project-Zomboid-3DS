"""Original-style local conversion fixture. No commercial assets."""
import json,sys,csv
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from export_build41 import export
from build_registry import generate
from prepare_dev112 import make as backpacks
from prepare_items27 import run,verify27
root=Path('fixture-game');p=root/'media/scripts/items.txt';s=p.read_text();i=s.rfind('}')
p.write_text(s[:i]+'''
 item Plank { Type = Normal, Weight = 1, Icon = Plank, }
 item Nails { Type = Normal, Weight = 0.01, Icon = Nails, }
 item Sheet { Type = Normal, Weight = 0.1, }
 item Hammer { Type = Weapon, Weight = 1, }
 item NormalTire1 { Type = Normal, Weight = 10, DisplayCategory = Mechanics, }
 item EngineParts { Type = Normal, Weight = 1, }
 item Brake3 { Type = Normal, Weight = 1, }
 item CarBatteryCharger { Type = Normal, Weight = 1, DisplayCategory = Mechanics, }
 item GasCan { Type = Normal, Weight = 1, DisplayCategory = VehicleMaintenance, }
 item Secret { Type = Normal, Weight = 1, Hidden = TRUE, }
 item DetachMag { Type = Normal, Weight = 0.2, AmmoType = TestRound, MaxAmmo = 5, }
 item DetachGun { Type = Weapon, Weight = 1, Ranged = TRUE, AmmoType = TestRound, MaxAmmo = 5, MagazineType = DetachMag, MinDamage = 0.5, MaxDamage = 1, MaxRange = 8, ConditionMax = 4, ConditionLowerChanceOneIn = 10, }
 item AmmoBox { Type = Normal, Weight = 1, }
 item FoodProduct { Type = Food, Weight = 0.2, HungerChange = -30, DaysFresh = 4, DaysTotallyRotten = 8, }
 item UniqueTool { Type = Normal, Weight = 0.5, DisplayCategory = Tool, }
 recipe Open Box { AmmoBox, Result:TestRound=50, Time:50, }
 recipe Mix Fruit { Fruit, MaterialA, Result:FoodProduct, Time:50, }
 recipe Vehicle recipe { MaterialA, Result:Brake3, Time:50, }
}
module farming { item CabbageSeed { Type = Normal, Weight = 0.01, DisplayCategory = Farming, } }
''')
lua=root/'media/lua/server/Items';p=lua/'ProceduralDistributions.lua';p.write_text(p.read_text()+'''
ProceduralDistributions.list.PoliceGunStorage = { rolls=4, items={"Base.TestGun",10,"Base.TestRound",20,"Base.AmmoBox",8,"Base.NormalTire1",1000}, junk={items={"Base.GasCan",1,"Base.EngineParts",1000}} }
ProceduralDistributions.list.HardwareStore = { items={"Base.Plank",10,"Base.Nails",20,"Base.Hammer",4,"Base.CarBatteryCharger",1,"Base.Brake3",1000}, }
''')
(lua/'Distributions.lua').write_text('''Distributions = { hospital = { counter={items={"Base.Bandage",10,"Base.Secret",99}}, }, }''')
r=export(root);r['build41_user_confirmed']=True;h,d,rows,_=generate(r);ids={v[0]:i+50 for i,v in enumerate(rows)};src=Path('source');(src/'catalog109_generated.h').write_text(h);(src/'catalog109_generated.sha256').write_text(d+'\n');Path('Build41-items.json').write_text(json.dumps(r));b,bs=backpacks(r);(src/'catalog112_generated.h').write_text(b);Path('Dev112-action-report.json').write_text(json.dumps(bs));sd=Path('fixture-sd');dst=sd/'3ds/zomboid3ds-dev10-gameplay';(dst/'catalog109.sha256').write_text(d+'\n');before=(dst/'survivor12-0.sav').read_bytes();run(root,sd);verify27();assert (dst/'survivor12-0.sav').read_bytes()==before
j=json.loads(Path('Dev27-item-coverage.json').read_text());c={v['original_key']:v for v in csv.DictReader(Path('Dev27-item-coverage.csv').open())};assert j['eligible_nonvehicle']==j['original_distribution_items']+j['rare_fallback_items'];assert set(j['vehicle_excluded_keys'])=={'Base.NormalTire1','Base.EngineParts','Base.Brake3'},j
for key in ('Base.GasCan','Base.CarBatteryCharger','Base.TestGun','Base.Bandage','Base.Nails'):assert c[key]['loot_source']=='original_literal_distribution',c[key]
assert c['Base.UniqueTool']['loot_source']=='rare_port_fallback' and c['Base.UniqueTool']['coverage']=='collectible_only'
assert 'magazine_loading_and_ejection' in c['Base.DetachMag']['implemented_handlers'] and 'detachable_magazine_firearm' in c['Base.DetachGun']['implemented_handlers']
assert c['Base.Secret']['exclusion']=='hidden_or_internal';assert 'native_material_plank' in c['Base.Plank']['implemented_handlers'];assert 'recipe_output' in c['Base.FoodProduct']['implemented_handlers'];assert 'recipe_output' not in c['Base.Brake3']['implemented_handlers']
keys=['Plank','Nails','Hammer','NormalTire1','EngineParts','Brake3','GasCan','AmmoBox','TestRound','Fruit','FoodProduct','MaterialA','UniqueTool','DetachMag','DetachGun'];Path('tests/item27_ids.h').write_text('\n'.join(f'#define TEST_{k.upper()} {ids["Base."+k]}' for k in keys)+f'\n#define TEST_SEED {ids["farming.CabbageSeed"]}\n')
print('PASS: every eligible item assigned, all synthetic vehicle-exclusive items filtered, multipurpose items retained, handler coverage separated from collectible-only')
# Integrity verification catches a stale/modified generated header.
p=src/'catalog27_generated.h';original=p.read_bytes();p.write_bytes(original+b'\n');
try:verify27();raise AssertionError('tampered receipt passed')
except ValueError:pass
finally:p.write_bytes(original)
verify27()
