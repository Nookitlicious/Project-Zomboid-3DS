"""Private Alpha installation engine: verified local archive, backed-up migration."""
import hashlib, json, os, re, shutil, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
CANON='3ds/zomboid3ds'
KNOWN=('zomboid3ds261','zomboid3ds-dev10-gameplay')
MARKER=b'PZLAYOUT50 1\n'
CIA='cias/Project-Zomboid-Expansion5.0-Alpha1.cia'
MANIFEST_SHA='932549f9d7fdb6ec1e331e20a1718d407ae8c8973b40557e76ddfd2ca240158d'

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p,progress=None):
    with p.open('rb') as f:
        if progress is None:return hashlib.file_digest(f,'sha256').hexdigest()
        h=hashlib.sha256();total=0;last=0
        while b:=f.read(1024*1024):
            h.update(b);total+=len(b)
            if total-last>=64*1024*1024:progress(total);last=total
        progress(total);return h.hexdigest()
def safe(root,rel):
    need(isinstance(rel,str) and all(x not in ('','.','..') for x in rel.split('/')) and not any(x in rel for x in ('\\',':','\x00')), 'Unsafe path: '+str(rel))
    p=root.joinpath(*PurePosixPath(rel).parts)
    for q in (p,*p.parents):
        need(not q.is_symlink() and not (q.exists() and getattr(q.lstat(),'st_file_attributes',0)&0x400),'Redirected path: '+str(q))
        if q==root:break
    need(p.resolve().is_relative_to(root),'Outside root: '+str(p));return p
def inventory(folder,hash_filter=None,progress=None):
    # Check every path but read contents only when required for reuse or backup.
    result={};snapshot={};seen=set()
    if not folder.exists():return result,snapshot
    def walk_error(e):raise e
    for d,ds,fs in os.walk(folder,followlinks=False,onerror=walk_error):
        for n in ds+fs:
            p=Path(d,n);rel=p.relative_to(folder).as_posix();st=p.lstat()
            need(not p.is_symlink() and not (getattr(st,'st_file_attributes',0)&0x400),'Redirected path: '+str(p))
            need(not any(x in rel for x in ('\\',':','\x00')) and rel.casefold() not in seen,'Invalid or case-colliding path: '+rel);seen.add(rel.casefold())
            if n in ds:need(stat.S_ISDIR(st.st_mode),'Not directory: '+str(p));continue
            need(stat.S_ISREG(st.st_mode),'Not regular: '+str(p))
            stamp=(st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_ino)
            digest=sha(p) if hash_filter is None or hash_filter(rel,st.st_size) else None
            after=p.stat();need(stamp==(after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_ino),'File changed during scan: '+rel)
            result[rel]=(st.st_size,digest);snapshot[rel]=stamp
            if progress and len(result)%256==0:progress(len(result))
    if progress:progress(len(result))
    return result,snapshot

def rows(folder):return inventory(folder)[0]

def setting(rel):
    n=PurePosixPath(rel).name.lower()
    return n in ('view14.txt','language50.cfg','riglive50-facing.cfg') or n.startswith(('appearance25.preset','hud50-layout'))
def personal(rel):
    n=PurePosixPath(rel).name.lower()
    return bool(re.search(r'\.sav(?:\.|$)',n) or n.startswith(('tutorial-progress','lesson-','appearance25.preset','hud50-layout','view14.txt','language50.cfg','riglive50-facing.cfg')))
def discover(sd):
    roots=safe(sd,'3ds');out={'known':[],'other':[]}
    if not roots.exists():return out
    for p in sorted(roots.iterdir()):
        if 'zomboid' not in p.name.casefold() or p.name.casefold()=='zomboid3ds':continue
        safe(sd,'3ds/'+p.name)
        if p.is_dir():out['known' if p.name.casefold() in KNOWN else 'other'].append(p.name)
    return out
