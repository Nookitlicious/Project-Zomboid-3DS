from pathlib import Path
import sys
sys.path.insert(0,'catalog-tool')
from prepare_dev11 import recipe
from export_build41 import tokens
ids={f'Base.{k}':(i+50,True) for i,k in enumerate(('A','B','C','Tool','Tool2','Result'))}
entries={k:{'type':'Normal','properties':{}} for k in ids}
def check(s):return recipe('Base','Test',list(tokens(s)),ids,entries)
r,reason=check('A/B=2, keep Tool/Tool2, Result:Result, SkillRequired:Cooking=2;Doctor=1;, OnGiveXP:Recipe.OnGiveXP.None, Time:50,');assert not reason and len(r)==4 and all(v[4][0][1]==2 and v[5]==2 and v[6][4]==2 and v[6][2]==1 and v[7]==1 for v in r),r
assert len(check('A/Missing, Result:Result,')[0])==1
for s in ('A, Result:Result, SkillRequired:MetalWelding=2,','A, Result:Result, NeedToBeLearn:true,','A, Result:Result, OnCreate:Something,','A=1/B=2, Result:Result,','A, keep A, Result:Result,','A, Result:Result, NearItem:Stove,'):
    assert not check(s)[0],s
print('PASS: alternative ingredients and tools, quantities, skill gates, no-XP metadata and unsafe callback rejection')
