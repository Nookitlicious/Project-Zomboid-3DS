"""Sparse original jacket and medical metadata. No registry mutations."""
import math,re
from build_registry import generate,number,cf
from prepare_dev11 import truth

def make(report):
    _,digest,rows,_=generate(report);entries={e['key']:e for e in report['items']}
    ids={r[0]:i+50 for i,r in enumerate(rows) if r[5]}
    clothes=[];meds=[];wear=[];books=[];guns=[];mags=[]
    slots={"Shirt":0,"Pants":1,"Shoes":2,"Hat":3,"Hands":4,"Sweater":5,"Tshirt":6}
    skills={"Carpentry":3,"Cooking":4,"Farming":5,"FirstAid":2}
    trained={"Carpentry":("Woodwork","Carpentry"),"Cooking":("Cooking",),"Farming":("Farming",),"FirstAid":("Doctor","FirstAid","First Aid")}
    for key,i in ids.items():
        e=entries[key];p=e['properties'];t=e['type'].lower()
        if any(truth(p,k) for k in ('Obsolete','Hidden','OnCreate','OnUse','OnEat')):continue
        if t=='clothing' and p.get('BodyLocation') in ('Jacket','JacketSuit','Jacket_Bulky') and p.get('BloodLocation','').split(';')[0] in ('Jacket','JacketLong'):
            vals=[number(p,k) or 0 for k in ('BiteDefense','ScratchDefense','Insulation','WaterResistance')];cond=number(p,'ConditionMax') or 10
            if all(0<=x<=100 for x in vals[:2]) and all(0<=x<=1 for x in vals[2:]) and 1<=cond<=1000 and cond==int(cond):clothes.append((i,*vals,int(cond)))
        if t=='clothing' and p.get('BodyLocation') in slots:
            vals=[number(p,k) or 0 for k in ('BiteDefense','ScratchDefense','Insulation','WaterResistance')];cond=number(p,'ConditionMax') or 10
            if all(0<=x<=100 for x in vals[:2]) and all(0<=x<=1 for x in vals[2:]) and 1<=cond<=1000 and cond==int(cond):wear.append((i,slots[p['BodyLocation']],*vals,int(cond)))
        m=re.fullmatch(r'Base\.Book(Carpentry|Cooking|Farming|FirstAid)([1-5])',key)
        if m and t=='literature':
            topic,tier=m[1],int(m[2]);pages=number(p,'NumberOfPages');level=number(p,'LvlSkillTrained');levels=number(p,'NumLevelsTrained')
            if pages is not None and 1<=pages<=1000 and p.get('SkillTrained') in trained[topic] and level==tier*2-1 and levels==2:books.append((i,skills[topic],tier,int(pages)))
        if t=='weapon' and truth(p,'Ranged') and not any(truth(p,k) for k in ('Projectile','PhysicsObject','UseDelta','OtherHandRequire','OtherHandUse','ReplaceOnUse')):
            ammo=p.get('AmmoType','');ammo=ammo if '.' in ammo else key.rsplit('.',1)[0]+'.'+ammo
            cap=number(p,'MaxAmmo') or number(p,'ClipSize');lo=number(p,'MinDamage');hi=number(p,'MaxDamage');reach=number(p,'MaxRange');condition=number(p,'ConditionMax');chance=number(p,'ConditionLowerChanceOneIn')
            if ammo!=key and ammo in ids and entries[ammo]['type'].lower()=='normal' and not any(truth(entries[ammo]['properties'],k) for k in ('UseDelta','OnUse','OnCreate')) and None not in (cap,lo,hi,reach,condition,chance) and 1<=cap<=32 and cap==int(cap) and 0<lo<=hi<=10 and 1<=reach<=30 and 1<=condition<=1000 and condition==int(condition) and 1<=chance<=10000 and chance==int(chance):
                mag=p.get('MagazineType','')
                if mag and mag.lower() not in ('none','nil','false'):
                    mag=mag if '.' in mag else key.rsplit('.',1)[0]+'.'+mag
                    if mag not in ids or mag==key or mag==ammo:continue
                    me=entries[mag];mp=me['properties'];mc=number(mp,'MaxAmmo') or number(mp,'ClipSize');ma=mp.get('AmmoType','');ma=ma if '.' in ma else mag.rsplit('.',1)[0]+'.'+ma if ma else ammo
                    if me['type'].lower()!='normal' or any(truth(mp,k) for k in ('Obsolete','Hidden','OnCreate','OnUse','UseDelta')) or mc is None or mc!=int(mc) or not 1<=mc<=32 or ma!=ammo:continue
                    if any(x[1]==ids[mag] and (x[2]!=ids[ammo] or x[3]!=int(mc)) for x in mags):continue
                    cap=min(cap,mc);mags.append((i,ids[mag],ids[ammo],int(mc)))
                guns.append((i,ids[ammo],int(cap),lo,hi,reach,int(condition),int(chance)))
        mode={'Base.Pills':1,'Base.Disinfectant':2,'Base.AlcoholWipes':2,'Base.Splint':3}.get(key)
        if not mode or t not in ('normal','drainable') or truth(p,'ReplaceOnUseOn'):continue
        uses=1
        if t=='drainable':
            delta=number(p,'UseDelta')
            if delta is None or not 0<delta<=1:continue
            uses=math.ceil(1/delta-1e-6)
            if not 1<=uses<=100:continue
        elif truth(p,'UseDelta'):continue
        replace=p.get('ReplaceOnDeplete') or p.get('ReplaceOnUse') or ''
        result=65535
        if replace:
            target=replace if '.' in replace else key.rsplit('.',1)[0]+'.'+replace
            if target not in ids or ids[target]==i or entries[target]['type'].lower()!='normal':continue
            result=ids[target]
        meds.append((i,result,uses,mode))
    text='/* Private original Build 41 equipment metadata. */\n#define CAT12_COUNT %d\n#define CAT12_CLOTH_N %d\n#define CAT12_MED_N %d\nstatic const unsigned char cat12_hash[32]={%s};\n'%(len(rows),len(clothes),len(meds),','.join(map(str,bytes.fromhex(digest))))
    text+='static const Cat12Clothing cat12_clothes[CAT12_CLOTH_N?CAT12_CLOTH_N:1]={%s};\n'%(','.join('{%d,%s,%s,%s,%s,%d}'%(i,cf(b),cf(s),cf(ins),cf(w),c) for i,b,s,ins,w,c in clothes) or '{0}')
    text+='static const Cat12Medical cat12_meds[CAT12_MED_N?CAT12_MED_N:1]={%s};\n'%(','.join('{%d,%d,%d,%d}'%v for v in meds) or '{0}')
    text+='\n#define CAT12_WEAR_N %d\n#define CAT12_BOOK_N %d\n'%(len(wear),len(books))
    text+='static const Cat12Wear cat12_wear[CAT12_WEAR_N?CAT12_WEAR_N:1]={%s};\n'%(','.join('{%d,%d,%s,%s,%s,%s,%d}'%(i,slot,cf(b),cf(s),cf(ins),cf(w),c) for i,slot,b,s,ins,w,c in wear) or '{0}')
    text+='static const Cat12Book cat12_books[CAT12_BOOK_N?CAT12_BOOK_N:1]={%s};\n'%(','.join('{%d,%d,%d,%d}'%v for v in books) or '{0}')
    text+='\n#define CAT12_GUN_N %d\n'%len(guns)
    text+='static const Cat12Gun cat12_guns[CAT12_GUN_N?CAT12_GUN_N:1]={%s};\n'%(','.join('{%d,%d,%d,%s,%s,%s,%d,%d}'%(i,a,n,cf(lo),cf(hi),cf(r),c,ch) for i,a,n,lo,hi,r,c,ch in guns) or '{0}')
    text+='\n#define CAT12_MAG_N %d\n'%len(mags)
    text+='static const Cat12Mag cat12_mags[CAT12_MAG_N?CAT12_MAG_N:1]={%s};\n'%(','.join('{%d,%d,%d,%d}'%v for v in mags) or '{0}')
    stats=dict(imported_internal_magazine_firearms=len(guns)-len(mags),imported_jackets=len(clothes),imported_medical_items=len(meds),imported_wearables=len(wear),imported_skill_books=len(books))
    if mags:stats['imported_detachable_magazine_firearms']=len(mags)
    return text,stats
