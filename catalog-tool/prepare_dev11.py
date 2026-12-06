#!/usr/bin/env python3
"""Private local Build 41 metadata extension. Never reorders the legacy registry."""
import argparse, json, re, math, collections, hashlib, os, struct, itertools
from pathlib import Path
from export_build41 import export, tokens, block, scalar_properties
from build_registry import generate, number, cstr, cf
from loot11 import extract
from item27 import exclusion

MAX_RECIPES=4096

def truth(p,k):
    v=str(p.get(k,'')).strip().lower()
    if v in ('','false','none','nil'):return False
    try:return float(v)!=0
    except ValueError:return True
def food(p,typ,usable):
    if not usable or typ.lower()!='food':return (0,0,0,0,0)
    h=number(p,'HungerChange') or 0;t=number(p,'ThirstChange') or 0
    if h>=0 and t>=0:return (0,0,0,0,0)
    # Reject any semantics that are not implemented, including drainable uses and replacement containers.
    deny=('IsCookable','DangerousUncooked','Alcoholic','Poison','PoisonPower','PoisonDetectionLevel','FoodSicknessChange','StressChange','FatigueChange','PainReduction','EnduranceChange','BoredomChange','UnhappyChange','OnEat','OnCooked','OnCreate','ReplaceOnUse','ReplaceOnUseOn','CustomContextMenu','CantEat','RemoveUnhappinessWhenCooked','BadCold','GoodHot')
    if any(truth(p,k) for k in deny):return (0,0,0,0,0)
    if any(k in p and number(p,k) is None for k in ('DaysFresh','DaysTotallyRotten','HungerChange','ThirstChange')):return (0,0,0,0,0)
    r=number(p,'DaysTotallyRotten');f=number(p,'DaysFresh')
    if r is None or r>=1000000:r=f=0
    elif r<=0 or r>10000 or f is None or not 0<=f<=r:return (0,0,0,0,0)
    return (1,max(-100,min(100,-h)),max(-100,min(100,-t)),f,r)

def recipes_in(text):
    ts=list(tokens(text));i=0
    while i+2<len(ts):
        if ts[i]=='module' and ts[i+2]=='{':
            module=ts[i+1];body,i=block(ts,i+2);j=0
            while j<len(body):
                if body[j]=='recipe':
                    k=j+1
                    while k<len(body) and body[k] not in ('{','}'):k+=1
                    if k>=len(body) or body[k]!='{':break
                    fields,end=block(body,k);yield module,' '.join(body[j+1:k]),fields;j=end
                elif body[j]=='{':_,j=block(body,j)
                else:j+=1
        else:i+=1

# Map only skills already represented by the native progression system.
RECIPE_SKILLS={'Fitness':0,'Doctor':2,'FirstAid':2,'Woodwork':3,'Carpentry':3,'Cooking':4,'Farming':5,'Aiming':6,'Reloading':7}

