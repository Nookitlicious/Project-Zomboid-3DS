"""Convert original owned audio to 22050 Hz mono PCM. Music is never truncated."""
import argparse, shutil, subprocess, wave, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOUNDS={'step':'PZ_FootSteps_Concrete_01.wav','step2':'PZ_FootSteps_Concrete_02.wav','indoor':'foottile1.wav','dooropen':'dooropen.wav','doorclose':'doorclose.wav','smash':'smashwindow.wav','swing':'batSwing.wav','hit':'zombiehit1.wav','zombie':'fzombierand1.wav','deathfx':'deathcrash.wav','grass':'PZ_grassFoot_01.wav','wood':'PZ_WoodFoot_01.wav','windowopen':'windowopen.ogg','windowclose':'windowclose.ogg','eat':'PZ_Eating.wav','drink':'PZ_DrinkingFromBottle.wav','bag':'PZ_OpenBag.wav','rip':'PZ_ClothesRipping.wav','breath':'male_outofbreath_02.wav','stairs':'footstep_upstairs_01.wav','zombie2':'PZ_Female_zombie_Death_01.wav'}
STREAMS={'death':'music/tunedeath.ogg','music':'music/luatriggered/alone.ogg','music02':'music/luatriggered/long_ambient.ogg','music03':'music/luatriggered/they_were_once_here.ogg','music04':'music/luatriggered/where_is_everyone.ogg','music05':'music/luatriggered/what_was_lost.ogg','music06':'music/luatriggered/low.ogg','music07':'music/luatriggered/piano.ogg','music08':'music/luatriggered/maybe_not.ogg','menu':'music/theme2.ogg','day':'sound/ambientOutsideDayBirds.ogg','night':'sound/ambientOutsideCricketsNight.ogg','inside':'sound/ambientInsideWind.ogg'}
def ffmpeg_path():
    exe=shutil.which('ffmpeg')
    if exe:return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError,RuntimeError):return None
def convert(src,dest,seconds=4,exe=None):
    tmp=dest.with_suffix('.tmp');tmp.unlink(missing_ok=True)
    try:
        if exe:
            args=[exe,'-v','error','-y','-i',str(src)]
            if seconds is not None:args+=['-t',str(seconds)]
            subprocess.run(args+['-ac','1','-ar','22050','-f','s16le',str(tmp)],check=True)
        else:
            with wave.open(str(src),'rb') as w:
                n=w.getnchannels();rate=w.getframerate();width=w.getsampwidth();frames=w.readframes(min(w.getnframes(),rate*seconds) if seconds else w.getnframes())
            if width!=2 or n not in (1,2):raise ValueError('unsupported PCM format')
            a=struct.unpack('<'+'h'*(len(frames)//2),frames);count=len(a)//n
            out=[sum(a[i*n:i*n+n])//n for i in (min(count-1,j*rate//22050) for j in range(count*22050//rate))]
            tmp.write_bytes(struct.pack('<'+'h'*len(out),*out))
        if not tmp.stat().st_size or tmp.stat().st_size%2:raise ValueError('invalid PCM')
        tmp.replace(dest)
    finally:tmp.unlink(missing_ok=True)
def run(game):
    out=ROOT/'assets';out.mkdir(exist_ok=True);exe=ffmpeg_path();found=[]
    for key,name in SOUNDS.items():
        dest=out/(key+'.pcm');dest.unlink(missing_ok=True)
        try:convert(game/'media/sound'/name,dest,4,exe);found.append(key)
        except (OSError,ValueError,wave.Error,subprocess.CalledProcessError) as e:print('Optional effect unavailable:',name,e)
    for key,name in STREAMS.items():
        dest=out/(key+'.pcm');dest.unlink(missing_ok=True)
        try:
            if not exe:raise ValueError('Install imageio-ffmpeg or FFmpeg')
            convert(game/'media'/name,dest,None,exe);print(f'Full {key} track: {dest.stat().st_size/44100:.1f} seconds')
        except (OSError,ValueError,subprocess.CalledProcessError) as e:print('Stream unavailable:',name,e)
    print('Original effects:',len(found),found)
    tracks=[(key,name,(out/(key+'.pcm')).stat().st_size/44100) for key,name in STREAMS.items() if (out/(key+'.pcm')).is_file()]
    (ROOT/'audio-diagnostics.txt').write_text('\n'.join(f'{key}: {name} | {seconds:.2f} seconds' for key,name,seconds in tracks)+'\n',encoding='utf-8')
    print('Gameplay soundtrack total minutes:',round(sum(seconds for key,name,seconds in tracks if key.startswith('music'))/60,2))
    if not (out/'death.pcm').is_file():raise RuntimeError('Full death music export failed; no short fallback substituted')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));run(p.parse_args().game)
