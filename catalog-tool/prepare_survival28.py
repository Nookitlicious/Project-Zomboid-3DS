#!/usr/bin/env python3
"""Bind additional survival actions to original local item keys; no registry renumbering."""
import argparse,csv,hashlib,json,sys,datetime,shutil
from pathlib import Path
from prepare_dev12 import registry
from prepare_items27 import verify27
from build_registry import generate
from prepare_dev11 import atomic
HEADER=Path('source/catalog28_generated.h'); REPORT=Path('Dev28-survival-report.json')
ROLES=[('Base.Garbagebag','Base.GarbageBag'),('Base.FishingRod','Base.CraftedFishingRod'),('Base.Worm','Base.Cricket','Base.Grasshopper','Base.Cockroach'),('Base.Generator',),('Base.GasCan','Base.PetrolCan'),('Base.EmptyPetrolCan',)]
CROPS={'Cabbage':'Cabbage','Carrot':'Carrots','Broccoli':'Broccoli','Potato':'Potato','Tomato':'Tomato','Strawberry':'Strawberry','RedRadish':'RedRadish'}
FORAGE=('Base.WildGarlic','Base.Violets','Base.BerryBlack','Base.BerryBlue','Base.BerryGeneric1','Base.BerryGeneric2','Base.BerryGeneric3','Base.BerryGeneric4','Base.GrapeLeaves','Base.Stone','Base.TreeBranch','Base.Twigs','Base.Worm','Base.Cricket','Base.Grasshopper')
FISH=('Base.Bass','Base.Catfish','Base.Crappie','Base.Perch','Base.Pike','Base.Trout','Base.Panfish')
def build(report,allowed):
    _,digest,rows,_=generate(report); ids={r[0]:i+50 for i,r in enumerate(rows) if r[5] and r[0] in allowed}; keys={e['key']:e for e in report['items']}
    def pick(options):return next((ids[k] for k in options if k in ids),-1)
    roles=[pick(k) for k in ROLES]; crops=[];cropkeys=[]
    for seed,result in CROPS.items():
        a=pick(('farming.'+seed+'Seed','Base.'+seed+'Seed'));b=pick(('Base.'+result,'farming.'+result,'Base.'+seed,'farming.'+seed))
        if a>=0 and b>=0:crops.append((a,b));cropkeys.append(seed)
    forage=[ids[k] for k in FORAGE if k in ids];fish=[ids[k] for k in FISH if k in ids];arr=lambda vals:','.join(map(str,vals)) or '0'
    h='\n'.join(['/* Generated from exact local Build41 registry. */',f'#define CAT28_COUNT {len(rows)}',f'#define CAT28_CROPS {len(crops)}',f'#define CAT28_FORAGE {len(forage)}',f'#define CAT28_FISH {len(fish)}',f'static const unsigned char cat28_hash[32]={{{arr(bytes.fromhex(digest))}}};',f'static const int cat28_roles[C28_ROLE_COUNT]={{{arr(roles)}}};',f'static const Cat28Crop cat28_crops[{max(1,len(crops))}]={{{",".join("{%d,%d}"%x for x in crops) or "{0}"}}};',f'static const uint16_t cat28_forage[{max(1,len(forage))}]={{{arr(forage)}}},cat28_fish[{max(1,len(fish))}]={{{arr(fish)}}};',''])
    reverse={v:k for k,v in ids.items()};stats={'schema':1,'registry_sha256':digest,'roles':{str(i):reverse.get(v) for i,v in enumerate(roles)},'crops':cropkeys,'forage_items':[reverse[i] for i in forage],'fish_items':[reverse[i] for i in fish],'generator_available':all(roles[i]>=0 for i in (3,4,5)),'note':'Generator placement requires an eligible portable generator; heavy/non-carryable original generators are not silently changed. Fishing requires an original mapped unsafe outdoor water source. Crop art remains generic.'};return h,stats
def inputs():
    verify27();r,d=registry();allowed={x['original_key'] for x in csv.DictReader(Path('Dev27-item-coverage.csv').open(encoding='utf-8')) if not x['exclusion']};return build(r,allowed)
def verify():
    h,r=inputs();r['header_sha256']=hashlib.sha256(h.encode()).hexdigest();assert HEADER.read_text()==h and json.loads(REPORT.read_text())==r,'Survival metadata differs; run prepare_survival28.py';print('PASS: original survival metadata verified')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true');a=p.parse_args()
    try:
        if a.verify:verify();return
        h,r=inputs();r['header_sha256']=hashlib.sha256(h.encode()).hexdigest();backup=Path('backup-survival28-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir()
        for f in (HEADER,REPORT):
            if f.exists():shutil.copy2(f,backup/f.name)
        atomic(HEADER,h);atomic(REPORT,json.dumps(r,indent=2)+'\n');verify();print(json.dumps(r,indent=2))
    except (OSError,ValueError,KeyError,AssertionError) as e:sys.exit('FAIL: '+str(e))
if __name__=='__main__':main()
