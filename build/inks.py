"""New fan paint for the Armco. Only needed to replace the baked art.
Build this optional source with Pillow, NumPy and a macOS font folder.
"""
import os
from pathlib import Path
from PIL import ImageFont,ImageDraw,Image,ImageFilter
import numpy as np
root=Path(__file__).resolve().parents[1]
fontdir=Path(os.getenv('FONTS','/System/Library/Fonts/Supplemental'))
colors=[(25,31,34),(239,213,60),(202,67,66),(38,91,153),(225,217,206),(43,137,124),(26,28,29),(176,30,23),(211,209,185),(213,109,37)]
rng=np.random.default_rng(14726)
def newmap(level):
    # 64 metre atlas, mapped from bottom to top across all three beams.
    height,width=144,8192
    out=Image.new('RGBA',(width,height))
    spr=['RING','EF','N ° 1','F 40','87','BELL','53','R S','LM','24','V8','RAIN','97','99','RACING','B + C','RIDE','22','V12','08','M S','J R','N8','E I F E L','7 2','12','4WD','TOM','15','MAX','N L','MOTOR','81','EVO','27','W','T R','89','A 7','DAN']
    for j in range((29,78,148)[level]):
        t=rng.choice(spr)
        name=rng.choice(['Chalkduster.ttf','Arial Black.ttf','ChalkboardSE.ttc','Comic Sans MS Bold.ttf','Impact.ttf'])
        f=ImageFont.truetype(str(fontdir/name),82)
        a,b,c,d=f.getbbox(t)
        w,h=c-a,d-b
        u=Image.new('RGBA',(w+24,h+24))
        draw=ImageDraw.Draw(u)
        color=colors[rng.integers(len(colors))]
        stroke=colors[rng.choice([0,4,6,9])] if rng.random()<.41 else color
        draw.text((12-a,12-b),t,fill=(*color,255),stroke_width=int(rng.integers(1,5)),stroke_fill=(*stroke,253),font=f)
        ht=int(rng.uniform(24,129)) if j%4 else int(rng.uniform(96,152))
        wid=int(ht*max(.91,w/h)*rng.uniform(.794,1.63))
        u=u.resize((wid,ht),Image.Resampling.LANCZOS).rotate(float(rng.normal(0,6.3)),resample=Image.Resampling.BICUBIC,expand=True)
        x=int(rng.integers(5,width-5))
        y=int(rng.uniform(-.07,.96)*(140-ht))
        out.alpha_composite(u,(x,y))
    a=np.array(out.filter(ImageFilter.GaussianBlur(.99))).astype(float)
    yz,xz=np.mgrid[0:height,0:width]
    noise=np.array(Image.fromarray(rng.uniform(41,239,(21,1664)).astype('B')).resize((width,height),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(1.28)))
    a[:,:,3]*=np.clip(rng.normal(.68,.096,(height,width))+.2*(noise/116-1.)+.06*np.sin(.81*yz),.08,.91)
    Image.fromarray(a.astype('B')).save(root/'assets'/'Surface'/('Armco_%d.png'%level))
if __name__=='__main__':
    for i in range(3):newmap(i)
