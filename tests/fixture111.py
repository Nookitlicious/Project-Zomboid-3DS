import sys,json,tempfile
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from export_build41 import export
from prepare_dev11 import make as base_make
from prepare_dev111 import make
from build_registry import generate
with tempfile.TemporaryDirectory() as t:
    root=Path(t);scripts=root/'media/scripts';scripts.mkdir(parents=True)
    (scripts/'items.txt').write_text('''module Base {
    item Raw { Type = Food, Weight = 0.2, HungerChange = -20, IsCookable = TRUE, DangerousUncooked = TRUE, MinutesToCook = 12, ReplaceOnCooked = Cooked, DaysFresh = 2, DaysTotallyRotten = 5, }
    item Cooked { Type = Food, Weight = 0.2, HungerChange = -20, DaysFresh = 2, DaysTotallyRotten = 5, }
    item Empty { Type = Normal, Weight = 0.1, CanStoreWater = TRUE, }
    item Sealed { Type = Food, Weight = 0.3, ThirstChange = -20, ReplaceOnUse = Empty, }
    item Full { Type = Drainable, Weight = 0.4, IsWaterSource = TRUE, CanStoreWater = TRUE, UseDelta = 0.25, ReplaceOnDeplete = Empty, }
    item Bandage { Type = Normal, Weight = 0.1, }
    item TestClub { Type = Weapon, Weight = 1, MinDamage = 0.8, MaxDamage = 1, MaxRange = 1.5, ConditionMax = 4, ConditionLowerChanceOneIn = 1, SwingTime = 1.5, }
    item SmallBag { Type = Container, Weight = 0.5, CanBeEquipped = Back, Capacity = 8, WeightReduction = 50, }
    item BigBag { Type = Container, Weight = 1, CanBeEquipped = Back, Capacity = 25, WeightReduction = 80, }
    item Handbag { Type = Container, Weight = 0.5, CanBeEquipped = Secondary, Capacity = 5, WeightReduction = 50, }
    item Unsafe { Type = Food, Weight = 0.2, HungerChange = -20, OnEat = Bad, ReplaceOnUse = Empty, ThirstChange = -20, }
    }''')
    report=export(root);report['build41_user_confirmed']=True
    h,d,m,_=base_make(report,root);new,stats=make(report)
    assert stats==dict(registry_sha256=d,cooking_replacements=1,sealed_drink_replacements=1,bandage_aliases=1,water_container_pairs=1,melee_weapons=1,inplace_cooking=0),stats
    assert generate(report)[0]==h
    src=Path('source');(src/'catalog109_generated.h').write_text(h);(src/'catalog11_generated.h').write_text(m);(src/'catalog109_generated.sha256').write_text(d+'\n');Path('Build41-items.json').write_text(json.dumps(report))
print('PASS: sparse action generation from synthetic Build41 metadata; unchanged registry and unsafe action rejection')
