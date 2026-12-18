"""Build an offline, dependency-free screening room from the shot list,
the actual tyre scans, and the 120 Hz animation samples. MP4 is a sibling file.
Requires Python, numpy and ffmpeg. The movie itself is never re-encoded here.
"""
import json,base64,csv,os,subprocess,sys
from pathlib import Path
import numpy as np
B=Path(__file__).resolve().parent
R=B.parent
C=R/'output/Checks'
# Exported photographs are separate from the MP4 so a stopped page can
# browse shots on an unmounted media drive or a slow disk.
NAMES=['Speedline','Caracciola','Banking','Exit','Approach','Gearshift','Brunnchen','Apex','Trees','Cockpit','Compression','Sprunghugel','Bellof']
ANCHOR=[17,61,138,194,307,385,449,506,584,647,695,781,864]
LABELS=['左前轮','俯瞰入弯','弯道横移','出弯追拍','坡顶长焦','换挡特写','低位迎拍','弯心摇摄','侧后跟拍','驾驶席','谷底长焦','林间迎拍','驶向远坡']
def read(name):
    with (C/name).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def jpg(path,w):
    if not path.is_file():return ''
    cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','2','-i',str(path),'-vf','scale='+str(w)+':-2:flags=lanczos',
        '-frames:v','1','-threads','2','-q:v','3','-pix_fmt','yuvj420p','-f','mjpeg','-']
    return 'data:image/jpeg;base64,'+base64.b64encode(subprocess.check_output(cmd)).decode('ascii')
def build(dst):
    shots=read('Shots.csv')
    run=read('Run.csv')
    wheels=read('Steering.csv')
    assert len(shots)==13 and len(run)==len(wheels)==900
    take=np.load(R/'assets'/'Run.npz')
    eye=np.load(R/'assets'/'Lenses.npy')
    idx=np.flatnonzero(np.abs(take['frame']-np.rint(take['frame']))<1.e-5)
    n=len(idx)
    assert n==900
    spans=[]
    tests=Path(os.getenv('TEST_STILLS','')) if os.getenv('TEST_STILLS') else None
    art=[]
    rec=[]
    for j,key in enumerate(NAMES):
        r=shots[j]
        path=f'Views/Track/{j+1:02d}-{key}.png'
        src=R/'output'/path
        if not src.is_file() and tests is not None:
            opt=sorted(tests.glob('NS_????.png'))
            src=min(opt,key=lambda p:abs(int(p.stem[-4:])-ANCHOR[j]))
        if not src.is_file():raise FileNotFoundError(src)
        first=int(r['First frame'])
        last=int(r['Last frame'])
        assert first<=ANCHOR[j]<=last
        assert (eye[first-1:last,1]==j).all()
        art.append(jpg(src,288))
        spans.append(dict(n=j+1,title=LABELS[j],name=key,first=first,last=last,src=path,reference=ANCHOR[j]))
    pts=[]
    for k in range(4):
        rows=np.where(take['part'][idx]==k)[0]
        a=rows.min();b=rows.max()+1
        p=take['position'][idx[a:b],:2].copy()
        p[:,1]*=-1.
        size=np.ptp(p,axis=0)
        sc=min(212/max(1.,size[0]),111/max(1.,size[1]))
        p=(p-.5*(p.min(axis=0)+p.max(axis=0)))*sc+[120,69]
        pts+=np.round(p,2).tolist()
    assert len(pts)==900
    for j,(r,w,i) in enumerate(zip(run,wheels,idx)):
        assert int(w['Frame'])==int(r['Frame'])==int(eye[j,0])==int(take['frame'][i])==j+1
        rec.append([int(eye[j,1]),int(take['part'][i]),round(float(r['Speed km/h']),1),int(r['rpm']),int(r['Gear']),round(float(w['FL deg']),3),
                    round(float(w['FR deg']),3),round(float(w['Handwheel deg']),2),*pts[j],round(float(eye[j,9]),1),
                    round(float(r['Bank deg']),1)])
    data={'stills':art,'shots':spans,'frames':rec}
    page=(B/'screening.html.in').read_text()
    assert page.count('___DATA___')==1
    dst.write_text(page.replace('___DATA___',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
    print('Screening room',dst,len(data['frames']),len(art),dst.stat().st_size)
if __name__=='__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R/'output/index.html')
