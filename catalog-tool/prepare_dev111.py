#!/usr/bin/env python3
"""Generate optional item actions from the already verified local Build41 export.
No changes to the original registry, metadata, icons, world or SD card."""
import argparse, hashlib, json, re
from pathlib import Path
from build_registry import generate, number, cf
from prepare_dev11 import truth, atomic, food

def make(report):
    _, digest, rows, _ = generate(report)
    entries = {e['key']:e for e in report['items']}
    ids = {r[0]:i for i,r in enumerate(rows) if r[5]}
    # Explicit replacement only; reject callbacks and multi-output expressions.
    def resolve(key,value):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',value or ''):return -1
        return ids.get(value if '.' in value else key.rsplit('.',1)[0]+'.'+value,-1)
    cooked=[]; drinks=[]; medical=[]; water=[]; melee=[]; inplace=[]
    forbidden=('OnEat','OnCooked','OnCreate','OnUse','Alcoholic','Poison','PoisonPower','PoisonDetectionLevel','FoodSicknessChange','StressChange','FatigueChange','PainReduction','EnduranceChange','BoredomChange','UnhappyChange','CustomContextMenu','CantEat','Obsolete','Hidden')
    for key,i in ids.items():
        p=entries[key]['properties']; typ=entries[key]['type'].lower()
        if key in ('Base.Bandage','Base.RippedSheets') and typ=='normal' and not any(truth(p,k) for k in ('UseDelta','ReplaceOnUseOn','OnCreate','OnUse','Obsolete','Hidden')) and p.get('ReplaceOnUse','') in ('',key.rsplit('.',1)[1]+'Dirty',key+'Dirty'):
            medical.append(i+50)
        # In-place cooking is the normal format for many meats and vegetables.
        if typ=='food' and truth(p,'IsCookable') and not truth(p,'ReplaceOnCooked') and not any(truth(p,k) for k in ('Alcoholic','Poison','PoisonPower','PoisonDetectionLevel','OnEat','OnCooked','OnCreate','OnUse','ReplaceOnUse','ReplaceOnUseOn','UseDelta','UseWhileEquipped','CantEat','Obsolete','Hidden','FoodSicknessChange','PainReduction','EnduranceChange','StressChange','FatigueChange')):
            h=number(p,'HungerChange') or 0;t=number(p,'ThirstChange') or 0;mins=number(p,'MinutesToCook');r=number(p,'DaysTotallyRotten');f=number(p,'DaysFresh')
            if r is None or r>=1000000:r=f=0
            if (h<0 or t<0) and mins is not None and 0<mins<=240 and (r==0 or (0<r<=10000 and f is not None and 0<=f<=r)):
                inplace.append((i+50,max(1,min(40,mins/6)),f,r,max(-100,min(100,-h)),max(-100,min(100,-t))))
        if any(truth(p,k) for k in forbidden):continue
        # Only explicit original clean-water drainables with one unambiguous empty item.
        if typ=='drainable' and truth(p,'IsWaterSource') and truth(p,'CanStoreWater') and not truth(p,'TaintedWater'):
            target=resolve(key,p.get('ReplaceOnDeplete',''));delta=number(p,'UseDelta')
            if target>=0 and target!=i and delta is not None and 0<delta<=1:
                dst=entries[rows[target][0]];q=dst['properties'];uses=round(1/delta)
                if 1<=uses<=100 and abs(uses*delta-1)<.02 and dst['type'].lower()=='normal' and truth(q,'CanStoreWater') and not any(truth(q,k) for k in ('OnCreate','OnUse','UseDelta','Obsolete','Hidden')):
                    water.append((i+50,target+50,uses))
        if typ=='weapon' and not any(truth(p,k) for k in ('Ranged','AmmoType','MagazineType','Projectile','OtherHandRequire','OtherHandUse','UseDelta','ReplaceOnUse','ReplaceOnUseOn','UseWhileEquipped','PhysicsObject')):
            lo=number(p,'MinDamage');hi=number(p,'MaxDamage');reach=number(p,'MaxRange');cond=number(p,'ConditionMax');chance=number(p,'ConditionLowerChanceOneIn');swing=number(p,'SwingTime') or number(p,'MinimumSwingTime') or 1
            if None not in (lo,hi,reach,cond,chance) and 0<lo<=hi<=5 and .3<=reach<=3 and 1<=cond<=1000 and cond==int(cond) and 1<=chance<=10000 and chance==int(chance) and 0<swing<=20:
                melee.append((i+50,lo,hi,reach,int(cond),int(chance),max(.4,min(1.6,swing*.45)),max(8,min(22,8+rows[i][2]*3))))
        if typ!='food':continue
        h=number(p,'HungerChange') or 0;t=number(p,'ThirstChange') or 0
        target=resolve(key,p.get('ReplaceOnCooked',''))
        mins=number(p,'MinutesToCook')
        if truth(p,'IsCookable') and target>=0 and target!=i and mins is not None and 0<mins<=240 and not truth(p,'ReplaceOnUse') and not truth(p,'UseDelta') and not truth(p,'ReplaceOnUseOn') and not truth(p,'UseWhileEquipped'):
            dst=entries[rows[target][0]];q=dst['properties']
            if food(q,dst['type'],True)[0] and not any(truth(q,k) for k in forbidden+('IsCookable','DangerousUncooked','ReplaceOnUse','UseDelta')) and ((number(q,'HungerChange') or 0)<0 or (number(q,'ThirstChange') or 0)<0):
                # Runtime also requires a usable existing food action for the result.
                r=number(p,'DaysTotallyRotten');f=number(p,'DaysFresh')
                if r is None or r>=1000000:r=f=0
                if r==0 or (0<r<=10000 and f is not None and 0<=f<=r):cooked.append((i,target,max(1,min(40,mins/6)),f,r))
        target=resolve(key,p.get('ReplaceOnUse',''))
        if target>=0 and target!=i and t<0 and h<=0 and not any(truth(p,k) for k in ('IsCookable','DangerousUncooked','UseDelta','ReplaceOnCooked','ReplaceOnUseOn','UseWhileEquipped')):
            dst=entries[rows[target][0]];q=dst['properties']
            if dst['type'].lower()=='normal' and not any(truth(q,k) for k in ('OnCreate','OnUse','UseDelta','Obsolete','Hidden')):
                # Only nonperishable, single-use sealed drinks; no drainables.
                rotten=number(p,'DaysTotallyRotten')
                if rotten is None or rotten>=1000000:drinks.append((i,target,min(100,-t),min(100,-h)))
    # Ambiguous empty containers are not automatically filled as a guessed item.
    water=[v for v in water if sum(w[1]==v[1] for w in water)==1]
    # Sparse, sorted rows; stable item IDs are base + 50. No per-item runtime allocation.
    lines=['/* Private Build41 action metadata. */',f'#define CAT111_COUNT {len(rows)}',f'#define CAT111_COOK_N {len(cooked)}',f'#define CAT111_DRINK_N {len(drinks)}',f'#define CAT111_MED_N {len(medical)}',f'#define CAT111_WATER_N {len(water)}',f'#define CAT111_MELEE_N {len(melee)}', 'static const unsigned char cat111_hash[32]={'+','.join(map(str,bytes.fromhex(digest)))+'};','static const Cat111Cook cat111_cooks[CAT111_COOK_N?CAT111_COOK_N:1]={']
    lines += ['{%d,%d,%s,%s,%s},'%(i+50,j+50,cf(t),cf(f),cf(r)) for i,j,t,f,r in sorted(cooked)] or ['{0},']
    lines += ['};','static const Cat111Drink cat111_drinks[CAT111_DRINK_N?CAT111_DRINK_N:1]={']
    lines += ['{%d,%d,%s,%s},'%(i+50,j+50,cf(t),cf(h)) for i,j,t,h in sorted(drinks)] or ['{0},']
    lines += ['};','static const Cat111Melee cat111_melees[CAT111_MELEE_N?CAT111_MELEE_N:1]={'+(','.join('{%d,%s,%s,%s,%d,%d,%s,%s}'%(i,cf(lo),cf(hi),cf(r),c,ch,cf(t),cf(cost)) for i,lo,hi,r,c,ch,t,cost in sorted(melee)) or '{0}')+'};','static const Cat111Water cat111_waters[CAT111_WATER_N?CAT111_WATER_N:1]={'+(','.join('{%d,%d,%d}'%v for v in sorted(water)) or '{0}')+'};','static const unsigned short cat111_med[CAT111_MED_N?CAT111_MED_N:1]={'+(','.join(map(str,sorted(medical))) or '0')+'};']
    lines += [f'#define CAT111_INPLACE_N {len(inplace)}','static const Cat111Inplace cat111_inplaces[CAT111_INPLACE_N?CAT111_INPLACE_N:1]={'+(','.join('{%d,%s,%s,%s,%s,%s}'%(i,cf(t),cf(f),cf(r),cf(h),cf(w)) for i,t,f,r,h,w in sorted(inplace)) or '{0}')+'};']
    return '\n'.join(lines)+'\n',dict(registry_sha256=digest,cooking_replacements=len(cooked),sealed_drink_replacements=len(drinks),bandage_aliases=len(medical),water_container_pairs=len(water),melee_weapons=len(melee),inplace_cooking=len(inplace))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--report',type=Path,default=Path('Build41-items.json'));ap.add_argument('--source',type=Path,default=Path('source'));a=ap.parse_args()
    try:
        report=json.loads(a.report.read_text(encoding='utf-8-sig'));h,d,_,_=generate(report)
        if (a.source/'catalog109_generated.h').read_text(encoding='utf-8')!=h or (a.source/'catalog109_generated.sha256').read_text().strip()!=d:raise ValueError('Existing registry mismatch; no files changed')
        text,stats=make(report);atomic(a.source/'catalog111_generated.h',text);atomic(Path('Dev111-action-report.json'),json.dumps(dict(stats,metadata_sha256=hashlib.sha256(text.encode()).hexdigest()),indent=2)+'\n');print(json.dumps(stats,indent=2))
    except (OSError,ValueError,KeyError) as e:ap.error(str(e))
if __name__=='__main__':main()
