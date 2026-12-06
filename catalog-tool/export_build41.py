#!/usr/bin/env python3
"""Local, read-only Project Zomboid item-definition catalog export.
No game scripts, icons or maps are installed or modified. Output is a private JSON report.
"""
import argparse, collections, hashlib, json, os, re, sys
from pathlib import Path

# Keep quoted strings intact, and discard line/block comments outside strings.
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|/\*[\s\S]*?\*/|//[^\r\n]*|\{|\}|,|=|[^\s{},=\"]+')
IDENT = re.compile(r'^[A-Za-z0-9_.-]+$')

def tokens(text):
    for m in TOKEN.finditer(text):
        t=m.group()
        if not t.startswith(('//','/*')): yield t

def block(ts, start):
    if ts[start] != '{': raise ValueError('expected block')
    depth=1
    for i in range(start+1,len(ts)):
        if ts[i]=='{': depth+=1
        elif ts[i]=='}':
            depth-=1
            if not depth:return ts[start+1:i],i+1
    raise ValueError('unclosed block')

def scalar_properties(ts):
    result={}; field=[]; depth=0
    for t in [*ts, ',']:
        if t=='{': depth+=1
        elif t=='}': depth-=1
        if t==',' and depth==0:
            if len(field)>=3 and field[1]=='=' and IDENT.fullmatch(field[0]):
                value=' '.join(field[2:]).strip()
                if value.startswith('"') and value.endswith('"'):value=value[1:-1]
                result[field[0]]=value
            field=[]
        else: field.append(t)
    return result

def parse_items(text):
    ts=list(tokens(text)); i=0
    while i<len(ts):
        if i+2<len(ts) and ts[i]=='module' and IDENT.fullmatch(ts[i+1]) and ts[i+2]=='{':
            module=ts[i+1]; body,i=block(ts,i+2); j=0
            while j<len(body):
                if j+2<len(body) and body[j]=='item' and IDENT.fullmatch(body[j+1]) and body[j+2]=='{':
                    name=body[j+1]; fields,j=block(body,j+2); yield module+'.'+name,scalar_properties(fields)
                elif body[j]=='{': _,j=block(body,j)
                else:j+=1
        else:i+=1

def locate_install():
    roots=[]
    for var in ('ProgramFiles(x86)','ProgramFiles'):
        if os.environ.get(var):roots.append(Path(os.environ[var])/'Steam')
    for steam in roots:
        yield steam/'steamapps'/'common'/'ProjectZomboid'
        f=steam/'steamapps'/'libraryfolders.vdf'
        if f.is_file():
            for path in re.findall(r'"path"\s*"([^"\n]+)"',f.read_text(encoding='utf-8',errors='replace')):
                yield Path(path.replace('\\\\','\\'))/'steamapps'/'common'/'ProjectZomboid'

def export(root):
    scripts=root/'media'/'scripts'
    if not scripts.is_dir():raise ValueError(f'No media/scripts directory: {root}')
    definitions={}; duplicate=[]; errors=[]; sources=[]
    files=sorted(scripts.rglob('*.txt'),key=lambda p:p.relative_to(scripts).as_posix().casefold())
    for p in files:
        rel=p.relative_to(scripts).as_posix(); raw=p.read_bytes()
        try:
            try: decoded=raw.decode('utf-8-sig')
            except UnicodeDecodeError:decoded=raw.decode('cp1252')
            found=list(parse_items(decoded))
        except (UnicodeError,ValueError) as e:errors.append({'source':rel,'error':str(e)});continue
        sources.append({'source':rel,'sha256':hashlib.sha256(raw).hexdigest(),'items':len(found)})
        for key,fields in found:
            if key in definitions:
                duplicate.append({'key':key,'source':rel,'previous_source':definitions[key]['source']})
                # Do not silently claim engine load order or override semantics.
                definitions[key]['alternates'].append({'source':rel,'properties':fields});continue
            definitions[key]={'source':rel,'properties':fields,'alternates':[]}
    if not definitions:raise ValueError('No item definitions found')
    icons=collections.defaultdict(list)
    for p in sorted((root/'media'/'textures').rglob('Item_*.png')):
        icons[p.stem[5:].casefold()].append(p.relative_to(root).as_posix())
    counts=collections.Counter(); items=[]
    for key,entry in sorted(definitions.items()):
        fields=entry['properties']; kind=fields.get('Type','Unspecified'); counts[kind]+=1
        icon=fields.get('Icon',''); items.append({'key':key,'type':kind,'display_name':fields.get('DisplayName',key.split('.',1)[-1]),'icon':icon,'loose_icon_candidates':icons.get(icon.casefold(),[]),**entry})
    # Distribution files are inventoried, not executed. Lua evaluation needs separate integration.
    lua=root/'media'/'lua'; distribution=[]
    if lua.is_dir():
        for p in sorted(lua.rglob('*.lua')):
            if 'distribution' in p.name.casefold() or p.name.casefold()=='vehicleitems.lua':
                distribution.append({'source':p.relative_to(root).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    return {'schema':1,'source_tree':'media/scripts (base installation only; no workshop mods)','build_version_verified':False,'item_count':len(items),'types':dict(sorted(counts.items())),'duplicate_definitions':duplicate,'parse_errors':errors,'script_files':sources,'loot_distribution_files':distribution,'items':items,'limitations':['Catalog keys are original module.item names, not yet game save IDs.','Item definitions are static; runtime Lua-generated items are not evaluated.','Duplicate definitions are retained as alternatives; override order is not inferred.','Packed textures are not extracted; loose icon candidates only.','Loot files are indexed, not evaluated.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,help='Path to the actual Build 41 installation');p.add_argument('--output',type=Path,required=True);p.add_argument('--confirm-build41',action='store_true',help='Confirm the chosen local installation is Build 41 (branch cannot be inferred reliably)');a=p.parse_args()
    if not a.confirm_build41:p.error('Verify Steam is running Build 41, then use --confirm-build41.')
    candidates=[a.game] if a.game else [r for r in locate_install() if (r/'media'/'scripts').is_dir()]
    candidates=list(dict.fromkeys(candidates))
    if len(candidates)!=1:p.error('Exactly one installation required; use --game with its full path.')
    root=candidates[0].resolve(); out=a.output.resolve()
    if out==root or root in out.parents:p.error('Output must be outside the game installation.')
    try:
        report=export(root);report['build41_user_confirmed']=True
        out.parent.mkdir(parents=True,exist_ok=True);temp=out.with_name(out.name+'.tmp')
        temp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(out)
    except (OSError,ValueError) as e:p.error(str(e))
    print(f"Exported {report['item_count']} unique item keys from {len(report['script_files'])} files; {len(report['duplicate_definitions'])} duplicate definitions; {len(report['parse_errors'])} parse errors.")
    print('Report:',out)
    return 2 if report['parse_errors'] else 0
if __name__=='__main__':sys.exit(main())
