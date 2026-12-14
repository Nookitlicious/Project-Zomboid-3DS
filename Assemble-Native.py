"""Build the final installer locally, without uploading the owner archive.
Linux assembly can run on Windows; macOS DMG assembly requires macOS.
"""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
import installer_core as core
from embedded_archive import assemble, BLOCK

def archive_info(archive):
    report,entries=core.load_release()
    if archive.stat().st_size!=report['archive_bytes']:raise ValueError('Distribution size mismatch')
    return report,entries

def linux(stub,archive,out):
    report,_=archive_info(archive)
    with stub.open('rb') as f:
        if f.read(4)!=b'\x7fELF':raise ValueError('Expected a native Linux ELF launcher')
    assemble(stub,archive,out,report['archive_bytes'],report['archive_sha256'])
    if os.name!='nt':out.chmod(0o755)
    return out

def copy_verified(src,dst,expected):
    h=hashlib.sha256()
    with src.open('rb') as f,dst.open('xb') as g:
        while b:=f.read(BLOCK):h.update(b);g.write(b)
    if h.hexdigest()!=expected:raise ValueError('Distribution SHA-256 mismatch')

def mac(stub,archive,out):
    if sys.platform!='darwin':raise ValueError('DMG assembly requires macOS')
    report,_=archive_info(archive)
    if not stub.is_dir() or stub.suffix!='.app':raise ValueError('Expected macOS .app launcher')
    if out.exists():raise ValueError('Output exists')
    size=report['archive_bytes']+sum(p.stat().st_size for p in stub.rglob('*') if p.is_file() and not p.is_symlink())+128*1024**2
    size_mib=(size+1024**2-1)//1024**2
    if shutil.disk_usage(out.parent).free<size_mib*1024**2+8*BLOCK:raise ValueError('Not enough space for final disk image')
    def run(*a):subprocess.run(a,check=True)
    mounted=False
    with tempfile.TemporaryDirectory(prefix='alpha-dmg-') as d:
        mount=Path(d)/'mount';mount.mkdir()
        try:
            run('hdiutil','create','-size',f'{size_mib}m','-fs','HFS+','-format','UDRW','-volname','Project Zomboid 3DS',str(out))
            run('hdiutil','attach','-nobrowse','-mountpoint',str(mount),str(out));mounted=True
            app=mount/'Project Zomboid 3DS.app'
            run('ditto',str(stub),str(app))
            target=app/'Contents/Resources/installation-data.zip'
            copy_verified(archive,target,report['archive_sha256'])
            # Sign only after data has been placed in the app; ad hoc is not notarization.
            run('codesign','--force','--deep','--sign','-',str(app))
            run('codesign','--verify','--deep','--strict',str(app))
            receipt=out.with_suffix('.selftest.json')
            run(str(app/'Contents/MacOS/Project Zomboid 3DS'),'--self-test',str(receipt))
            r=json.loads(receipt.read_text());core.need(r['status']=='PASS' and r['frozen'] and r['bundled_archive_verified'],'macOS packaged self-test failed')
            run('hdiutil','detach',str(mount));mounted=False
        except BaseException:
            if mounted:
                subprocess.run(['hdiutil','detach',str(mount)],check=False)
            # Keep partial image for review if detach fails; never delete the original archive.
            raise
    out.chmod(0o444)
    return out

def cia(archive,out):
    report,entries=archive_info(archive)
    if out.exists():
        core.need((out.stat().st_size,core.sha(out))==entries[core.CIA],'Existing CIA differs; choose another output')
        return out
    try:
        with zipfile.ZipFile(archive) as z:
            info=z.getinfo(core.CIA);core.need(info.file_size==entries[core.CIA][0],'CIA size mismatch')
            with z.open(info) as f,out.open('xb') as g:shutil.copyfileobj(f,g,BLOCK)
        core.need((out.stat().st_size,core.sha(out))==entries[core.CIA],'CIA hash mismatch')
    except BaseException:
        out.unlink(missing_ok=True);raise
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['linux','mac','cia']);p.add_argument('--archive',required=True,type=Path);p.add_argument('--stub',type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    a.archive=a.archive.resolve();a.output=a.output.resolve();a.output.parent.mkdir(parents=True,exist_ok=True)
    if a.mode=='cia':out=cia(a.archive,a.output)
    else:
        if a.stub is None:p.error('--stub required')
        out=(linux if a.mode=='linux' else mac)(a.stub.resolve(),a.archive,a.output)
    print('PASS:',out,'bytes:',out.stat().st_size,'SHA256:',core.sha(out))
if __name__=='__main__':main()
