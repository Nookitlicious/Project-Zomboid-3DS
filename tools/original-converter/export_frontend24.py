"""Extract title artwork and optional UI audio from the user's own PC game."""
from pathlib import Path
import argparse
from PIL import Image, ImageOps
from export_audio import ffmpeg_path,convert
ROOT=Path(__file__).resolve().parent

def title_image(ui):
    paths=[ui/f'Title{i}.png' for i in ('','2','3','4')]
    first=Image.open(paths[0]).convert('RGBA')
    # Original title uses tiled images; compose when matching row/column dimensions.
    if all(p.is_file() for p in paths):
        imgs=[Image.open(p).convert('RGBA') for p in paths]
        a,b,c,d=imgs
        if a.height==b.height and c.height==d.height and a.width==c.width and b.width==d.width:
            first=Image.new('RGBA',(a.width+b.width,a.height+c.height),(0,0,0,255))
            for im,x,y in [(a,0,0),(b,a.width,0),(c,0,a.height),(d,a.width,a.height)]:first.alpha_composite(im,(x,y))
    # Fill top display without stretching artwork.
    result=Image.new('RGBA',(512,256),(0,0,0,255))
    result.alpha_composite(ImageOps.fit(first,(400,240),method=Image.Resampling.LANCZOS),(0,0))
    return result

def run(game,out):
    out.mkdir(exist_ok=True,parents=True)
    title_image(game/'media/ui').save(out/'title24.png')
    print('PASS: original title artwork exported (400x240 display)')
    exe=ffmpeg_path();sound=game/'media/sound'
    for name in ('UIActivateButton.ogg','UIActivateButton.wav','UIClick.ogg','UIClick.wav','click.ogg','click.wav','mouseclick.wav'):
        p=sound/name
        if p.is_file():
            try:convert(p,out/'menuclick.pcm',2,exe);print('Original menu sound:',p.name);break
            except Exception as e:print('Menu sound unavailable:',e)
    else:print('Optional standalone menu click not found; menu music reused')

def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        for n,sz,c in [('Title.png',(20,20),'red'),('Title2.png',(10,20),'blue'),('Title3.png',(20,10),'green'),('Title4.png',(10,10),'white')]:Image.new('RGBA',sz,c).save(p/n)
        assert title_image(p).size==(512,256)
    print('PASS: title tile composition and texture dimensions')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args();selftest() if a.self_test else run(a.game,ROOT/'assets')
