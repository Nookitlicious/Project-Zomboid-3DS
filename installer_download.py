"""Private HTTPS package retrieval. No public host or asset publication configured."""
import hashlib, os, re, shutil, urllib.request, urllib.parse
from pathlib import Path
from installer_core import need, sha, safe


def validate_url(url):
    p=urllib.parse.urlsplit(url)
    need(p.scheme=='https' and p.hostname and not p.username and not p.password and not p.fragment, 'Use an HTTPS URL without embedded credentials or fragment')
    return url


class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, cache, report, progress=lambda done,total:None, opener=None):
    """Resume only within the pinned size; verify SHA-256 before publication.
    Cache is on PC, never SD. An interrupted download leaves a partial file.
    """
    validate_url(url)
    total=report['archive_bytes']; digest=report['archive_sha256']
    need(isinstance(total,int) and total>0 and re.fullmatch('[a-f0-9]{64}',digest), 'Invalid archive identity')
    cache=Path(cache).resolve();cache.mkdir(parents=True,exist_ok=True)
    final=safe(cache,digest+'.zip'); part=safe(cache,digest+'.part'); lock=safe(cache,digest+'.lock')
    # Concurrent processes must not append to the same partial download.
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError:raise ValueError('Download cache is locked; close other installers before reviewing the lock') from None
    try:
        with os.fdopen(fd,'w') as f:f.write(str(os.getpid()))
        if final.exists():
            need(final.is_file() and final.stat().st_size==total and sha(final)==digest,'Cached archive hash mismatch; remove the invalid cached ZIP manually')
            progress(total,total);return final
        if part.exists():need(part.is_file() and part.stat().st_size<=total,'Invalid partial download; review cache')
        offset=part.stat().st_size if part.exists() else 0
        need(shutil.disk_usage(cache).free>=total-offset+1048576,'Not enough PC space for download')
        if offset<total:
            headers={'Accept-Encoding':'identity','User-Agent':'Zomboid3DS-PrivateInstaller/1'}
            if offset:headers['Range']=f'bytes={offset}-'
            request=urllib.request.Request(url,headers=headers)
            op=opener or urllib.request.build_opener(HTTPSRedirect())
            with op.open(request,timeout=30) as response:
                validate_url(response.geturl());status=response.status
                need(response.headers.get('Content-Encoding','identity').lower()=='identity','Unexpected download encoding')
                if status==206:
                    m=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',response.headers.get('Content-Range',''))
                    need(m and tuple(map(int,m.groups()))==(offset,total-1,total),'Invalid download range')
                elif status==200:
                    # Some servers ignore Range. Restart instead of appending duplicate bytes.
                    offset=0
                    need(shutil.disk_usage(cache).free+(part.stat().st_size if part.exists() else 0)>=total+1048576,'Not enough PC space to restart download')
                else:raise ValueError('Unexpected HTTP status '+str(status))
                length=response.headers.get('Content-Length')
                need(length is None or length==str(total-offset),'Unexpected download length')
                done=offset;progress(done,total)
                with part.open('ab' if offset else 'wb') as out:
                    while block:=response.read(1024*1024):
                        need(done+len(block)<=total,'Download exceeds pinned size')
                        out.write(block);done+=len(block);progress(done,total)
                    out.flush();os.fsync(out.fileno())
                need(done==total,'Download interrupted; run again to resume')
        if sha(part)!=digest:
            part.unlink();raise ValueError('Downloaded archive hash mismatch; invalid partial discarded')
        part.rename(final);progress(total,total);return final
    finally:lock.unlink(missing_ok=True)
