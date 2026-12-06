import json,sys
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from build_registry import generate
items=[dict(key='Base.HammerTest',display_name='Test Hammer',type='Normal',properties={'Weight':'1.0','DisplayCategory':'Tool'},alternates=[],icon='Hammer'),dict(key='Base.PantryTest',display_name='Test Pantry Food',type='Food',properties={'Weight':'0.2','HungerChange':'-20','DaysTotallyRotten':'1000000'},alternates=[],icon='Food')]
report=dict(schema=1,build41_user_confirmed=True,parse_errors=[],duplicate_definitions=[],items=items)
h,d,rows,b=generate(report)
assert len(rows)==2 and rows[1][6] and not rows[0][6] and b[3]==[1] and b[4]==[0]
assert generate(dict(report,items=list(reversed(items))))[1]==d
Path('source/catalog109_generated.h').write_text(h)
print('PASS: deterministic local registry IDs, weight and food metadata, category mapping')
