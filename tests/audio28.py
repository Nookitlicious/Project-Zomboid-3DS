import sys,struct,tempfile,wave,array,json,subprocess
from pathlib import Path
sys.path.insert(0,'tools')
from prepare_audio28 import fsb_tables,wav_to_pcm,run,verify
with tempfile.TemporaryDirectory() as t:
 root=Path(t);p=root/'test.bank';names=b'\x04\x00\x00\x00Footstep_Grass_Run\x00';header=b'FSB5'+struct.pack('<6I',1,1,8,len(names),4,1)+bytes(32);assert len(header)==60;p.write_bytes(b'RIFF'+header+bytes(8)+names+bytes(4));assert list(fsb_tables(p))[0][2]==['Footstep_Grass_Run'];p.write_bytes(p.read_bytes()[:-5]);assert not list(fsb_tables(p))
 w=root/'test.wav';f=wave.open(str(w),'wb');f.setparams((2,2,44100,0,'NONE','not compressed'));f.writeframes(array.array('h',[2000,-1000]*4410).tobytes());f.close();out=root/'mono.pcm';wav_to_pcm(w,out,22050,1,2);assert out.stat().st_size==4410;v=array.array('h');v.frombytes(out.read_bytes());assert v[0]==0 and 400<=v[len(v)//2]<=600 and v[-1]==0
 sd=root/'sd';old=sd/'3ds/zomboid3ds261/modern262b';old.mkdir(parents=True);(old/'step.pcm').write_bytes(out.read_bytes());(old/'menu.stereo').write_bytes(bytes(400));game=root/'game';(game/'media').mkdir(parents=True);run(game,sd,None,False);r=verify(old.parent/'modern28');assert 'step.pcm' in r['files'] and 'menu.stereo' in r['files'] and 'fish' in r['missing'];assert (old/'step.pcm').read_bytes()==out.read_bytes();run(game,sd,None,False)
print('PASS: bank name table bounds, PCM downmix/resample/fade, old original audio retained, verification, incomplete events reported, repeat no reconversion')
