"""Locally render original B41 zombie fall, prone and rise animations."""
import argparse,zipfile
from pathlib import Path
from PIL import Image
import modern_characters as m

def run(game,out,archive=None,actions=False,crawl=False):
    m.GAME=game
    if archive:
        m.Z=zipfile.ZipFile(archive);m.INDEX={n.replace('\\','/').lower():n for n in m.Z.namelist()}
    atlas=Image.new('RGBA',(512,256 if actions or crawl else 512))
    clips=[('Zombie_ShoveStaggerFall_2m.X',.45),('Zombie_Death.x',.98),('Zombie_GetUp.X',.35),('Zombie_GetUp.X',.78)]
    if actions:clips=[('Zombie_Bite_Start.x',.70),('Zombie_Bite_Success.x',.55)]
    if crawl:clips=[('Zombie_Crawl.x',.20),('Zombie_Crawl.x',.65)]
    poses=[]
    for name,frac in clips:
        text=m.read('Zombie/'+name);fr=m.frames(text);an=m.anim(text);duration=max(t for tr in an.values() for ks in tr.values() for t,_ in ks);poses.append(m.pose(fr,an,duration*frac))
    for gender in range(2):
        prefix='Kate' if gender else 'Bob'
        body=m.tex('Body/F_ZedBody02_level2.png' if gender else 'Body/M_ZedBody01_level2.png')
        body.alpha_composite(m.tex('Clothes/Shirt_Tshirt_Textures/TShirt_SportBlue.png' if gender else 'Clothes/Shirt_Tshirt_Textures/TShirt_White.png'))
        body.alpha_composite(m.tex('Clothes/Shoes_Socks_Textres/Trainers_Black.png'))
        parts=[(m.mesh(m.read('FemaleBody.X' if gender else 'MaleBody.X')),body),(m.mesh(m.read('Clothes/'+prefix+'_Trousers.X')),m.tex('Clothes/Trousers_Mesh/TrousersMesh_Denim.png')),(m.mesh(m.read('Hair/'+prefix+('_Hair_Bob.x' if gender else '_Hair_Short.x'))),m.tex('Clothes/Hair_White.png'))]
        for k,p in enumerate(poses):
            mesh=[(m.skin(a,p),a[1],a[2],t) for a,t in parts]
            # Strip baked horizontal root motion so the pose stays at the game's actual tile.
            v=mesh[0][0];center=(v.min(axis=0)+v.max(axis=0))*.5;center[1]=0
            mesh=[(v-center,f,uv,t) for v,f,uv,t in mesh]
            for d in range(8):
                im=m.draw(mesh,d*45,96,anchor=.73).resize((64,64),Image.Resampling.LANCZOS)
                if not im.getchannel('A').getbbox():raise ValueError('Empty combat pose')
                i=gender*len(poses)*8+d*len(poses)+k;atlas.paste(im,(i%8*64,i//8*64))
        print('PASS: zombie combat appearance',gender,flush=True)
    out.mkdir(parents=True,exist_ok=True);name='zombie_crawl' if crawl else 'zombie_action' if actions else 'zombie_combat';atlas.save(out/(name+'.tmp.png'));(out/(name+'.tmp.png')).replace(out/(name+'.png'))
    print(f'PASS: {len(poses)*16} original zombie {name} frames',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,default=Path(r'C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid'));p.add_argument('--zip',type=Path);p.add_argument('--actions',action='store_true');p.add_argument('--crawl',action='store_true');p.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'assets');a=p.parse_args();run(a.game,a.out,a.zip,a.actions,a.crawl)
