#!/usr/bin/env python3
"""Local original Build41 sound conversion. No FMOD executable or game assets distributed.
Read FSB5 embedded bank names, decode selected subsongs with vgmstream-cli, retain
previously verified original modern262b clips where no reliable new match exists.
"""
import argparse,array,hashlib,json,math,mmap,os,re,shutil,struct,subprocess,sys,tempfile,wave,datetime
from pathlib import Path
FX={
'step':r'footstep.*(?:concrete|pavement|asphalt)|(?:concrete|pavement).*walk', 'step2':r'footstep.*(?:concrete|pavement|asphalt)', 'indoor':r'footstep.*(?:tile|indoor|carpet)', 'dooropen':r'door.*open', 'doorclose':r'door.*clos', 'smash':r'(?:window|glass).*(?:break|smash)|(?:break|smash).*glass', 'swing':r'(?:weapon|melee|bat).*(?:swing|whoosh)', 'hit':r'(?:melee|bat|flesh).*(?:hit|impact)', 'zombie':r'zombie.*(?:idle|groan|moan)', 'deathfx':r'(?:player|character|human).*death', 'grass':r'footstep.*grass', 'wood':r'footstep.*wood', 'windowopen':r'window.*open', 'windowclose':r'window.*clos', 'eat':r'(?:player|food|character).*(?:eat|chew)|^eat(?:ing)?\d*$', 'drink':r'(?:player|character|bottle).*drink|^drink(?:ing)?\d*$', 'bag':r'(?:bag|backpack).*(?:open|rustle|zip)|inventory.*(?:move|rustle)', 'rip':r'(?:cloth|sheet|fabric).*(?:rip|tear)', 'breath':r'(?:player|character).*breath', 'stairs':r'footstep.*(?:stairs|wood)', 'zombie2':r'zombie.*(?:attack|growl|groan)', 'gun':r'(?:pistol|handgun).*(?:fire|shot)', 'hammer':r'hammer.*(?:hit|impact|wood)|carpentry.*hammer', 'reload':r'(?:pistol|handgun|weapon).*reload', 'menuclick':r'(?:ui|menu).*(?:click|select|confirm)', 'grassrun':r'footstep.*grass.*run|footstep.*run.*grass', 'woodrun':r'footstep.*wood.*run|footstep.*run.*wood', 'indoorrun':r'footstep.*(?:tile|carpet|indoor).*run', 'fillwater':r'water.*(?:fill|pour)|(?:fill|pour).*water', 'gravel':r'footstep.*gravel', 'gravelrun':r'footstep.*gravel.*run|footstep.*run.*gravel', 'forage':r'(?:bush|foliage|grass).*(?:rustle|search)', 'fish':r'fish.*(?:cast|reel|splash)', 'boil':r'(?:water|pot).*(?:boil|bubble)', 'generator':r'generator.*(?:start|switch|stop)', 'plant':r'(?:farming|dig|shovel|trowel).*(?:dig|dirt|soil|plant)', 'bandage':r'bandage|medical.*cloth', 'craft':r'craft.*(?:work|wood)|carpentry.*(?:work|saw)'}
STREAM={'menu':r'(?:mainmenu|main_menu|title_music|music_menu)', 'death':r'(?:music.*death|death.*music)', 'combat':r'(?:music.*combat|combat.*music)', 'inside':r'ambien.*(?:inside|interior|indoor)', 'day':r'ambien.*(?:day|forest|outdoor)', 'night':r'ambien.*night', 'rain':r'(?:ambien.*rain|rain.*(?:outdoor|outside|loop))', 'raininside':r'rain.*(?:indoor|inside|interior)'}
for i in range(1,9):STREAM['music' if i==1 else f'music{i:02}']=r'(?!)' # use already-converted original soundtrack; no guessed music event identities

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def fsb_tables(path):
 """Return (offset,length,names). Validate bounds/name offsets before decoding."""
 with path.open("rb") as source:
  if not path.stat().st_size:return
  with mmap.mmap(source.fileno(),0,access=mmap.ACCESS_READ) as data:
   yield from fsb_index(data)

