import sys,json,csv
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from export_build41 import export
from build_registry import generate
from prepare_dev112 import make as backpacks
from prepare_items27 import run
from prepare_survival28 import build,main,verify
p=Path('fixture-game/media/scripts/items.txt');p.write_text(p.read_text()+'''\nmodule Base {
 item Generator { Type = Normal, Weight = 5, }
 item EmptyPetrolCan { Type = Normal, Weight = 0.5, }
 item Garbagebag { Type = Normal, Weight = 0.1, }
 item FishingRod { Type = Normal, Weight = 0.5, }
 item Worm { Type = Normal, Weight = 0.01, }
 item TreeBranch { Type = Normal, Weight = 0.1, }
 item Bass { Type = Food, Weight = 0.2, HungerChange = -20, DaysFresh = 2, DaysTotallyRotten = 4, }
 item Carrots { Type = Food, Weight = 0.2, HungerChange = -10, DaysFresh = 5, DaysTotallyRotten = 9, }
}\nmodule farming { item CarrotSeed { Type = Normal, Weight = 0.01, } }\n''')
r=export(Path('fixture-game'));r['build41_user_confirmed']=True;h,d,rows,_=generate(r);ids={v[0]:i+50 for i,v in enumerate(rows)};src=Path('source');(src/'catalog109_generated.h').write_text(h);(src/'catalog109_generated.sha256').write_text(d+'\n');Path('Build41-items.json').write_text(json.dumps(r));b,bs=backpacks(r);(src/'catalog112_generated.h').write_text(b);Path('Dev112-action-report.json').write_text(json.dumps(bs));sd=Path('fixture-sd');dst=sd/'3ds/zomboid3ds-dev10-gameplay';(dst/'catalog109.sha256').write_text(d+'\n');run(Path('fixture-game'),sd);sys.argv=['prepare_survival28.py'];main();verify();stats=json.loads(Path('Dev28-survival-report.json').read_text());assert stats['generator_available'] and 'Carrot' in stats['crops'] and 'Base.Bass' in stats['fish_items'] and 'Base.TreeBranch' in stats['forage_items'];Path('tests/survival28_ids.h').write_text('\n'.join(f'#define I28_{k.split(".")[-1].upper()} {ids[k]}' for k in ('Base.Generator','Base.EmptyPetrolCan','Base.Garbagebag','Base.FishingRod','Base.Worm','Base.TreeBranch','Base.Bass','Base.Carrots','farming.CarrotSeed','Base.GasCan','Base.Plank','Base.Nails','Base.Hammer'))+'\n')
print('PASS: metadata exact original keys; generator eligibility, crops, fishing and foraging validated')