def recipe(module,name,fields,ids,entries):
    """Return supported concrete ingredient variants and a first rejection reason.
    Never execute arbitrary Lua, drainables or learned recipes. Only plain
    whole-item destroy selectors are supported.
    A slash group consumes exactly one choice, not all of them.
    """
    fields_text=[];cur=[]
    for t in fields+[',']:
        if t==',':
            if cur:fields_text.append(' '.join(cur));cur=[]
        else:cur.append(t)
    groups=[];result=None;seconds=2.0;skills=[0]*8;xp_mode=0
    def item(s,keep=False,output=False):
        m=re.fullmatch(r'([A-Za-z0-9_.-]+)(?:\s*=\s*(\d+))?',s.strip())
        if not m:return None
        key=m[1] if '.' in m[1] else module+'.'+m[1]
        if key not in ids and '.' not in m[1]:key='Base.'+m[1]
        if key not in ids:return None
        n=int(m[2] or 1);e=entries[key];p=e['properties']
        if not 1<=n<=(64 if output else 16) or not ids[key][1] or e['type'].lower() not in (('normal','weapon','clothing','container','food') if output else ('normal','weapon','clothing','container') if keep else ('normal','food','clothing','container')) or any(truth(p,k) for k in ('Obsolete','Hidden','OnCreate','ReplaceOnUse','ReplaceOnUseOn','CanStoreWater','IsWaterSource','UseWhileEquipped','UseDelta')):return None
        if e['type'].lower()=='food' and not food(p,e['type'],True)[0]:return None
        return ids[key][0],n
    for field in fields_text:
        m=re.fullmatch(r'([A-Za-z]+)\s*:\s*(.*)',field)
        if m:
            key,value=m.groups()
            if key=='Result':
                if result is not None:return [],'duplicate result'
                result=item(value,output=True)
                if result is None:return [],'unsupported output'
            elif key=='Time':
                try:seconds=float(value)/50
                except ValueError:return [],'invalid time'
                if not math.isfinite(seconds) or not 0<seconds<=120:return [],'invalid time'
            elif key in ('Category','Sound','AnimNode','Prop1','Prop2','Tooltip'):pass
            elif key in ('CanBeDoneFromFloor','StopOnWalk') and value.lower()=='true':pass # current actions stop on movement, carried inputs only
            elif key=='CanBeDoneFromFloor' and value.lower()=='false':pass
            elif key in ('NeedToBeLearn','AllowDestroyedItem','RemoveResultItem','Hidden','IsHidden','isHidden','AllowRottenItem','AllowFrozenItem') and value.lower()=='false':pass
            elif key=='OnGiveXP' and value in ('Recipe.OnGiveXP.None','None'):xp_mode=1
            elif key=='SkillRequired':
                for requirement in value.strip().rstrip(';').split(';'):
                    sm=re.fullmatch(r'([A-Za-z]+)\s*=\s*(\d+)',requirement.strip())
                    if not sm or sm[1] not in RECIPE_SKILLS or not 0<=int(sm[2])<=10:return [],'unsupported skill requirement'
                    idx=RECIPE_SKILLS[sm[1]];skills[idx]=max(skills[idx],int(sm[2]))
            else:return [],'unsupported field '+key
        else:
            is_keep=field.startswith('keep ');value=field[5:] if is_keep else field[8:] if field.startswith('destroy ') else field
            # B41 A/B/C=2 means two of one alternative. Do not reinterpret mixed quantities.
            parts=[p.strip() for p in value.split('/')]
            if len(parts)>32:return [],'too many alternatives'
            if len(parts)>1 and '=' in parts[-1] and not any('=' in p for p in parts[:-1]):
                q=parts[-1].split('=',1)[1].strip();parts[-1]=parts[-1].split('=',1)[0].strip();parts=[p+'='+q for p in parts]
            elif len(parts)>1 and any('=' in p for p in parts):return [],'ambiguous alternative quantities'
            opts=[]
            for part in parts:
                v=item(part,is_keep)
                if v and v not in opts:opts.append(v)
            if not opts:return [],'unsupported ingredient or tool'
            groups.append((is_keep,opts))
    if not result or not groups or len(groups)>4:return [],'missing result or too many ingredient groups'
    if math.prod(len(g[1]) for g in groups)>256:return [],'alternative expansion limit'
    variants=[];seen=set()
    for choice in itertools.product(*(g[1] for g in groups)):
        inputs=collections.Counter();kept=collections.Counter()
        for (keep,_),(kind,num) in zip(groups,choice):(kept if keep else inputs)[kind]+=num
        if not inputs or not 1<=len(inputs)+len(kept)<=4 or set(inputs)&set(kept) or sum(inputs.values())>32 or result[0] in inputs or result[0] in kept or any(v>16 for v in (*inputs.values(),*kept.values())):continue
        ins=sorted(inputs.items())+sorted(kept.items());mask=sum(1<<i for i in range(len(inputs),len(ins)))
        key=tuple(ins),mask
        if key in seen:continue
        seen.add(key);variants.append((name[:96],result[0],result[1],max(.5,min(12,seconds)),ins,mask,skills,xp_mode))
    if len(variants)>1:
        variants=[(f'{v[0][:82]} ({i+1}/{len(variants)})',*v[1:]) for i,v in enumerate(variants)]
    return variants,('' if variants else 'unsupported ingredient overlap or count')