def fsb_index(data):
 pos=0
 while True:
  i=data.find(b'FSB5',pos)
  if i<0:return
  pos=i+4
  if i+60>len(data):continue
  ver,n,headers,names,raw,mode=struct.unpack_from('<6I',data,i+4);hs=64 if ver==0 else 60
  end=i+hs+headers+names+raw;start=i+hs+headers
  if ver not in (0,1) or not 0<n<=100000 or headers<n*8 or names<n*4 or end>len(data):continue
  labels=[]
  for k in range(n):
   off=struct.unpack_from('<I',data,start+k*4)[0];a=start+off
   if off<n*4 or a>=start+names:break
   b=data.find(b'\0',a,start+names)
   if b<0 or b-a>512:break
   labels.append(data[a:b].decode('utf-8','replace'))
  if len(labels)==n:yield i,end-i,labels;pos=end

def discover(game):
 # One bank in memory at a time; only named matching entries are candidates.
 found=[];paths=set((game/'media').rglob('*.bank'))|set((game/'media').rglob('*.fsb'))
 for p in sorted(paths):
  for off,length,names in fsb_tables(p):
   for index,name in enumerate(names,1):found.append((name,p,off,length,index))
 for ext in ('*.ogg','*.wav','*.mp3'):
  for p in sorted((game/'media').rglob(ext)):found.append((p.stem,p,0,0,0))
 return found

def decoder_path(explicit):
 if explicit:return Path(explicit).resolve() if Path(explicit).is_file() else None
 for name in ('vgmstream-cli.exe','vgmstream-cli'):
  p=shutil.which(name)
  if p:return Path(p)
 root=Path.home()/'Downloads'
 for name in ('vgmstream-cli.exe','vgmstream-cli'):
  for p in root.rglob(name):return p
 return None

def wav_to_pcm(src,dst,rate,channels,limit):
 with wave.open(str(src),'rb') as f:
  if f.getsampwidth()!=2 or f.getnchannels() not in (1,2):raise ValueError('Expected mono/stereo PCM16 WAV')
  sr=f.getframerate();ch=f.getnchannels();count=f.getnframes();count=min(count,int(sr*limit)) if limit else count;v=array.array('h');v.frombytes(f.readframes(count));
 if sys.byteorder!='little':v.byteswap()
 count=len(v)//ch
 if count<2 or not 8000<=sr<=192000:raise ValueError('Invalid decoded waveform')
 n=int(count*rate/sr);out=array.array('h')
 for j in range(n):
  pos=j*sr/rate;k=min(count-1,int(pos));l=min(count-1,k+1);t=pos-k
  a=[v[k*ch+c]*(1-t)+v[l*ch+c]*t for c in range(ch)];a=[sum(a)/ch] if channels==1 else a*2 if ch==1 else a
  # Small clip edge fade to avoid clicks after truncation. Streams retain natural length.
  gain=min(1,j/max(1,rate*.008),(n-1-j)/max(1,rate*.015)) if limit else 1
  out.extend(max(-32768,min(32767,round(x*gain))) for x in a)
 if sys.byteorder!='little':out.byteswap()
 dst.write_bytes(out.tobytes())

def decode(candidate,decoder,tmp,dst,stream):
 name,p,off,length,index=candidate;source=p;out=tmp/'decode.wav';out.unlink(missing_ok=True)
 if index:
  source=tmp/'bank.fsb';key=(p,off,length)
  if getattr(decode,'bank',None)!=key or not source.exists():
   with p.open('rb') as f,source.open('wb') as g:
    f.seek(off);remaining=length
    while remaining:
     b=f.read(min(1048576,remaining));
     if not b:raise ValueError('Truncated bank')
     g.write(b);remaining-=len(b)
   decode.bank=key
 if not index and p.suffix.lower()=='.wav':out=p
 else:
  if decoder is None:return False
  cmd=[str(decoder),'-i','-o',str(out)]+(['-s',str(index)] if index else [])+[str(source)]
  z=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90)
  if z.returncode or not out.is_file():return False
 wav_to_pcm(out,dst,32000 if stream else 22050,2 if stream else 1,None if stream else 2.0);return True

def verify(dest):
 report=json.loads((dest/'report.json').read_text());assert report['schema']==1
 for name,row in report['files'].items():
  p=dest/name;n=p.stat().st_size;assert sha(p)==row['sha256'] and n==row['bytes'] and n>0 and n%(4 if p.suffix=='.stereo' else 2)==0
 print('PASS: modern audio files verified:',len(report['files']));print('Unresolved events:',', '.join(report['missing']) or 'none');return report

