"""Build 41 item coverage and non-vehicle loot. Static Lua data only; no Lua execution.
All IDs remain those of the pre-existing registry. Broad furniture mapping is a
port approximation; fallback items are deliberately rare, not vanilla weights.
"""
import collections, csv, hashlib, io, json, math, re
from pathlib import Path
from build_registry import generate, number
from loot11 import lex, brace, field_items, LOOKUP

# Exact families of B41 vehicle-only parts. Multipurpose fuel/tools are retained.
MULTI={'GasCan','EmptyPetrolCan','PetrolCan','Battery','Wrench','LugWrench','Jack','TirePump','Screwdriver','Hammer','BlowTorch','PropaneTank','DuctTape','MetalPipe','MetalBar','SheetMetal','SmallSheetMetal','CarBatteryCharger'}
VEHICLE=re.compile(r'(?i)^(?:(?:old|normal|modern|small|big|heavy|sport|standard|performance|runflat|economy|premium)*?(?:tire|brake|suspension|muffler|carmuffler|gastank|carbattery|carseat|seat|windshield|rearwindshield|frontdoor|reardoor|trunkdoor|enginedoor|frontwindow|rearwindow|carwindow|trunk|glovebox|hood|engine|heater|dashboard|lightbar|headlight|taillight)(?:[1-3]|small|medium|large|old|normal|modern)+|engineparts|carbattery[1-3]?|carseat[1-3]?|carkey|carjack|vehiclekey|carpart.*|vehiclepart.*|car(?:hood|door|trunk|wheel|window|tire|engine|brake|suspension|muffler).*|windshield[1-3]?|rearwindshield[1-3]?)$')
ALIASES={'PLANK':('Base.Plank',),'NAILS':('Base.Nails',),'CLOTH':('Base.RippedSheets',),'SHEET':('Base.Sheet',),'SEEDS':('farming.CabbageSeed','Base.CabbageSeed')}
def truth(p,k):return str(p.get(k,'')).strip().lower() not in ('','false','none','nil','0','0.0')
def exclusion(e,row):
    p=e['properties'];key=e['key'];name=key.rsplit('.',1)[-1];cat=re.sub(r'[^a-z]','',p.get('DisplayCategory','').lower())
    if not row[5]:return 'registry_not_carryable'
    if any(truth(p,k) for k in ('Obsolete','Hidden')) or re.search(r'(?i)^(?:debug|testitem|admin|corpse|movable|moveable|zombiebody|invisible)',name) or e['type'].lower() in ('moveable','movable'):return 'hidden_or_internal'
    if name not in MULTI and (cat in ('vehiclemaintenance','vehicleparts','vehiclepart','carparts','carpart','vehicle') or VEHICLE.fullmatch(name)):return 'vehicle_exclusive'
    return ''

def category(name,e):
    # Pool names carry more context than display categories. World12 exposes six classes.
    n=re.sub(r'[^a-z]','',name.lower());p=e['properties'];t=e['type'].lower();c=p.get('DisplayCategory','').lower()
    if name.rsplit("/",1)[-1] in LOOKUP:return LOOKUP[name.rsplit("/",1)[-1]]
    if any(x in n for x in ('fridge','freezer','refrigerat')):return 0
    if any(x in n for x in ('medical','pharmac','firstaid','bathroom','clinic','hospital')):return 1
    if any(x in n for x in ('wardrobe','dresser','clothing','clothes','lockerroom','shoestore')):return 2
    if any(x in n for x in ('kitchen','cupboard','pantry','restaurant','bakery','cannedfood')):return 3
    if any(x in n for x in ('gunstore','gunshop','armory','police','military','hunting','garage','tool','carpentry','metalwork','farming','garden','fishing','mechanic','warehouse','crate','hardware','construction')):return 4
    if t=='food':
        r=number(p,'DaysTotallyRotten');return 0 if r is not None and 0<r<1000000 else 3
    if t=='clothing' or p.get('BodyLocation'):return 2
    if any(x in c for x in ('medical','firstaid','first aid')):return 1
    if t in ('weapon','weaponpart') or any(x in c for x in ('tool','ammo','weapon','craft','carpentry','farm','fish','metalwork','material','mechanic')):return 4
    return 5

