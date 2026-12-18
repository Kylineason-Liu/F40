"""Encode the A/B proof from two sequences of actual Blender camera views."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os,math,subprocess,shutil
import numpy as np
from scipy.interpolate import CubicSpline
import ast
from functools import lru_cache

here=Path(__file__).resolve().parent
BASE=here.parent
folder=BASE / os.getenv('FRAMES','Motion')
out=BASE / os.getenv('RESULT_DIR','Motion')
fontdir=Path('/System/Library/Fonts')
@lru_cache(maxsize=50)
def font(size,kind='cn'):
    if kind=='mono':return ImageFont.truetype(str(fontdir/'Menlo.ttc'),size)
    if kind=='latin':return ImageFont.truetype(str(fontdir/'Supplemental/Arial Bold.ttf'),size)
    return ImageFont.truetype(str(fontdir/'Hiragino Sans GB.ttc'),size,index=int(kind=='bold'))
a=ast.parse((BASE/'foredeck_motion.py').read_text())
values={n.targets[0].id:ast.literal_eval(n.value) for n in a.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('ACT','TOTAL','CAMERA_PATH')}
act=values['ACT'];total=values['TOTAL']
cam=np.array(values['CAMERA_PATH'])
xs=CubicSpline(cam[:,0],cam[:,1:],axis=0,bc_type='natural')
accent='#fc5847';paper='#f2f5f7';muted='#a3afbb';ink='#0f141a';line='#34404c';teal='#66e4e9'
def draw(d,x,y,words,size=25,color=paper,face='cn',anchor='lm'):
    d.text((x,y),words,font=font(size,face),anchor=anchor,fill=color)
def background():
    a=Image.new('RGB',(1920,836),ink)
    d=ImageDraw.Draw(a)
    for j in (0,1,2):
        x=31+16*j
        d.polygon([(x+8,38),(x+17,38),(x+6,66),(x-3,66)],fill=accent)
    draw(d,105,52,'F40    /    ATELIER',26,paper,'latin')
    d.line((386,31,386,75),fill=line,width=2)
    draw(d,425,52,'前鼻与前盖',36,paper,'bold')
    draw(d,653,54,'同机位动态对照',24,muted)
    d.line((24,98,1896,98),fill=line,width=2)
    for j,(title,num) in enumerate([('截图版','A'),('修订版','B')]):
        x=24+j*944
        draw(d,x+7,136,num,22,teal if j else muted,'mono')
        draw(d,x+44,135,title,25,paper,'bold')
    return a
bg=background()
def sheet(i):
    normal=i<act
    t=(1-math.cos(math.pi*i/(act-1)))*.5 if normal else 1.-.70*(1-math.cos(math.pi*(i-act)/(total-act-1)))*.5
    az,el,*v=xs(t)
    a=bg.copy()
    for j,side in enumerate(('old','new')):
        p=folder/side/('F%03d.png'%i)
        with Image.open(p) as im:
            im=im.convert('RGB')
            assert im.width*5==im.height*8, (i,side,im.size)
            if im.size!=(928,580): im=im.resize((928,580),Image.Resampling.LANCZOS)
            a.paste(im,(24+j*944,167))
    d=ImageDraw.Draw(a)
    for k,(xx,label,val) in enumerate([(1391,'方位',az),(1657,'仰角',el)]):
        draw(d,xx,53,label,22,muted)
        draw(d,xx+216,54,('%4.1f'%val)+'°',34,paper,'mono','rm')
    draw(d,32,790,'正常车漆' if normal else '反射条纹',23,paper,'bold')
    draw(d,178,790,'沿灯罩、翻灯盖和前轮拱观察高光走向' if normal else '观察条纹经过前盖中央和两侧折线时的变化',21,muted)
    for j,angle in enumerate((90,60,30,0)):
        x=1350+j*164
        draw(d,x,791,str(angle)+'°',19,muted,'mono','mm')
    x=1350+(90-az)*164/30
    d.line((1350,767,1842,767),fill=line,width=2)
    d.ellipse((x-6,761,x+6,773),fill=accent if normal else teal)
    return a
def video():
    ff=shutil.which('ffmpeg')
    if not ff:raise FileNotFoundError('This standalone tool needs ffmpeg.')
    if (out/'Foredeck.mp4').exists():
        raise FileExistsError('Use a new RESULT_DIR to preserve the existing video.')
    out.mkdir(exist_ok=True,parents=True)
    for side in ('old','new'):
        for i in range(total):
            p=folder/side/('F%03d.png'%i)
            if not p.exists():raise FileNotFoundError(str(p))
    tmp=out/'Foredeck.in-progress.mp4'
    cmd=[ff,'-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-s:v','1920x836','-framerate','24','-i','-',
         '-an','-c:v','libx264','-threads','4','-preset','slow','-crf','15','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',
         '-metadata','title=F40 | Foredeck continuity study',str(tmp)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(total):
            f=sheet(i)
            proc.stdin.write(f.tobytes())
    finally:
        proc.stdin.close()
    assert proc.wait()==0
    tmp.replace(out/'Foredeck.mp4')
if __name__=='__main__':
    video()
    print(out/'Foredeck.mp4')
