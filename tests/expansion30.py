import sys,json
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from prepare_dev11 import recipe
from export_build41 import tokens
from prepare_rooms29 import main,verify
ids={'Base.ClothA':(50,True),'Base.Cutter':(51,True),'Base.Result':(52,True),'Base.Drain':(53,True)}
entries={k:{'type':t,'properties':p} for k,t,p in [('Base.ClothA','Clothing',{}),('Base.Cutter','Weapon',{}),('Base.Result','Normal',{}),('Base.Drain','Drainable',{'UseDelta':'0.1'})]}
r,reason=recipe('Other','Cut',list(tokens('destroy ClothA, keep Cutter, Result:Result=2,')),ids,entries);assert not reason and r[0][2]==2 and r[0][5]==2,r
assert not recipe('Base','Bad',list(tokens('Drain, Result:Result,')),ids,entries)[0]
p=Path('fixture-game/media/lua/server/Items/ProceduralDistributions.lua');p.write_text(p.read_text()+'''\nProceduralDistributions.list.KitchenCannedFood = {items={"Base.Fruit",10,"Base.NormalTire1",999}}\nProceduralDistributions.list.WardrobeMan = {items={"Base.Sheet",10}}\n''')
sys.argv=['prepare_rooms29.py','--game','fixture-game'];main();verify();j=json.loads(Path('Dev29-room-loot-report.json').read_text());assert j['weighted_entries_by_profile_and_fixture'][1][3]==3 and j['weighted_entries_by_profile_and_fixture'][2][2]==1,j
print('PASS: original room pools filter vehicle parts, plain clothing consumption, retained tool, module fallback, drainable rejection')