def tables(ts, context='', depth=0):
    """Yield literal items/junk tables, without interpreting procedural Lua code."""
    if depth>24:return
    i=0
    while i<len(ts):
        k=i; name=ts[i]; i+=1
        if name=='[' and i+1<len(ts) and ts[i+1]==']':name=ts[i].strip('\"\'');i+=2
        if i+1<len(ts) and ts[i]=='=' and ts[i+1]=='{':
            body,i=brace(ts,i+1)
            # Each direct list handled once; junk inherits parent context.
            if name=='items':
                values=field_items(['items','=','{',*body,'}'])
                if values is not None:yield context,values
            elif name=='junk':yield from tables(body,context,depth+1)
            elif name not in ('procList','procedural'):yield from tables(body,('/'.join(filter(None,(context,name)))) if name not in ('list','Distributions','SuburbsDistributions') else context,depth+1)
        elif name=='{':
            body,i=brace(ts,k);yield from tables(body,context,depth+1)

def distribution_lists(game):
    files=[]
    for name in ('ProceduralDistributions.lua','Distributions.lua','SuburbsDistributions.lua'):
        files.extend((game/'media/lua').rglob(name))
    for p in sorted(set(files)):
        ts=lex(p.read_text(encoding='utf-8-sig',errors='strict'))
        # Walk named tables, including separate ProceduralDistributions.list.Name assignments.
        yield from tables(ts)

def array_rows(text,name):
    m=re.search(r'\b'+re.escape(name)+r'\s*\[[^\]]+\]\s*=\s*\{(.*?)\};',text,re.S)
    if not m:return []
    return re.findall(r'\{([^{}]*)\}',m.group(1))
def first_ids(text,name):
    return {int(v.split(',')[0]) for v in array_rows(text,name) if ',' in v and v.split(',')[0].isdigit() and int(v.split(',')[0])>=50}
