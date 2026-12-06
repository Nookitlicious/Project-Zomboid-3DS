#!/usr/bin/env python3
"""Generate a compact, immutable registry from the user's own Build 41 export."""
import argparse, hashlib, json, math, re
from pathlib import Path
MAX=16384

def number(props,key):
    try:
        x=float(props[key]); return x if math.isfinite(x) else None
    except (KeyError,ValueError,TypeError):return None

def cstr(s):
    # ASCII-only source, preserve UTF-8 bytes without C hex escape ambiguity.
    return '"'+''.join(chr(b) if 32<=b<127 and b not in (34,92) else '\\%03o'%b for b in s.encode('utf-8'))+'"'

def cf(x):return f'{x:.6f}f'
def generate(report):
    if report.get('schema')!=1 or not report.get('build41_user_confirmed') or report.get('parse_errors'):
        raise ValueError('Expected confirmed Build 41 export without unresolved parse errors')
    rows=[]; buckets=[[] for _ in range(6)]; seen=set()
    for entry in sorted(report['items'],key=lambda e:e['key']):
        key=entry['key']; p=entry['properties']; name=entry['display_name'][:100]; typ=entry['type'].lower(); weight=number(p,'Weight'); usable=weight is not None and 0<=weight<=15 and not entry.get('alternates')
        if key in seen:raise ValueError('Duplicate key '+key)
        seen.add(key)
        h=number(p,'HungerChange'); t=number(p,'ThirstChange'); rotten=number(p,'DaysTotallyRotten')
        # Only straightforward shelf-stable foods; no cooking, medicine, alcohol or special callbacks.
        edible=usable and typ=='food' and h is not None and h<0 and (rotten is None or rotten>=1000000) and not any(p.get(k,'').lower()=='true' for k in ('IsCookable','DangerousUncooked','Alcoholic','Poison')) and not any(p.get(k) for k in ('OnEat','OnCooked','ReplaceOnUse','ReplaceOnUseOn','CustomContextMenu')) and not any(p.get(k,'').lower() not in ('','0','false') for k in ('PoisonPower','PoisonDetectionLevel','FoodSicknessChange','StressChange','FatigueChange','PainReduction','EnduranceChange','BoredomChange','UnhappyChange'))
        h=max(-100,min(100,-h)) if edible else 0; t=max(-100,min(100,-(t or 0))) if edible else 0
        idx=len(rows); rows.append((key,name,weight if usable else 0,h,t,int(usable),int(edible),entry.get('icon','')))
        if not usable or weight<=0 or p.get('Obsolete','').lower()=='true' or p.get('Hidden','').lower()=='true':continue
        # Provisional category inference, not an evaluation of original Lua distribution tables.
        cat=p.get('DisplayCategory','').lower(); body=p.get('BodyLocation','')
        # Exclude debug, quest and unclassified items from loot until original distribution is integrated.
        if any(x in key.lower() for x in ('debug','testitem','corpse','movable','admin')):continue
        if typ=='food':bucket=0 if rotten is not None and rotten<1000000 else 3
        elif typ=='clothing' or body:bucket=2
        elif cat in ('firstaid','first aid','medical'):bucket=1
        elif cat in ('tool','tools','weapon','weaponpart','ammo','carpentry','mechanics','farming','fishing','crafting'):bucket=4
        elif cat in ('literature','skillbook','electronics','household','container','bag','junk','material','misc'):bucket=5
        else:continue
        buckets[bucket].append(idx)
    if not 0<len(rows)<=MAX:raise ValueError(f'Registry must contain 1..{MAX} entries, found {len(rows)}')
    digest=hashlib.sha256(json.dumps([rows,buckets],ensure_ascii=False,separators=(',',':')).encode()).digest()
    start=[]; flat=[]
    for bucket in buckets:start.append(len(flat));flat+=bucket
    a=lambda x:','.join(map(str,x)) or '0'
    lines=['/* Generated locally from owned game. Keep private. Do not reorder. */',f'#define CAT109_COUNT {len(rows)}','static const Cat109Item cat109[CAT109_COUNT]={']
    lines+=['{'+','.join([cstr(n),cf(w),cf(h),cf(t),str(u),str(e)])+'},' for _,n,w,h,t,u,e,_ in rows]
    lines+=['};',f'static const unsigned short cat109_bucket[{max(1,len(flat))}]={{{a(flat)}}};',f'static const unsigned short cat109_bucket_start[6]={{{a(start)}}},cat109_bucket_len[6]={{{a([len(b) for b in buckets])}}};',f'static const unsigned char cat109_hash[32]={{{a(digest)}}};']
    return '\n'.join(lines)+'\n',digest.hex(),rows,buckets

def main():
    ap=argparse.ArgumentParser();ap.add_argument('report',type=Path);ap.add_argument('--source',type=Path,required=True);args=ap.parse_args()
    try:
        header,digest,rows,buckets=generate(json.loads(args.report.read_text(encoding='utf-8-sig')))
        if not (args.source/'survival.h').is_file():raise ValueError('Expected actual release source directory')
        h=args.source/'catalog109_generated.h'; marker=args.source/'catalog109_generated.sha256'
        if h.exists() and (not marker.exists() or marker.read_text().strip()!=digest or h.read_text(encoding='utf-8')!=header):raise ValueError('Existing registry differs; never silently renumber saved item IDs')
        for path,data in ((h,header),(marker,digest+'\n')):
            tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(data,encoding='utf-8',newline='\n');tmp.replace(path)
        print(f'{len(rows)} definitions; {sum(r[5] for r in rows)} carryable; {sum(r[6] for r in rows)} simple food uses; {sum(map(len,buckets))} category loot candidates. Exact registry {digest}.')
    except (ValueError,OSError,KeyError) as e:ap.error(str(e))
if __name__=='__main__':main()
