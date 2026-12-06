"""Read static vanilla procedural item/weight lists; never execute Lua.
Only named, directly assigned literal lists are mapped to existing container types.
This is not a room-distribution evaluator: rolls, junk, procedural chances and
zone-specific selection remain outside the supported subset.
"""
import re, math, collections
from pathlib import Path
TOKEN=re.compile(r'--\[\[.*?\]\]|--[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_][A-Za-z_0-9]*|[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|[^\s]',re.S)
# Existing World12 metadata has six generic container classes, not room IDs.
# Exact named pool allowlist avoids guessing from arbitrary substrings.
POOLS=(('KitchenFridge','FridgeGeneric','FridgeOther','KitchenFridgeNoMeat','KitchenFridgeMeat','KitchenFridgeSnacks','KitchenFridgeBeer','KitchenFridgeSoda','KitchenFreezer','FreezerGeneric'),('BathroomCabinet','BathroomCabinetNoMeds','MedicalClinicDrugs','MedicalClinicSupplies','MedicalStorageDrugs','MedicalStorageTools','BathroomCounter','BathroomShelf'),('WardrobeMan','WardrobeWoman','WardrobeRedneck','WardrobeChild','DresserGeneric','DresserMan','DresserWoman','DresserChild','WardrobeGeneric','WardrobeClassy','WardrobeCollege'),('KitchenDryFood','KitchenBreakfast','KitchenBottles','KitchenCannedFood','KitchenDishes','KitchenPots','KitchenRandom','KitchenFood','KitchenBaking','KitchenCanning','KitchenButcher','KitchenCleaning','KitchenUtensils'),('GarageTools','GarageMechanics','CrateTools','CrateCarpentry','CrateFarming','ToolStoreTools','GardenStoreTools','CrateMechanics','CrateMetalwork','CrateFishing','FishingStoreGear','FishingStoreTools','ToolStoreMisc','GarageMetalwork'),('StoreShelfSnacks','StoreShelfDrinks','GroceryBag','GroceryDryFood','BookstoreBooks','ShelfGeneric','LivingRoomShelf','LibraryBooks','LivingRoomSideTable','OfficeDesk','OfficeShelf','StoreShelfCandy','StoreShelfCannedFood','StoreShelfDryFood','StoreShelfMechanics'))
LOOKUP={name:i for i,names in enumerate(POOLS) for name in names}
def lex(text):return [m.group() for m in TOKEN.finditer(text) if not m.group().startswith('--')]
def brace(ts,i):
    if ts[i]!='{':raise ValueError('Expected Lua table')
    d=1
    for j in range(i+1,len(ts)):
        if ts[j]=='{':d+=1
        elif ts[j]=='}':
            d-=1
            if not d:return ts[i+1:j],j+1
    raise ValueError('Unclosed Lua table')
def field_items(body):
    # Only an immediate literal field, not nested junk or callbacks.
    i=0
    while i+2<len(body):
        if body[i]=='items' and body[i+1]=='=' and body[i+2]=='{':
            values,_=brace(body,i+2);out=[];i=0
            while i<len(values):
                if i+2>=len(values) or not re.fullmatch(r'["\'][A-Za-z0-9_.-]+["\']',values[i]) or values[i+1]!=',':return None
                name=values[i][1:-1];w=values[i+2]
                try:w=float(w)
                except ValueError:return None
                if not math.isfinite(w) or not 0<=w<=100000:return None
                if w>0:out.append((name,w))
                i+=3
                if i<len(values):
                    if values[i]!=',':return None
                    i+=1
            return out
        if body[i]=='{':_,i=brace(body,i)
        else:i+=1
    return None

def extract(game,ids,entries):
    pools=[collections.Counter() for _ in POOLS];accepted=set();unmatched=set()
    files=sorted((game/'media/lua').rglob('ProceduralDistributions.lua'))
    def add(name,body):
        if name not in LOOKUP or name in accepted:return
        values=field_items(body)
        if values is None:return
        accepted.add(name);dest=pools[LOOKUP[name]]
        for key,w in values:
            key=key if '.' in key else 'Base.'+key
            if key not in ids:unmatched.add(key);continue
            idx,usable=ids[key];e=entries[key];props=e['properties']
            if not usable or any(str(props.get(k,'')).lower()=='true' for k in ('Obsolete','Hidden')) or any(x in key.lower() for x in ('debug','testitem','corpse','admin','movable')):continue
            dest[idx]+=max(1,round(w*1000))
    def table(body):
        # Immediate literal list entries only. Do not recurse into junk/rooms/callbacks.
        i=0
        while i<len(body):
            k=i;name=body[k];k+=1
            if name=='[' and k+1<len(body) and body[k+1]==']':name=body[k].strip('\"\'');k+=2
            if body[k:k+2]==['=','{']:
                val,i=brace(body,k+1);add(name,val)
            elif i<len(body) and body[i]=='{':_,i=brace(body,i)
            else:i+=1
    for p in files:
        ts=lex(p.read_text(encoding='utf-8-sig',errors='strict'));i=0
        while i<len(ts):
            if ts[i:i+3]==['ProceduralDistributions','.','list']:
                k=i+3;name=None
                if ts[k:k+2]==['=','{']:
                    body,i=brace(ts,k+1);table(body);continue
                if ts[k:k+1]==['.'] and k+1<len(ts):name=ts[k+1];k+=2
                elif ts[k:k+1]==['['] and k+2<len(ts) and ts[k+2]==']':name=ts[k+1].strip('\"\'');k+=3
                if name and ts[k:k+2]==['=','{']:
                    body,i=brace(ts,k+1);add(name,body);continue
            i+=1
    result=[]
    for pool in pools:
        total=0;out=[]
        for k,w in sorted(pool.items()):
            total+=w
            if total>0xffffffff:raise ValueError('Loot weight exceeds runtime bound')
            out.append((k,total))
        result.append(out)
    return result,sorted(accepted),sorted(unmatched)
