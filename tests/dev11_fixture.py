import sys,tempfile,struct
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from prepare_dev11 import make,check_sd
from export_build41 import export
from build_registry import generate
with tempfile.TemporaryDirectory() as t:
    root=Path(t);scripts=root/'media/scripts';scripts.mkdir(parents=True)
    (scripts/'items.txt').write_text('''module Base {
    item Hammer { Type = Weapon, Weight = 1.0, DisplayCategory = Tool, }
    item Fruit { Type = Food, Weight = 0.2, HungerChange = -20, ThirstChange = -5, DaysFresh = 2, DaysTotallyRotten = 5, DisplayCategory = Food, }
    item RawMeat { Type = Food, Weight = 0.3, HungerChange = -30, DaysFresh = 1, DaysTotallyRotten = 3, DangerousUncooked = TRUE, }
    item MaterialA { Type = Normal, Weight = 0.2, DisplayCategory = Material, }
    item MaterialB { Type = Normal, Weight = 0.3, DisplayCategory = Material, }
    item Product { Type = Normal, Weight = 0.6, DisplayCategory = Material, }
    item Drink { Type = Food, Weight = 0.2, ThirstChange = -15, }
    item Special { Type = Food, Weight = 0.2, HungerChange = -15, OnEat = Custom, }
    recipe Assemble Product { MaterialA=2, MaterialB, Result:Product, Time:50, Category:General, }
    recipe Unsafe Callback { MaterialA, Result:Product, OnCreate:DoSomething, Time:50, }
    recipe Unsafe Alternative { MaterialA/MaterialB, Result:Product, Time:50, }
    recipe Unsafe Food { Fruit, Result:Product, Time:50, }
    recipe Unsafe Keep { keep MaterialA, Result:Product, Time:50, }
    recipe Retain Tool { MaterialA, keep MaterialB, Result:Product, Time:50, }
    }''')
    lua=root/'media/lua/server/Items';lua.mkdir(parents=True)
    (lua/'ProceduralDistributions.lua').write_text('ProceduralDistributions.list["KitchenFridge"] = { rolls = 4, items = { "Base.Fruit", 10, "Base.Drink", 2, "Base.DoesNotExist", 1, }, junk = { items = { "Base.Special", 100, }, }, }\nProceduralDistributions.list.KitchenDryFood = { items = { "MaterialA", 2, "MaterialB", 6, }, }\nProceduralDistributions.list.SomeOther = { items = { "Base.Product", 100, }, }')
    report=export(root);report['build41_user_confirmed']=True
    h,d,m,stats=make(report,root)
    assert (h,d)==generate(report)[:2]
    assert stats['definitions']==8 and stats['supported_simple_recipes']==2 and stats['perishable_food_actions']==1 and stats['food_actions']==2,stats
    assert stats['original_loot_pool_counts']==[2,0,0,2,0,0] and stats['unmatched_loot_keys']==['Base.DoesNotExist'],stats
    src=Path('source');(src/'catalog109_generated.h').write_text(h);(src/'catalog11_generated.h').write_text(m)
    sd=root/'sd';sd.mkdir();save=sd/'survivor12-0.sav';save.write_bytes(struct.pack('<II',0x47313253,6));check_sd(sd,d)
    save.write_bytes(struct.pack('<II',0x47313253,7))
    try:check_sd(sd,d);raise AssertionError('unbound v7 accepted')
    except ValueError:pass
    marker=sd/'catalog109.sha256';marker.write_text(d);check_sd(sd,d)
    try:check_sd(sd,'0'*64);raise AssertionError('mismatched registry accepted')
    except ValueError:pass
print('PASS: local script export, stable registry, safe food metadata, simple recipe extraction, rejection of special recipes and mismatched registry')