def run(game,sd,decoder,refresh):
 root=sd/'3ds/zomboid3ds261';old=root/'modern262b';dest=root/'modern28'
 if not root.is_dir() or not (game/'media').is_dir():raise ValueError('Original game or SD data not found')
 if dest.exists() and not refresh:verify(dest);print('Existing verified audio retained; use --refresh to rebuild.');return
 candidates=discover(game) if decoder else [];print(f'Original named samples: {len(candidates)}; decoder: {decoder or "not found; existing modern clips only"}')
 stage=Path(tempfile.mkdtemp(prefix='modern28-stage-',dir=root));files={};missing=[]
 try:
  with tempfile.TemporaryDirectory(prefix='zomboid-audio28-') as scratch:
   tmp=Path(scratch)
   for stream,table in ((False,FX),(True,STREAM)):
    for role,pattern in table.items():
     ext='.stereo' if stream else '.pcm';count=1 if stream else 4;matched=sorted((c for c in candidates if re.search(pattern,c[0],re.I)),key=lambda c:(len(c[0]),c[0].lower(),str(c[1]),c[4]));used=set();n=0
     # Existing original stream identities are preferable to guesses.
     for j in range(count):
      name=role+('' if j==0 else '_'+str(j+1))+ext;p=old/name;out=stage/name;provenance=None
      if (stream or j==0) and p.is_file() and p.stat().st_size>0 and p.stat().st_size%(4 if stream else 2)==0 and (stream or p.stat().st_size<=176400):shutil.copy2(p,out);provenance={'source':'previous original modern262b','file':p.name}
      if provenance is None:
       for c in matched:
        key=(str(c[1]),c[2],c[4]);
        if key in used:continue
        used.add(key)
        try:
         if decode(c,decoder,tmp,out,stream):provenance={'source':'local Build41','name':c[0],'file':str(c[1].relative_to(game)),'subsong':c[4]};break
        except (OSError,ValueError,wave.Error,subprocess.TimeoutExpired):out.unlink(missing_ok=True)
      if provenance is None and p.is_file() and p.stat().st_size>0 and p.stat().st_size%2==0 and (stream or p.stat().st_size<=176400):shutil.copy2(p,out);provenance={'source':'previous original modern262b','file':p.name}
      if provenance is None:out.unlink(missing_ok=True);break
      files[name]={**provenance,'sha256':sha(out),'bytes':out.stat().st_size};n+=1
     if not n:missing.append(role)
     print(f'{role}: {n} original clip(s)')
  if not files:raise ValueError('No original modern audio found; existing files unchanged')
  # Preserve all primary event slots within the original fixed 1.6 MB preload cap.
  primaries=[stage/(k+'.pcm') for k in FX if (stage/(k+'.pcm')).exists()]
  total=sum(p.stat().st_size for p in primaries)
  if total>1450000:
   ratio=1450000/total
   for p in primaries:
    data=p.read_bytes();n=max(2,int(len(data)*ratio)//2*2);v=array.array('h');v.frombytes(data[:n]);
    if sys.byteorder!='little':v.byteswap()
    fade=min(len(v),330)
    for i in range(fade):v[len(v)-fade+i]=round(v[len(v)-fade+i]*(fade-1-i)/max(1,fade))
    if sys.byteorder!='little':v.byteswap()
    p.write_bytes(v.tobytes());files[p.name]['sha256']=sha(p);files[p.name]['bytes']=p.stat().st_size;files[p.name]['budget_trimmed']=True
  (stage/'report.json').write_text(json.dumps({'schema':1,'files':files,'missing':missing,'decoded_bank_samples':len(candidates),'decoder':str(decoder) if decoder else None},indent=2)+'\n');verify(stage)
  backup=None
  if dest.exists():backup=root/('modern28-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));dest.rename(backup)
  try:stage.rename(dest)
  except OSError:
   if backup:backup.rename(dest)
   raise
  print('PASS: original audio staged at',dest,'; modern262b and legacy audio unchanged')
 finally:
  if stage.exists():shutil.rmtree(stage)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path);p.add_argument('--sd',type=Path,required=True);p.add_argument('--decoder');p.add_argument('--refresh',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args()
 try:
  if a.verify:verify(a.sd/'3ds/zomboid3ds261/modern28')
  elif a.game:run(a.game.resolve(),a.sd.resolve(),decoder_path(a.decoder),a.refresh)
  else:p.error('--game is required')
 except (OSError,ValueError,AssertionError,KeyError,wave.Error) as e:sys.exit('FAIL: '+str(e))
if __name__=='__main__':main()
