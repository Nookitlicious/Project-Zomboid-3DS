from export_audio import ROOT,convert,ffmpeg_path
import argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));a=p.parse_args()
for key,name in [('gun','9mmShot.wav'),('hammer','hammernail.wav'),('reload','stormy9mmClipLoad.wav')]:
 try:convert(a.game/'media/sound'/name,ROOT/'assets'/f'{key}.pcm',4,ffmpeg_path());print('Original effect:',key)
 except Exception as e:print('Optional effect unavailable:',key,e)
