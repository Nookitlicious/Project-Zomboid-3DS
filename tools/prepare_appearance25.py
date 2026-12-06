#!/usr/bin/env python3
"""Render only new appearance profiles, preserve the original atlas, verify all pages.
No third-party packages needed for --verify. All art comes from the owner's B41 copy."""
import argparse, hashlib, json, os, re, shutil, struct, sys, tempfile
from pathlib import Path
from pack_actors12 import pack, verify
ROOT=Path(__file__).resolve().parent.parent
PAGE=131072+4
HDR=struct.Struct('<8sII'); ROW=struct.Struct('<5BH2B')

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def options(path):
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    if data.get('schema')!=1 or len(data.get('styles',[]))!=2:raise ValueError('Expected two custom styles')
    for style in data['styles']:
        if set(style)!= {'male','female'}:raise ValueError('Both genders required')
        for gender,values in style.items():
            if set(values)!={'skin','hair','hair_texture','beard','shirt','trousers','shoes'} or type(values['skin'])!=int or not 1<=values['skin']<=5:raise ValueError('Invalid appearance options')
            for k,v in values.items():
                if k!='skin' and (not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9_]{1,48}',v)):raise ValueError('Invalid asset name: '+k)
            if gender=='female' and values['beard']!='None':raise ValueError('Female beard not supported by selected rig')
    return data

def read_index(path):
    with path.open('rb') as f:
        magic,p,n=HDR.unpack(f.read(HDR.size))
        if magic!=b'PZHD3\0\0\0' or not 1<=n<=98304 or not 1<=p<=8192:raise ValueError('Invalid index header')
        rows=[ROW.unpack(f.read(ROW.size)) for _ in range(n)]
    return p,rows

def merge(base,styles,out):
    verify(base,expanded=True)
    sources=[base,*styles]; records=[]; page_offset=0; base_keys=None; offsets=[]
    for i,path in enumerate(sources):
        if i:verify(path)
        pages,rows=read_index(path);keys={r[:5] for r in rows}
        if i==0:base_keys={r[:5] for r in rows if r[0]==0}
        elif any(r[0]!=0 for r in rows) or not base_keys.issubset(keys):
            missing=sorted(base_keys-keys);raise ValueError(f'Custom style {i} is missing {len(missing)} original survivor frames: {missing[:3]}')
        offsets.append(HDR.size+ROW.size*len(rows))
        records.extend((a,l+32*i if i else l,s,d,k,p+page_offset,x,y) for a,l,s,d,k,p,x,y in rows)
        page_offset+=pages
    if page_offset>8192 or len(records)>98304:raise ValueError('Customization atlas exceeds bounded index capacity')
    stage=out.with_name(out.name+'.tmp')
    if stage.exists():raise ValueError('Unexpected staging file; inspect before retry')
    try:
        with stage.open('xb') as f:
            f.write(HDR.pack(b'PZHD3\0\0\0',page_offset,len(records)))
            for r in sorted(records):f.write(ROW.pack(*r))
            for path,offset in zip(sources,offsets):
                with path.open('rb') as src:src.seek(offset);shutil.copyfileobj(src,f,1024*1024)
        verify(stage,expanded=True,custom=True)
        os.replace(stage,out)
    finally:stage.unlink(missing_ok=True)
    return len(records),page_offset

def validate(root):
    base=root/'actors12.pzh';out=root/'actors25.pzh';report=root/'appearance25-report.json'
    info=json.loads(report.read_text(encoding='utf-8'))
    if info.get('schema')!=1 or info.get('base_sha256')!=digest(base) or info.get('atlas_sha256')!=digest(out):raise ValueError('Appearance atlas/report mismatch')
    verify(out,expanded=True,custom=True)
    bp,br=read_index(base);p,r=read_index(out)
    if len(r)!=info['frames'] or p!=info['pages'] or set(br)!={x for x in r if x[0]==1 or x[1]<32}:raise ValueError('Original index not preserved')
    keys={x[:5] for x in r}
    for a,l,s,d,k,*_ in br:
        if a==0 and any((0,l+32*i,s,d,k) not in keys for i in (1,2)):raise ValueError('Custom appearance clip missing')
    print(f'PASS: {len(r)} frames, {p} pages, original atlas and both custom styles verified')
    return info

def prepare(root,game,preview=False):
    # Delay numpy/Pillow import until conversion; native installer just uses --verify.
    from render_original_actors12 import convert
    local=root/'appearance25-local-options.json'
    config=options(local if local.is_file() else root/'appearance25-options.json')
    if preview:
        folder=Path(tempfile.mkdtemp(prefix='appearance25-preview-',dir=root))
        for i,style in enumerate(config['styles'],1):
            target=folder/f'custom-{i}';convert(game,target,False,0,style)
            if json.loads((target/'render-report.json').read_text()).get('status')!='complete':raise ValueError(f'Custom {i} preview incomplete: {target}')
        print('Preview folders:',folder);return
    base=root/'actors12.pzh';out=root/'actors25.pzh';rep=root/'appearance25-report.json'
    if out.exists() or rep.exists():
        info=validate(root)
        if info['options']!=config:raise ValueError('Existing appearance IDs are already assigned. Restore original options; do not change existing saved looks.')
        print('PASS: existing appearance atlas reused');return
    verify(base,expanded=True)
    work=root/'appearance25-local';work.mkdir(exist_ok=True)
    packs=[]
    for i,style in enumerate(config['styles'],1):
        folder=work/f'custom-{i}';atlas=work/f'custom-{i}.pzh'
        if not folder.exists():convert(game,folder,True,0,style)
        report=json.loads((folder/'render-report.json').read_text())
        if report.get('appearance')!=style or report.get('status') not in ('complete','complete_with_missing_clips') or report.get('missing_core') or report.get('omitted_meshes'):raise ValueError(f'Custom {i} incomplete or changed options. See {folder}/render-report.json; preserve failed folder before retry.')
        if not atlas.exists():pack(folder/'manifest.json',atlas)
        verify(atlas);_,rows=read_index(atlas)
        expected={tuple(r[k] for k in ('actor','look','state','dir','frame')) for r in json.loads((folder/'manifest.json').read_text())}
        if {r[:5] for r in rows}!=expected:raise ValueError('Custom atlas does not match manifest')
        packs.append(atlas)
    frames,pages=merge(base,packs,out)
    info=dict(schema=1,options=config,base_sha256=digest(base),atlas_sha256=digest(out),frames=frames,pages=pages)
    tmp=rep.with_suffix('.tmp');tmp.write_text(json.dumps(info,indent=2)+'\n');os.replace(tmp,rep)
    validate(root);print('Preview folders:',work);print('PASS: existing characters and zombies preserved; custom atlas ready')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--verify',action='store_true');p.add_argument('--preview',action='store_true');a=p.parse_args()
    try:
        if a.verify:validate(ROOT)
        elif a.game:prepare(ROOT,a.game.resolve(),a.preview)
        else:p.error('--game or --verify required')
    except (OSError,ValueError,KeyError,TypeError,struct.error,IndexError) as e:sys.exit('FAIL: '+str(e))
