"""Synthetic original-style item scripts and nested Lua lists; no game assets."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'catalog-tool')
from export_build41 import export
from build_registry import generate
from prepare_dev112 import make as backpacks
from prepare_dev12 import prepare,verify
from equipment12 import make as equipment
root=Path('fixture-game');scripts=root/'media/scripts';scripts.mkdir(parents=True)
(scripts/'items.txt').write_text('''module Base {
 item MaterialA { Type = Normal, Weight = 0.1, }
 item MaterialB { Type = Normal, Weight = 0.1, }
 item ResultA { Type = Normal, Weight = 0.2, }
 item Tool { Type = Weapon, Weight = 1, }
 item TestJacket { Type = Clothing, Weight = 1, BodyLocation = Jacket, BloodLocation = Jacket, BiteDefense = 75, ScratchDefense = 90, Insulation = 0.8, WaterResistance = 0.9, ConditionMax = 3, }
 item TestRound { Type = Normal, Weight = 0.02, }
 item TestGun { Type = Weapon, Weight = 1, Ranged = TRUE, AmmoType = TestRound, MaxAmmo = 5, MinDamage = 0.5, MaxDamage = 1, MaxRange = 8, ConditionMax = 4, ConditionLowerChanceOneIn = 10, }
 item TestShirt { Type = Clothing, Weight = 0.1, BodyLocation = Shirt, BiteDefense = 80, ScratchDefense = 90, Insulation = 0.4, WaterResistance = 0.2, ConditionMax = 3, }
 item TestShoes { Type = Clothing, Weight = 0.2, BodyLocation = Shoes, BiteDefense = 100, ScratchDefense = 100, ConditionMax = 3, }
 item BookCarpentry1 { Type = Literature, Weight = 0.3, SkillTrained = Woodwork, LvlSkillTrained = 1, NumLevelsTrained = 2, NumberOfPages = 220, }
 item Bandage { Type = Normal, Weight = 0.1, ReplaceOnUse = BandageDirty, }
 item BandageDirty { Type = Normal, Weight = 0.1, }
 item Empty { Type = Normal, Weight = 0.1, CanStoreWater = TRUE, }
 item Full { Type = Drainable, Weight = 0.4, IsWaterSource = TRUE, CanStoreWater = TRUE, UseWhileEquipped = TRUE, UseDelta = 0.25, ReplaceOnDeplete = Empty, }
 item Pills { Type = Drainable, Weight = 0.2, UseDelta = 0.5, }
 item Disinfectant { Type = Drainable, Weight = 0.3, UseDelta = 0.5, ReplaceOnDeplete = Empty, }
 item Splint { Type = Normal, Weight = 0.1, }
 item TestMeat { Type = Food, Weight = 0.2, HungerChange = -30, IsCookable = TRUE, DangerousUncooked = TRUE, MinutesToCook = 30, DaysFresh = 2, DaysTotallyRotten = 4, PoisonPower = 0.0, UnhappyChange = -5, }
 item Fruit { Type = Food, Weight = 0.2, HungerChange = -20, DaysFresh = 2, DaysTotallyRotten = 4, }
 item Bag { Type = Container, Weight = 0.5, CanBeEquipped = Back, Capacity = 15, WeightReduction = 70, }
 recipe Assemble { MaterialA=2, keep Tool, Result:ResultA, Time:50.0, Sound:Hammer, AnimNode:Craft, CanBeDoneFromFloor:true, NeedToBeLearn:false, OnGiveXP:Recipe.OnGiveXP.None, }
 recipe Craft Jacket { MaterialA, MaterialB, Result:TestJacket, Time:60, }
 recipe Unsafe { MaterialA, Result:ResultA, OnCreate:Recipe.OnCreate.Unknown, }
 recipe Locked { MaterialA, Result:ResultA, NeedToBeLearn:true, }
}''',encoding='utf-8')
lua=root/'media/lua/server/Items';lua.mkdir(parents=True)
(lua/'ProceduralDistributions.lua').write_text('''ProceduralDistributions.list = {
 KitchenFridge = { rolls=4, items={ "Base.Fruit", 10, "Base.Empty", 0, }, junk={items={"Base.Tool",100,},}, },
 ["KitchenDryFood"] = { items={"Base.MaterialA",2,"Base.MaterialB",3,}, },
 Other = {items={"Base.Tool",100,},},
}
ProceduralDistributions.list["GarageTools"] = { items={"Base.Tool",3,}, }''',encoding='utf-8')
r=export(root);r['build41_user_confirmed']=True;h,d,*_=generate(r);src=Path('source');(src/'catalog109_generated.h').write_text(h);(src/'catalog109_generated.sha256').write_text(d+'\n');Path('Build41-items.json').write_text(json.dumps(r));b,bs=backpacks(r);(src/'catalog112_generated.h').write_text(b);Path('Dev112-action-report.json').write_text(json.dumps(bs));sd=Path('fixture-sd');dst=sd/'3ds/zomboid3ds-dev10-gameplay';dst.mkdir(parents=True);(dst/'catalog109.sha256').write_text(d+'\n');(dst/'survivor12-0.sav').write_bytes(b'preserve test file');before=(dst/'survivor12-0.sav').read_bytes();prepare(root,sd);verify();j=json.loads(Path('Dev12-metadata-report.json').read_text());assert j['registry_sha256']==d and j['base']['supported_simple_recipes']==2 and j['base']['original_loot_pool_counts']==[1,0,0,2,1,0] and j['actions']['bandage_aliases']==1 and j['actions']['water_container_pairs']==1 and j['actions']['inplace_cooking']==1 and j['equipment']=={'imported_jackets':1,'imported_medical_items':3,'imported_wearables':2,'imported_skill_books':1,'imported_internal_magazine_firearms':1},j;assert (dst/'survivor12-0.sav').read_bytes()==before and (src/'catalog109_generated.h').read_text()==h
# Repeated metadata refresh preserves IDs and SD data.
prepare(root,sd);verify();print('PASS: nested and explicit Lua pools, zero weights, new recipe fields, callback/learning rejection, equipment metadata, repeat preparation and unchanged SD registry')
