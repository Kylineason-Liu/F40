"""Place the two genuine Cycles renders on the same time line.
Run outside Blender with Pillow and ffmpeg installed. No motion synthesis.
FRAMES contains Before and FrontMotion, each with F000.png ... F287.png
and motion.json. RESULT_DIR defaults to build/Vehicle/Motion. Both paths can be
absolute or relative to Build. The typography uses system fonts on macOS.
"""
import json
import os
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / os.getenv('FRAMES', 'Motion')
DEST = BASE / os.getenv('RESULT_DIR', 'Motion')
FONTS = Path('/System/Library/Fonts')
COLS = ('Before', 'FrontMotion')
WIDTH, HEIGHT = 1920, 860
PALE, SOFT = '#f1f4f7', '#aab5c0'
TEAL, RED, RULE = '#78e0d6', '#f25243', '#35404b'


@lru_cache(maxsize=16)
def font(size, style):
    if style == 'mono':
        return ImageFont.truetype(str(FONTS / 'Menlo.ttc'), size)
    if style == 'latin':
        return ImageFont.truetype(str(FONTS / 'Supplemental/Arial Bold.ttf'), size)
    return ImageFont.truetype(str(FONTS / 'Hiragino Sans GB.ttc'), size, index=int(style == 'bold'))


def inspect_takes():
    logs = [json.loads((ROOT / k / 'motion.json').read_text()) for k in COLS]
    a, b = logs
    for key in ['fps', 'cut_at', 'poses']:
        if a[key] != b[key]:
            raise ValueError('Different camera settings or frame count: ' + key)
    if a['fps'] != 24 or a['cut_at'] != 120 or len(a['poses']) != 288:
        raise ValueError('Expected a 120-frame shot and a 168-frame shot at 24 fps')
    for index, pose in enumerate(a['poses']):
        if pose['frame'] != index:
            raise ValueError('Non-consecutive frame numbers')
        for folder in COLS:
            p = ROOT / folder / f'F{index:03d}.png'
            if not p.is_file():
                raise FileNotFoundError(p)
    return a['poses']


def frame(pose):
    i = pose['frame']
    phase = 0 if i < 120 else 1 if i < 220 else 2
    title, short, note = [
        ('灯罩内的固定灯', '灯面朝向', '银灯上缘接近横向，橙灯向翼子板一端稍微后收。'),
        ('两侧小进气口', '正面过渡', '看靠近中央格栅的红色内壁，弧面从前围延伸到护网。'),
        ('前围与中央格栅', '侧面轮廓', '沿黑色饰条前端向下看，比较进气口与前唇之间的落差。')
    ][phase]
    canvas = Image.new('RGB', (WIDTH, HEIGHT), '#10151b')
    draw = ImageDraw.Draw(canvas)

    def label(x, y, content, size=23, color=PALE, style='cn', anchor='lm'):
        draw.text((x,y), content, font=font(size,style), anchor=anchor, fill=color)

    for x in (29,45,61):
        draw.polygon([(x+9,32),(x+18,32),(x+7,63),(x-2,63)], fill=RED)
    label(103,48,'F40    /    ATELIER',27,PALE,'latin')
    draw.line((387,27,387,68), fill=RULE, width=2)
    label(427,46,title,36,PALE,'bold')
    label(1887,50,f'0{phase+1}   /   03',22,SOFT,'mono','rm')
    if i < 120:
        name, angle = '拍摄俯角', pose['elevation']
    else:
        name, angle = '相机方位', pose['azimuth']
    label(1344,47,name,22,SOFT)
    label(1598,48,f'{angle:.1f}°',34,PALE,'mono','rm')
    draw.line((24,91,1895,91), fill=RULE, width=2)
    for j, folder in enumerate(COLS):
        x=24+944*j
        accent=SOFT if j==0 else TEAL
        label(x+6,124,'上版模型' if j==0 else '本次修订',27,accent,'bold')
        label(x+921,126,'BEFORE' if j==0 else 'CURRENT',19,accent,'mono','rm')
        with Image.open(ROOT / folder / f'F{i:03d}.png') as im:
            if im.size!=(1600,1000) or im.info.get('Camera')!='Front sweep':
                raise ValueError('Unexpected image size or camera at frame '+str(i))
            canvas.paste(im.convert('RGB').resize((928,580), Image.Resampling.LANCZOS),(x,158))
    label(31,790,short,25,PALE,'bold')
    label(172,790,note,23,SOFT)
    label(1889,791,f'{i/24:05.2f} s   /   12.00 s',22,SOFT,'mono','rm')
    for a,b in [(0,120),(120,220),(220,288)]:
        l=24+round(1872*a/288)
        r=24+round(1872*b/288)-5
        draw.rectangle((l,837,r,840),fill=RULE)
        if i>=a:
            edge=min(r,l+round((i+1-a)*(r-l)/(b-a)))
            draw.rectangle((l,837,edge,840),fill=TEAL if i>=b else RED)
    return canvas


def main():
    exe=shutil.which('ffmpeg')
    if not exe:
        raise FileNotFoundError('ffmpeg')
    poses=inspect_takes()
    DEST.mkdir(parents=True,exist_ok=True)
    output=DEST/'FrontComparison.mp4'
    pending=DEST/'FrontComparison.partial.mp4'
    if pending.exists() or output.exists():
        raise FileExistsError('Choose a new RESULT_DIR to preserve existing results.')
    args=[exe,'-nostdin','-n','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s:v',f'{WIDTH}x{HEIGHT}',
          '-framerate','24','-i','-','-an','-c:v','libx264','-threads','4','-preset','slow','-crf','14',
          '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709',
          '-colorspace','bt709','-color_trc','iec61966-2-1','-color_primaries','bt709',
          '-movflags','+faststart','-metadata','title=F40 | Fixed lamps and front apron | Before and after',str(pending)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        try:
            for pose in poses:
                proc.stdin.write(frame(pose).tobytes())
        finally:
            proc.stdin.close()
        code=proc.wait()
        if code:
            raise subprocess.CalledProcessError(code,args)
    pending.replace(output)
    print(output)


if __name__=='__main__':
    main()