def make(report,game):
    header,digest,rows,buckets=generate(report)
    entries={e['key']:e for e in report['items']};ids={r[0]:(i+50,r[5] and not exclusion(entries[r[0]],r)) for i,r in enumerate(rows)}
    foods=[food(entries[r[0]]['properties'],entries[r[0]]['type'],r[5]) for r in rows]
    accepted=[];seen=set();total=0;accepted_blocks=0;reject_fields=collections.Counter();reject_reasons=collections.Counter()
    for p in sorted((game/'media/scripts').rglob('*.txt')):
        raw=p.read_bytes()
        try:text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:text=raw.decode('cp1252')
        for module,name,fields in recipes_in(text):
            total+=1;variants,reason=recipe(module,name,fields,ids,entries)
            if variants:
                accepted_blocks+=1
                for v in variants:
                    if repr(v) not in seen:accepted.append(v);seen.add(repr(v))
            else:
                reject_reasons[reason]+=1
                reject_fields.update(t.split(':',1)[0] for t in fields if re.match(r'^[A-Za-z]+:',t))
    if len(accepted)>MAX_RECIPES:raise ValueError('Recipe count exceeds runtime bound')
    loot,lists,unmatched=extract(game,ids,entries)
    lines=['/* Private local metadata; exact existing catalog IDs. */',f'#define CAT11_COUNT {len(rows)}',f'#define RECIPE11_COUNT {len(accepted)}','static const unsigned char cat11_hash[32]={'+','.join(map(str,bytes.fromhex(digest)))+'};','static const Cat11Food cat11_foods[CAT11_COUNT]={']
    lines+=['{'+str(v[0])+','+','.join(cf(x) for x in v[1:])+'},' for v in foods]
    # Exact original tool IDs; only presence is borrowed, never convert or remove them.
    keys=('Base.Hammer','Base.Saw','Base.Screwdriver','Base.Trowel','Base.TinOpener')
    aliases=[ids[k][0] if k in ids and ids[k][1] else -1 for k in keys]
    lines+=['};','#define CAT11_TOOL_ALIASES 1','static const int cat11_tools[5]={'+','.join(map(str,aliases))+'};','static const Recipe11 recipe11_rows[RECIPE11_COUNT?RECIPE11_COUNT:1]={']
    for name,out,n,sec,ins,mask,skills,xp_mode in accepted:
        kinds=[v[0] for v in ins]+[0]*(4-len(ins));counts=[v[1] for v in ins]+[0]*(4-len(ins))
        lines+=['{'+','.join([cstr(name),str(out),str(n),cf(sec),str(len(ins)), '{'+','.join(map(str,kinds))+'}', '{'+','.join(map(str,counts))+'}',str(mask),'{'+','.join(map(str,skills))+'}',str(xp_mode)])+'},']
    if not accepted:lines+=['{0},']
    lines+=['};']
    flat=[];starts=[];lengths=[]
    for pool in loot:starts.append(len(flat));lengths.append(len(pool));flat.extend(pool)
    lines+=['static const Cat11Loot cat11_loot['+str(max(1,len(flat)))+']={'+(','.join('{%d,%du}'%(k,w) for k,w in flat) or '{0,0}')+'};','static const uint32_t cat11_loot_start[6]={'+','.join(map(str,starts))+'},cat11_loot_len[6]={'+','.join(map(str,lengths))+'};']
    stats={'definitions':len(rows),'carryable':sum(r[5] for r in rows),'food_actions':sum(v[0] or r[6] for v,r in zip(foods,rows)),'perishable_food_actions':sum(v[0] and v[4]>0 for v in foods),'recipe_blocks':total,'recipe_parser':3,'loot_parser':26,'supported_simple_recipes':accepted_blocks,'supported_recipe_variants':len(accepted),'recipe_rejection_reasons':dict(reject_reasons.most_common()),'registry_sha256':digest,'original_loot_lists':lists,'original_loot_pool_counts':lengths,'unmatched_loot_keys':unmatched,'rejected_recipe_fields':dict(reject_fields.most_common(30))}
    return header,digest,'\n'.join(lines)+'\n',stats

def atomic(p,data):
    tmp=p.with_name(p.name+'.tmp');tmp.write_text(data,encoding='utf-8',newline='\n');tmp.replace(p)

def check_sd(dst,d):
    if not dst.is_dir():raise ValueError('Existing SD game folder missing')
    marker=dst/'catalog109.sha256'
    if marker.exists():
        if marker.read_text().strip()!=d:raise ValueError('Local game export differs from installed registry. Use original matching Build 41 files; no IDs changed.')
    else:
        # Only allow introduction of a registry for a new world or legacy v1..v6 world saves.
        # Reject any unknown/corrupt header and any v7 save without its original marker.
        for p in dst.glob('survivor12-*.sav*'):
            with p.open('rb') as f:raw=f.read(8)
            if len(raw)!=8:raise ValueError('Truncated save '+str(p))
            magic,version=struct.unpack('<II',raw)
            if magic!=0x47313253 or not 1<=version<=6:raise ValueError('Missing original catalog marker for existing save '+str(p))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--game',type=Path,required=True);ap.add_argument('--sd',type=Path,required=True);ap.add_argument('--source',type=Path,default=Path('source'));ap.add_argument('--confirm-build41',action='store_true');a=ap.parse_args()
    if not a.confirm_build41:ap.error('Verify the local installation is Build 41 first.')
    try:
        report=export(a.game);report['build41_user_confirmed']=True
        h,d,m,stats=make(report,a.game)
        dst=a.sd/'3ds/zomboid3ds-dev10-gameplay';marker=dst/'catalog109.sha256'
        if not dst.is_dir():raise ValueError('Existing SD game folder missing')
        check_sd(dst,d)
        source=a.source
        if not (source/'survival.h').is_file():raise ValueError('Expected actual source folder')
        for path,data in ((source/'catalog109_generated.h',h),(source/'catalog109_generated.sha256',d+'\n')):
            if path.exists() and path.read_text(encoding='utf-8')!=data:raise ValueError('Existing local catalog differs: '+str(path))
        for path,data in ((source/'catalog109_generated.h',h),(source/'catalog109_generated.sha256',d+'\n'),(source/'catalog11_generated.h',m),(Path('Build41-items.json'),json.dumps(report,ensure_ascii=False,indent=2)),(Path('Dev11-item-report.json'),json.dumps(dict(stats,metadata_sha256=hashlib.sha256(m.encode()).hexdigest()),indent=2))):atomic(path,data)
        print(json.dumps(stats,indent=2));print('Private metadata ready. SD untouched. Run installer next.')
    except (ValueError,OSError,KeyError) as e:ap.error(str(e))
if __name__=='__main__':main()