def make(report,game,metadata):
    _,digest,rows,_=generate(report); entries={e['key']:e for e in report['items']};ids={r[0]:i+50 for i,r in enumerate(rows)}
    excluded={i+50:exclusion(entries[r[0]],r) for i,r in enumerate(rows)}
    flags=[int(not excluded[i+50]) for i in range(len(rows))]
    pools=[collections.Counter() for _ in range(6)];rare=[[] for _ in range(6)]; lists=set(); missing=set(); original=set(); rejected=collections.Counter()
    for name,values in distribution_lists(game):
        lists.add(name or '(unnamed)')
        for key,w in values:
            key=key if '.' in key else 'Base.'+key
            if key not in ids:missing.add(key);continue
            k=ids[key]
            if excluded[k]:rejected[excluded[k]]+=1;continue
            pools[category(name,entries[key])][k]+=max(1,round(w*1000));original.add(k)
    # Use all eligible registry items, but only one roll in 12 samples this custom fallback.
    # Don't swamp original distribution weights or spawn vehicle-exclusive parts.
    for key,k in ids.items():
        if not excluded[k] and k not in original:rare[category('',entries[key])].append(k)
    flat=[];starts=[];lengths=[]
    for pool in pools:
        starts.append(len(flat));lengths.append(len(pool));total=0
        # Scale down uniformly if needed, retaining all positive entries.
        scale=max(1,math.ceil(sum(pool.values())/0x7fff0000))
        for k,w in sorted(pool.items()):
            total+=max(1,w//scale);flat.append((k,total))
        if total>0xffffffff:raise ValueError('Loot pool overflow')
    rf=[];rs=[];rl=[]
    for pool in rare:rs.append(len(rf));rl.append(len(pool));rf.extend(sorted(pool))
    aliases=[]
    for role,keys in ALIASES.items():
        for key in keys:
            k=ids.get(key,-1)
            if k>=50 and not excluded[k] and entries[key]['type'].lower()=='normal' and not any(truth(entries[key]['properties'],p) for p in ('OnCreate','OnUse','UseDelta')):aliases.append((role,k))
    a=lambda x:','.join(map(str,x)) or '0'
    text='/* Generated locally from Build 41. Stable registry, no game assets distributed. */\n'
    text+=f'#define CAT27_COUNT {len(rows)}\nstatic const unsigned char cat27_hash[32]={{{a(bytes.fromhex(digest))}}};\nstatic const unsigned char cat27_allowed[CAT27_COUNT]={{{a(flags)}}};\n'
    text+=f'static const Cat11Loot cat27_loot[{max(1,len(flat))}]={{{",".join("{%d,%du}"%v for v in flat) or "{0,0}"}}};\nstatic const uint32_t cat27_start[6]={{{a(starts)}}},cat27_len[6]={{{a(lengths)}}};\n'
    text+=f'static const uint16_t cat27_rare[{max(1,len(rf))}]={{{a(rf)}}};\nstatic const uint32_t cat27_rare_start[6]={{{a(rs)}}},cat27_rare_len[6]={{{a(rl)}}};\n'
    text+=f'#define CAT27_ALIAS_N {len(aliases)}\nstatic const Cat27Alias cat27_aliases[CAT27_ALIAS_N?CAT27_ALIAS_N:1]={{{",".join("{%s,%d}"%v for v in aliases) or "{0,0}"}}};\n'
    # Coverage is evidence of handlers, not an assertion of complete vanilla mechanics.
    act=collections.defaultdict(set)
    for i,r in enumerate(rows):
        if r[6]:act[i+50].add('eat')
    for i,v in enumerate(array_rows(metadata['base'],'cat11_foods')):
        if v.startswith('1,'):act[i+50].add('eat')
    for label,which,arr in [('cook','actions','cat111_cooks'),('cook_and_eat','actions','cat111_inplaces'),('drink','actions','cat111_drinks'),('bandage','actions','cat111_med'),('melee','actions','cat111_melees'),('backpack','packs','cat112_packs'),('jacket','equipment','cat12_clothes'),('wear','equipment','cat12_wear'),('medical','equipment','cat12_meds'),('read','equipment','cat12_books'),('firearm','equipment','cat12_guns')]:
        for k in first_ids(metadata[which],arr):act[k].add(label)
    # Medical IDs are a flat scalar array, not structs.
    m=re.search(r'cat111_med\[[^\]]+\]\s*=\s*\{([^}]*)\}',metadata['actions'])
    if m:
        for k in re.findall(r'\d+',m[1]):
            if int(k)>=50:act[int(k)].add('bandage')
    for v in array_rows(metadata['actions'],'cat111_waters'):
        parts=v.split(',')
        if len(parts)>=3 and int(parts[0])>=50:
            act[int(parts[0])].add('drink_refill');act[int(parts[1])].add('refill')
    for role,k in aliases:act[k].add('native_material_'+role.lower())
    for v in re.finditer(r'\{"(?:\\.|[^"\\])*",(\d+),\d+,[^,]+,\d+,\{([^}]+)\},\{([^}]+)\},(\d+),',metadata['base']):
        k=int(v[1]);act[k].add('recipe_output')
        for j,(kind,num) in enumerate(zip(v[2].split(','),v[3].split(','))):
            if int(num):act[int(kind)].add('recipe_tool' if int(v[4])&(1<<j) else 'recipe_ingredient')
    for k in re.findall(r'cat11_tools\[5\]=\{([^}]+)\}',metadata['base']):
        for v in k.split(','):
            if int(v)>=50:act[int(v)].add('native_tool')
    for v in array_rows(metadata['equipment'],'cat12_mags'):
        p=v.split(',')
        if len(p)>=4 and int(p[0])>=50:act[int(p[0])].add('detachable_magazine_firearm');act[int(p[1])].add('magazine_loading_and_ejection')
    for v in array_rows(metadata['equipment'],'cat12_guns'):
        p=v.split(',')
        if len(p)>=2 and int(p[0])>=50:act[int(p[1])].add('matching_ammunition')
    out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(['id','original_key','name','type','icon','loot_source','implemented_handlers','exclusion','coverage'])
    counts=collections.Counter();unhandled=[]
    for i,r in enumerate(rows):
        k=i+50;key=r[0];why=excluded[k];handlers=sorted(act[k]);loot='excluded' if why else 'original_literal_distribution' if k in original else 'rare_port_fallback';status='excluded' if why else 'handler_present' if handlers else 'collectible_only';counts[status]+=1
        if not why and not handlers:unhandled.append(key)
        writer.writerow([k,key,r[1],entries[key]['type'],r[7],loot,';'.join(handlers),why,status])
    stats={'schema':1,'registry_sha256':digest,'definitions':len(rows),'eligible_nonvehicle':sum(flags),'original_distribution_items':len(original),'rare_fallback_items':len(rf),'original_pool_counts':lengths,'rare_pool_counts':rl,'literal_list_contexts':sorted(lists),'excluded_counts':dict(collections.Counter(v for v in excluded.values() if v)),'vehicle_excluded_keys':[rows[k-50][0] for k,v in excluded.items() if v=='vehicle_exclusive'],'missing_distribution_keys':sorted(missing),'coverage':dict(counts),'collectible_only_keys':unhandled,'native_material_aliases':aliases,'note':'Handler present means at least one supported action/recipe; not full Build 41 semantics. Generic furniture mapping; rare fallback is port-specific. Vehicle detection uses categories and explicit families.'}
    return text,out.getvalue(),stats