def verify_game(game,probes=None):
    probes=probes if probes is not None else json.loads((HERE/'game-probes.json').read_text())
    for r in probes:
        p=safe(game,r['path']);need(p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'Build 41 probe mismatch: '+r['path'])
    return len(probes)
def load_release():
    m=HERE/'installer-files.jsonl';need(sha(m)==MANIFEST_SHA,'Manifest changed')
    report=json.loads((HERE/'release-report.json').read_text());entries={};seen=set()
    for line in m.read_text().splitlines():
        r=json.loads(line);n=r['path'];need(n.startswith(CANON+'/') or n==CIA,'Unexpected path '+n);need(n.casefold() not in seen,'Duplicate path '+n);seen.add(n.casefold());entries[n]=(r['bytes'],r['sha256'])
    need(len(entries)==report['asset_files']+1 and sum(v[0] for n,v in entries.items() if n!=CIA)==report['asset_bytes'] and entries[CIA][1]==report['cia_sha256'],'Manifest totals mismatch');return report,entries

def copy_check(src,dst,expected):
    dst.parent.mkdir(parents=True,exist_ok=True)
    with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,1024*1024)
    need((dst.stat().st_size,sha(dst))==expected,'Copy verification failed: '+str(dst))

def install(sd,archive,backup,selected_other=(),progress=print,release=None,full_backup=True):
    """Caller verifies game and obtains explicit approval before invoking."""
    sd=sd.resolve();archive=archive.resolve();backup=backup.resolve();need(sd.is_dir(),'Destination missing');need(not backup.is_relative_to(sd) and not sd.is_relative_to(backup) and not archive.is_relative_to(sd),'Archive and backup must be outside selected destination');need(not backup.exists(),'Use a new backup folder')
    report,entries=release or load_release();progress('Verifying installation files...')
    need(archive.stat().st_size==report['archive_bytes'] and sha(archive,lambda n:progress(f'Verifying installation files: {n}/{report["archive_bytes"]} bytes'))==report['archive_sha256'],'Installation file hash mismatch')
    found=discover(sd);need(set(selected_other)<=set(found['other']),'Unknown folder selection');old_names=found['known']+list(dict.fromkeys(selected_other));canon=safe(sd,CANON);old_roots={n:safe(sd,'3ds/'+n) for n in old_names};
    if canon.exists():need(canon.is_dir(),'Canonical path is not a directory');old_roots['zomboid3ds']=canon
    expected={n[len(CANON)+1:]:v for n,v in entries.items() if n!=CIA}
    old={};snapshots={}
    # In streamed mode, retiring old assets does not require reading every byte.
    # Hash all personal files and only canonical files eligible for verified reuse.
    for n,p in old_roots.items():
        progress('Checking existing installation: '+n)
        filt=None if full_backup else lambda rel,size,n=n: personal(rel) or (n=='zomboid3ds' and rel in expected and expected[rel][0]==size)
        old[n],snapshots[n]=inventory(p,filt,lambda count,n=n:progress(f'Checking existing installation: {n} ({count:,} files)'))
    cia=safe(sd,CIA);old_cia=(cia.stat().st_size,sha(cia)) if cia.exists() else None
    # Every personal copy is backed up under its original root. Settings conflicts
    # select canonical first, then known gameplay/base, then sorted other roots.
    # Never silently mix conflicting gameplay save files.
    saves={};setting_conflicts=[]
    priority=lambda n:(0 if n=='zomboid3ds' else 1 if n.casefold()=='zomboid3ds-dev10-gameplay' else 2 if n.casefold()=='zomboid3ds261' else 3,n.casefold())
    for n in sorted(old,key=priority):
        for rel,v in old[n].items():
            if not personal(rel):continue
            tail=rel if n=='zomboid3ds' else ('base/' if n.casefold()=='zomboid3ds261' else 'gameplay/')+rel
            if n=='zomboid3ds' and not tail.startswith(('base/','gameplay/')):tail='gameplay/'+tail
            need(CANON+'/'+tail not in entries,'Personal file collides with release: '+tail)
            if tail in saves:
                if saves[tail][1]!=v:
                    need(setting(tail),'Conflicting save: '+tail+'; no files removed')
                    setting_conflicts.append({'path':tail,'kept':str(saves[tail][0]),'alternate':n+'/'+rel})
                continue
            saves[tail]=(safe(old_roots[n],rel),v)
    # Keep hash-identical canonical files in place. Stage only changed or missing files.
    expected.update({n:v[1] for n,v in saves.items()})
    current=old.get('zomboid3ds',{})
    unchanged={n for n,v in expected.items() if current.get(n)==v}
    changed={n:v for n,v in expected.items() if n not in unchanged}
    retired={n:v for n,v in current.items() if n not in unchanged}
    cia_changed=old_cia!=entries[CIA]
    # Do not resolve file/directory collisions by deleting unexpected directory trees.
    for n in expected:
        target=safe(canon,n)
        need(not target.exists() or target.is_file(),'Destination file/directory conflict: '+n)
        for q in target.parents:
            if q==canon:break
            need(not q.exists() or q.is_dir(),'Destination directory/file conflict: '+n)
    need(not any(sd.glob('.alpha1-stage-*')),'Previous staging folder found; review recovery before proceeding')
    allocated=lambda v:((v[0]+65535)//65536)*65536+128
    estimate=sum(allocated(v) for v in changed.values())+(allocated(entries[CIA]) if cia_changed else 0)+1048576
    need(shutil.disk_usage(sd).free>=estimate,'Not enough destination space to verify new copy before removing old folders')
    backup_rows={n:rr for n,rr in old.items() if n!='zomboid3ds'}
    if 'zomboid3ds' in old:backup_rows['zomboid3ds']={n:v for n,v in current.items() if n in retired or personal(n)}
    if not full_backup:backup_rows={n:{rel:v for rel,v in rr.items() if personal(rel)} for n,rr in backup_rows.items()}
    backup.parent.mkdir(parents=True,exist_ok=True);need(shutil.disk_usage(backup.parent).free>=sum(v[0]+4096 for rr in backup_rows.values() for v in rr.values())+(old_cia[0] if old_cia and cia_changed else 0)+1048576,'Not enough space for PC backup')
    backup.mkdir();progress('Backing up saves and settings...' if not full_backup else 'Backing up legacy folders, changed files and saves...')
    for n,rr in backup_rows.items():
        for rel,v in rr.items():copy_check(safe(old_roots[n],rel),safe(backup,n+'/'+rel),v)
        need(rows(safe(backup,n))==rr if rr else True,'Backup mismatch '+n)
    if old_cia and cia_changed:copy_check(cia,safe(backup,'previous-cia/'+cia.name),old_cia)
    (backup/'migration.json').write_text(json.dumps({'roots':backup_rows,'original_canonical_inventory':current,'cia':old_cia if cia_changed else None,'canonical':CANON,'unchanged_files':len(unchanged),'setting_conflicts':setting_conflicts,'backup_scope':'legacy_full_canonical_changes_and_personal' if full_backup else 'recognized_personal_and_previous_cia'},indent=2))
    work=Path(tempfile.mkdtemp(prefix='.alpha1-stage-',dir=sd));stage=work/'game';stage.mkdir();stagecia=work/'alpha.cia';moved=[];published=[];created_dirs=[]
    def mkdirs(p):
        missing=[]
        while not p.exists():missing.append(p);p=p.parent
        for q in reversed(missing):q.mkdir();created_dirs.append(q)
    try:
        progress(f'Reusing {len(unchanged):,} verified files; preparing {len(changed):,} changed files...')
        with archive.open('rb') as af, zipfile.ZipFile(af) as z:
            need(len(z.infolist())==len(entries) and set(z.namelist())==set(entries),'Archive member list mismatch')
            for i,(n,v) in enumerate(entries.items(),1):
                zi=z.getinfo(n);need(zi.file_size==v[0] and not zi.is_dir() and not stat.S_ISLNK(zi.external_attr>>16),'Invalid member: '+n)
                if n==CIA:
                    if not cia_changed:continue
                    dst=stagecia
                else:
                    tail=n[len(CANON)+1:]
                    if tail not in changed:continue
                    dst=safe(stage,tail)
                dst.parent.mkdir(parents=True,exist_ok=True)
                h=hashlib.sha256();total=0
                with z.open(zi) as f,dst.open('xb') as g:
                    while b:=f.read(1024*1024):total+=len(b);need(total<=v[0],'Oversized member');h.update(b);g.write(b)
                need((total,h.hexdigest())==v,'Member verification failed: '+n)
                if i%1000==0:progress(f'Checked {i:,}/{len(entries):,} archive entries')
        for tail,(src,v) in saves.items():
            if tail in changed:copy_check(src,safe(stage,tail),v)
        marker=safe(stage if 'layout50.ready' in changed else canon,'layout50.ready')
        need(marker.read_bytes()==MARKER,'Bad canonical marker')
        progress('Checking staged files...')
        if full_backup:need(rows(stage)==changed,'Staged changes verification failed')
        else:
            # Streamed extraction already verifies every member hash. Final SD
            # readback below verifies stored bytes before retiring any old data.
            staged,_=inventory(stage,lambda rel,size:False)
            need({n:v[0] for n,v in staged.items()}=={n:v[0] for n,v in changed.items()},'Staged changes verification failed')
        for n,p in old_roots.items():
            progress('Rechecking existing installation: '+n)
            if full_backup:need(rows(p)==old[n],'Original folder changed during installation: '+n)
            else:
                _,now=inventory(p,lambda rel,size:False)
                need(now==snapshots[n],'Original folder changed during installation: '+n)
        need((cia.stat().st_size,sha(cia))==old_cia if old_cia else not cia.exists(),'Existing CIA changed')
        progress('Activating verified changes and retiring old folders...')
        quarantine=work/'previous';quarantine.mkdir()
        for n in old_names:
            p=old_roots[n];q=quarantine/n;p.rename(q);moved.append((q,p))
        for n in retired:
            p=safe(canon,n);q=safe(quarantine,'canonical/'+n);q.parent.mkdir(parents=True,exist_ok=True);p.rename(q);moved.append((q,p))
        if old_cia and cia_changed:q=quarantine/'previous.cia';cia.rename(q);moved.append((q,cia))
        for n in changed:
            dst=safe(canon,n);src=safe(stage,n);mkdirs(dst.parent);src.rename(dst);published.append((dst,src))
        if cia_changed:mkdirs(cia.parent);stagecia.rename(cia);published.append((cia,stagecia))
        progress('Verifying installed files...')
        final,_=inventory(canon,progress=lambda count:progress(f'Verifying installed files: {count:,}/{len(expected):,}'))
        need(final==expected and (cia.stat().st_size,sha(cia))==entries[CIA],'Final verification failed')
    except BaseException:
        # Leave work and off-card backup if rollback itself fails.
        for dst,src in reversed(published):dst.rename(src)
        for q in reversed(created_dirs):
            if q.exists():q.rmdir()
        for q,p in reversed(moved):q.rename(p)
        shutil.rmtree(work);raise
    progress('Removing obsolete folders...')
    shutil.rmtree(work)
    return {'status':'installed_verified','legacy_removed':old_names,'unselected_other':sorted(set(found['other'])-set(selected_other)),'preserved_personal_files':len(saves),'resolved_setting_conflicts':len(setting_conflicts),'backup':str(backup),'cia':str(cia),'hardware_tested':False,'reused_files':len(unchanged),'reused_bytes':sum(expected[n][0] for n in unchanged),'written_files':len(changed)+int(cia_changed),'written_bytes':sum(v[0] for v in changed.values())+(entries[CIA][0] if cia_changed else 0),'removed_canonical_files':len(set(current)-set(expected))}
