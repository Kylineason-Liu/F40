"""Nordschleife • audio post. Run with system Python, scipy and ffmpeg.
48 kHz / 30 fps gives exactly 1,600 samples per picture. The underlying F40
recording and instrumental are credited in SOURCES.md, including licence links.
This is an authored film edit, not documentary sound recorded at these corners.
"""
from roads import *
import subprocess,sys,os,math,json,csv
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d,gaussian_filter1d
from scipy.interpolate import PchipInterpolator
from scipy.special import expit
from functools import lru_cache
from pathlib import Path
from math import pi
R=48000
N=30*R
A=ROOT/'assets/Audio'
SRC=A/'Sources'
OUT=Path(os.getenv('MIXDIR',str(A)))
OUT.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(26084169)
T=np.arange(N,dtype=float)/R
run=np.load(AS/'Run.npz')
lens=np.load(AS/'Lenses.npy')
f=(run['frame']-1)/30
cuts=np.flatnonzero(np.r_[True,np.diff(lens[:,1])!=0])
edits=np.r_[cuts,900]/30
assert len(lens)==900 and len(edits)==14
def read(name,duration=0):
    a=['ffmpeg','-v','error','-i',str(SRC/name)]
    if duration:a+=['-t',str(duration)]
    return np.frombuffer(subprocess.check_output(a+['-vn','-ac','2','-ar',str(R),'-f','f32le','-']),np.float32).reshape(-1,2).copy()
def write(fn,y,fmt='pcm_s24le'):
    assert y.shape==(N,2)and np.isfinite(y).all() and np.abs(y).max()<1.
    subprocess.run(['ffmpeg','-y','-v','error','-ar',str(R),'-ac','2','-f','f32le','-i','-','-c:a',fmt,'-ar',str(R),'-ac','2',str(OUT/fn)],input=y.astype('f').tobytes(),check=True)
def rms(y):return np.sqrt(np.mean(y*y)+1.e-15)
def db(y):return 20*np.log10(np.maximum(y,1.e-12))
def gain(level):return 10**(level*.05)
def unit(y):return y/rms(y)
def env(y,ms=20):return np.sqrt(np.maximum(2.e-10,uniform_filter1d(y*y,int(ms*R*.001),axis=0)))
def filt(y,k,kind='lowpass',order=2):
    return sosfilt(butter(order,k,btype=kind,fs=R,output='sos').astype('f'),y,axis=0)
def high(y,fc,n=2):return filt(y,fc,'highpass',n)
def band(y,lo,hi,n=2):return filt(y,[lo,hi],'bandpass',n)
def mono(y):return y.mean(axis=1) if y.ndim>1 else y
def stereo(y,p=0.,width=.8):
    m=mono(y)
    s=(y[:,0]-m)*width if y.ndim>1 else 0.
    return np.column_stack(((m+s)*np.sqrt(1.-p),(m-s)*np.sqrt(1.+p))).astype('f')
def sample(y,i):
    i=np.clip(i,0,len(y)-1.0001)
    j=i.astype(int)
    a=(i-j).astype('f')
    if y.ndim>1:a=a[:,None]
    return y[j]+(y[j+1]-y[j])*a
def proc(k):return np.interp(T,f,run[k]).astype('f')
def ramps(x,*p):return np.interp(x,*np.array(p).T).astype('f')
def balance(v,params):
    # Values in nearby shots are joined in the first 30-70 ms around an edit.
    xp=[];yp=[]
    for j,(a,b) in enumerate(zip(edits,edits[1:])):
        w,x=params[j] if isinstance(params[j],tuple)else (params[j],params[j])
        xp.extend((a+v,b-v));yp.extend((w,x))
    return np.interp(T,xp,yp).astype('f')
def timewin(a,b,rise=.15,fall=.15):
    return (smooth(a,a+rise,T)*smooth(b,b-fall,T)).astype('f')
def distance_track():
    at_f=np.array([np.interp(lens[:,0],run['frame'],p) for p in run['position'].T]).T
    d=np.linalg.norm(lens[:,2:5]-at_f,axis=1)
    stats=[]
    for j,(a,b) in enumerate(zip(cuts,np.r_[cuts[1:],900])):
        p=np.argmin(d[a:b])+a
        stats.append((j,a+1,b,p+1,round(p/30,5),round(float(d[p]),4)))
    with (OUT/'Mic_positions.csv').open('w',newline='')as f0:
        w=csv.writer(f0);w.writerow(('Shot index','Start','End','Pass frame','Seconds','Minimum distance m'));w.writerows(stats)
    return d
def motor_layer(y,times,pitches,order,variation,low=41,top=9700,perc=.99):
    """Pitch-synchronous excerpts from one continuous throttle sweep.
    Grain positions follow engine order. Correct small errors at the joins
    with a normalised correlation inside the overlap to avoid phasing.
    """
    a=np.array(times);f0=np.array(pitches)
    hz=PchipInterpolator(a,f0)
    buf=band(y,low,top)
    # Slightly favour the actual microphone closest to the exhaust.
    raw=.68*buf[:,0]+.32*buf[:,1]
    jump=1320
    pad=432
    taper=np.sin(np.arange(2*jump)*np.pi/(2*jump))**2
    combined=np.zeros(N+jump*3,'f')
    centres=np.arange(0,N+jump,jump)
    rp=engine_rpm[np.minimum(centres,N-1)]
    target=rp/60*order
    pos=np.interp(target,f0,a)
    flutter=gaussian_filter1d(rng.normal(0,1,len(pos)),4.7)
    wander=rng.normal(0,1,len(pos))*.24+np.sin(.8*centres/R+.31)*.5+flutter*2.7
    pos=np.clip(pos+variation*wander,a[0]+.028,a[-1]-.03)
    for k,center in enumerate(centres):
        speed=float(target[k]/hz(pos[k]))
        # Counteract the acceleration of the source excerpt.
        slope=float(hz(pos[k],1))/hz(pos[k])
        offset=np.arange(-jump-pad,jump+pad)*speed
        loc=pos[k]*R+offset-.5*offset*offset*slope/R
        excerpt=sample(raw,loc)
        region=excerpt[:jump+2*pad]
        if k:
            old=combined[center:center+jump]
            win=old*taper[:jump]
            corr=np.correlate(region.astype('d'),win,mode='valid')
            norm2=np.cumsum(np.r_[0.,region.astype('d')**2])
            corr/=np.sqrt(1e-5+norm2[jump:]-norm2[:-jump])
            corr-=.041*np.std(corr)*np.linspace(-1,1,len(corr))**2
            j=int(corr.argmax())
        else:j=pad
        excerpt=excerpt[j:j+2*jump]
        # Gentle level matching preserves attack detail and intake transients.
        strength=1./np.maximum(.052,rms(excerpt))**perc
        combined[center:center+2*jump]+=excerpt*taper*strength
    return unit(combined[jump:N+jump])
def addclip(dst,source,when,at,before,after,amount,rate=1.,fi=.075,fo=.12,pan=0,width=.74,scale=True):
    """Align the sound of the actual drive-by or transient to the picture."""
    i=max(0,round((when-before)*R));j=min(N,round((when+after)*R))
    at0=T[i:j]-when
    orig=sample(source,(at+at0*rate)*R)
    if scale:orig=unit(orig)
    m=amount*smooth(-before,fi-before,at0)*smooth(after,after-fo,at0)
    direction=pan if np.ndim(pan)==0 else np.asarray(pan)[i:j]
    dst[i:j]+=stereo(orig,direction,width)*m[:,None]
def airy(k):
    y=rng.standard_normal(k).astype('f')
    return y
def v8():
    # Equal-length pulls in the source have different dominant exhaust harmonics.
    # Couple either the bank order or the combined note to the running tachometer.
    A=motor_layer(rec,[32.45,32.7,32.9,33.2,33.52,33.76,34.14,34.42,34.70,35.,35.33],
                    [153,166,185,213,242,271,310,352,398,448,520],4.,.146,54,8530)
    B=motor_layer(rec,[36.12,36.31,36.5,36.81,37.01,37.2,37.4,37.65,37.81,38.08,38.29],
                    [177,189,205,232,258,284,310,344,366,397,422],4.,.095,70,12250)
    C=motor_layer(rec,[74.02,74.22,74.43,74.6,74.8,75.,75.21,75.39,75.58,75.87],
                    [130,138,158,180,200,222,241,267,290,323],2.,.071,46,6930)
    # Lower bank induction has a strong component at two crank orders, which
    # is prominent in the cabin on throttle lift.
    bank=.75*A+.53*C
    power=proc('pedal')
    vent=balance(.043,[.75,.85,.81,.9,.73,.68,.78,.69,1.,.64,.76,.78,.7])
    y=bank*(.71+.33*(1.-power))+B*(vent+.29*power)
    y=unit(y)
    # The low-frequency intake vibration follows the same crank phase as the recorded layers.
    cycles=np.cumsum(engine_rpm.astype('d')/(60*R))
    y+=.134*np.sin(cycles*2*pi+.83)+.054*np.sin(cycles*3*pi+.37)
    # Variations in load and pitch are small at steady throttle in the banking.
    flux=balance(.038,[1,.87,1.,1.14,.91,1.06,.91,.91,1.07,.94,1.,1.,.73])
    y*=flux*(.732+.464*power+.057*np.cos(T*9.127)-.32*proc('clutch'))
    return y.astype('f')

def prepare():
    global rec,engine_rpm,dist
    rec=read('F40.ogg')
    dist=distance_track()
    engine_rpm=proc('rpm')
    # The long, nearly constant profile in the banking includes a little
    # driveline compliance and a few small lifts between concrete slabs.
    engine_rpm*=1.+.0026*np.cos(2*pi*T*2.4)+.00115*np.sin(2*pi*T*8.37)+timewin(.015,5.73,.21,.46)*(.011*np.sin(T*5.72)+.0048*np.cos(T*10.7))

def microphones(motor):
    # Distance as a function of emission time. Solve arrival time = emission
    # time + range/speed of sound to get the Doppler shift at a trackside mic.
    dest=np.zeros((N,2),'f')
    tail=np.zeros_like(dest)
    energy=np.zeros(N,'f')
    windows=[(1.206,.93),(.39,.47),(.75,.85),(.97,.978),(.615,.805),(.98,1.14),(.95,.98),
             (.643,.57),(.961,.985),(1.2,1.43),(.72,.942),(.922,.95),(.64,.26)]
    pans=[(.117,.103),(-.225,-.038),(-.13,.211),(.12,-.035),(-.26,.2),(.164,.107),(-.174,.056),(-.34,.38),(.108,-.173),(.018,-.03),(.19,.012),(.085,-.21),(.38,-.4)]
    for k,(a,b) in enumerate(zip(edits,edits[1:])):
        idx=np.flatnonzero(lens[:,1]==k)
        near=idx[np.argmin(dist[idx])]/30
        wide=.052 if k!=12 else .091
        la=max(0,round((a-wide)*R));lb=min(N,round((b+wide)*R))
        t=T[la:lb]
        progress=np.clip((t-a)/(b-a),0.,1.)
        amp=np.interp(progress,[0,1],windows[k])
        pan=np.interp(progress,[0,1],pans[k])
        ii=idx/30.
        dom=np.interp(t,ii,dist[idx])
        emit=t
        if k in [4,7,10,12,1]:
            # A distant zoom follows the car visually without moving its microphone.
            delay=dist[idx]/343.
            start=ii[0]+delay[0];end=ii[-1]+delay[-1]
            emit=np.interp(t,ii+delay,ii)+np.minimum(0.,t-start)+np.maximum(0.,t-end)
            dom=np.interp(emit,ii,dist[idx])
            if k in (7,12):
                w=.25 if k==7 else .20
                turn=np.tanh((t-near-.026)/w)
                pan=turn*(.49 if k==7 else -.57)
                amp+=.562/(1+((t-near-.044)/.24)**2)
                amp*=1.-.71*smooth(.89,.18,np.abs(t-near))
            elif k in (4,10):amp*=np.clip((29/(dom+2.))**.23,.615,1.2)
            else:amp*=.864
        else:
            emit=t-dom/343.
        # Pad each montage source with its own motor before a cut. In particular
        # a distant microphone cannot hear the preceding shot at another corner.
        left=max(e for e in [0.,244/30,553/30,24.] if e<=a+.0001)
        right=min(e for e in [244/30,553/30,24.,30.] if e>=b-.0001)
        def fromt(d):
            x=emit-d
            x=np.maximum(x,2*left-x)
            x=np.minimum(x,2*right-.0001-x)
            return sample(motor,x*R)
        y=fromt(0)
        if k in (5,9):
            y=.81*filt(y,2663,order=3)+.272*filt(y,429)
            y+=.173*fromt(.0041)-.061*fromt(.0093)
        else:
            y=filt(y,[10500,3740,8750,11240,6200,2650,8160,8790,11630,2600,7600,9250,8310][k])
            # Distance removes progressively more exhaust fizz.
            mask=np.clip((dom-11)/110,0.,.74).astype('f')
            y=(1.-mask)*y+mask*filt(y,1600)
        outside=(.073 if k in (5,9)else .174 if k in (4,7,10,12,1) else .113)
        if k==1:outside=.326
        more=np.column_stack((.87*fromt(.0277)+.46*fromt(.0674)-.35*fromt(.1267),
                              .75*fromt(.0392)+.52*fromt(.0876)-.4*fromt(.1012)))
        reflections=outside*band(more,108,3425,2)
        w=amp*(smooth(a-wide,a+wide,t) if k else 1.)*(smooth(b+wide,b-wide,t) if k<12 else 1.)
        dest[la:lb]+=stereo(y,pan)*w[:,None]
        tail[la:lb]+=reflections*w[:,None]
        energy[la:lb]+=w
    np.maximum(energy,.091,out=energy)
    # Reverb taps are short in the trees. Long overhang belongs to the field recording.
    reverb=np.zeros_like(tail)
    for lag,level in [(.064,.059),(.139,.041),(.259,.028),(.407,.023),(.653,.009)]:
        n=round(lag*R)
        reverb[n:]+=level*dest[:-n,::-1]
    return dest+tail+band(reverb,155,3135),energy
def field():
    out=np.zeros((N,2),'f')
    ext=band(rec,48,13320)
    # Uninterrupted F40 recordings fill the close passes. Their natural echoes
    # take over as the tracking microphones leave the picture.
    addclip(out,ext,17.077,76.202,1.39,1.39,.827,.978,.86,.724,.42*np.tanh(5.84*(T-17.042)),.892)
    addclip(out,ext,27.817,86.282,1.361,2.193,.964,1.018,.78,.777,-.472*np.tanh(5.2*(T-27.82)),.948)
    addclip(out,ext,8.025,35.069,1.93,.467,.327,.914,.91,.38,.18)
    addclip(out,ext,20.491,38.202,2.132,.294,.358,1.01,.54,.24,-.14)
    # Short field perspective as the car crosses behind the Armco.
    addclip(out,ext,2.442,25.69,1.15,.684,.124,.772,.34,.38,-.146)
    addclip(out,ext,11.46,83.351,1.19,.217,.211,.94,.666,.223,.126)
    addclip(out,ext,26.54,84.836,1.38,.436,.261,.974,.424,.224,.145)
    addclip(out,ext,9.28,25.67,1.15,1.34,.151,.96,.611,.628,-.22)
    # Cover the tail of the long shifts with the sound of the opposite bank.
    addclip(out,ext,16.94,38.22,.6,.42,.136,.873,.411,.26,.095)
    # A distant decay hangs briefly in the trees on a camera change.
    return out
def gearbox():
    out=np.zeros((N,2),'f')
    # The lever hits both detents. Air release and overrun are taken from the
    # original recording. Very short steel resonances and a muted mechanical
    # impact are foley to make the gate audible on the interior cut.
    xs=high(rec,2400)
    for i,(t,up,level)in enumerate([(244/30+.58,False,.36),(244/30+4.68,True,1.13),(244/30+7.69,False,.57),(553/30+2.11,True,.93),(553/30+4.34,False,.59),(25.48,True,.71)]):
        addclip(out,xs,t-.003,38.655,.106,.37,.071*level,1.02+.032*i,.09,.301,.14)
        for q,lag in enumerate((-.112,.109)):
            a=round((t+lag)*R);b=a+int(.135*R)
            tau=T[a:b]-T[a]
            f0=[197.,126.][q]
            knock=np.exp(-tau*86)*np.sin(2*pi*tau*f0)*1.25+.72*np.exp(-tau*48)*np.sin(2*pi*tau*781.6)
            trash=band(airy(len(tau)),325,8455)
            knock+=np.exp(-tau*268)*trash*3.81
            knock+=.518*np.exp(-tau*45)*np.sin(2*pi*tau*(2011 if q else 2676))
            knock*=level*(.63 if q else .423)
            out[a:b]+=stereo(knock,.27)
        if not up:addclip(out,rec,t+.174,39.634,.12,.24,.142*level,.931+.07*i,.051,.17,.073)
    return out
def terrain_sound():
    # The construction joints are spaced by the same 3.62 m unit used by
    # the model. The four tyre positions are the baked wheel contact samples.
    y=np.zeros((N,2),'f')
    sr=np.load(AS/'Survey/Circuit.npz')
    road=Sector('K',sr)
    s,d=run['tyre_s'],run['tyre_d']
    a,b=road.slabs(s)
    active=(s>=-.7)&(s<152.4)&(d>a)&(d<b)&(run['part'][:,None]==0)
    raw=(s+.13+np.deg2rad(6)*np.cos((s-1.)*.073)*d)/3.62
    xh=np.arange(round(R*.112))/R
    for j in range(4):
        z=raw[:,j]
        for i in np.flatnonzero((np.floor(z[1:])>np.floor(z[:-1]))&active[:-1,j]):
            dt=(np.ceil(z[i])-z[i])/(z[i+1]-z[i])
            when=f[i]+dt*(f[i+1]-f[i])
            if when<=0:continue
            center=round((when+.006)*R)
            thud=(np.exp(-65*xh)*np.sin(2*pi*rng.uniform(76,94)*xh)+.51*np.exp(-120*xh)*np.sin(2*pi*187*xh))
            thud+=1.13*np.exp(-221*xh)*airy(len(xh))
            y[center:center+len(xh)]+=stereo(thud*.562*rng.uniform(.55,1.36),-.23 if j%2==0 else .23)
    hits=band(y,45,4321)
    # Broadband wind, tyre texture and low tunnel-like cabin pressure.
    speed=proc('speed');g=proc('load')
    lat=np.abs(proc('lat'))
    rough=unit(band(airy((N,2)),81,536))
    rush=unit(band(airy((N,2)),37,1419))
    grit=unit(band(airy((N,2)),1247,7927))
    hits+=rough*(.031+.03*np.clip(g,.25,1.8)+.023*proc('brake'))[:,None]
    hits+=(.069*rush+.026*grit)*((speed/37)**1.61)[:,None]
    scrub=np.clip((lat-6.17)/5.61,0.,1.0)
    voice=.883*np.sin(2*pi*np.cumsum((714.+speed*7.4+lat*6.3+23.*np.sin(23*T)) /R))
    voice+=.4*np.sin(2*pi*np.cumsum((961+speed*8.238+g*71.+13*np.sin(31*T))/R))
    hiss=unit(band(airy((N,2)),894,1870))
    hits+=scrub[:,None]*(hiss*.026+stereo(voice,-.136)*.039)
    hits*=balance(.065,[2.13,.31,1.42,1.28,.60,1.36,1.31,1.3,1.45,1.26,.71,1.25,1.2])[:,None]
    # A small amount of location sound under the wide and aerial shots.
    rec0=high(rec,174)
    for a,b,d0 in [(1.34,3.01,12.99),(8.05,11.67,45.71),(15.89,18.46,29.83),(22.22,24.06,65.21)]:
        addclip(hits,rec0,a,d0,0.,b-a,.078,1.,.16,.268,0,.95)
    return hits

def score():
    song=read('HiFiBrutality.mp3')
    # Keep the original pickup and the drum fill. Cut to the matching power
    # chord at the end of the track on the downbeat at 28.714 s.
    x=song[:N].copy()
    onset=28.714
    j=round((onset-.097)*R)
    k=j+round((232*60/140)*R)
    mix=smooth(onset-.079,onset-.011,T[j:])[:,None]
    x[j:]=x[j:]*(1.-mix)+mix*song[k:k+len(mix)]
    x=high(x,44)
    x=unit(x)
    # Create space for the engine fundamentals at the centre without thinning
    # the guitars panned out to the sides.
    y=mono(x)
    x-=.219*band(y,139,739)[:,None]
    levels=balance(.154,[.51,.889,.781,.748,.801,.545,.716,.787,.815,.562,.76,.749,.759])
    levels*=1.-.315*timewin(16.32,17.7,.41,.47)-.364*timewin(27.01,28.497,.432,.453)
    levels*=smooth(29.992,29.052,T)
    return stereo(x,0,1.082)*levels[:,None]
def measure(y):
    import re
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ac','2','-ar',str(R),'-i','-','-af','ebur128=peak=true','-f','null','-'],input=y.astype('f').tobytes(),capture_output=True,check=True)
    txt=p.stderr.decode().rsplit('Summary:',1)[1]
    return float(re.search(r'I:\s*([\d.\-]+) LUFS',txt).group(1)),float(re.search(r'Peak:\s*([\d.\-]+) dBFS',txt).group(1))
def limit(master,stem):
    from scipy.ndimage import maximum_filter1d
    end=(smooth(0,.013,T)*smooth(29.996,29.571,T)).astype('f')
    volume=gain(-14.4-measure(master)[0])
    wave=master*end[:,None]*volume
    # Slow line compression, then a short linked peak limiter with lookahead.
    w=np.maximum(.001,env(wave,75).mean(1))
    x=np.minimum(1.,(.176/w)**.408)
    y=filt(x,19,order=1)
    db0=-14.5-measure(wave*y[:,None])[0]
    y*=gain(db0)
    est=np.maximum(.001,maximum_filter1d(np.max(np.abs(wave*y[:,None]),axis=1),size=1191))
    limiter=np.minimum(1.,.826/est)
    limiter=uniform_filter1d(uniform_filter1d(limiter,646),350)
    curve=end*volume*y*limiter
    out=wave*(y*limiter)[:,None]
    lufs,peak=measure(out)
    curve*=gain(min(-1.44-peak,-14.53-lufs))
    final=master*curve[:,None]
    print('Master',*measure(final),'LUFS and dBTP','max limit reduction',round(float(-db(limiter.min())),2),flush=True)
    return final,{k:v*curve[:,None] for k,v in stem.items()}
def main():
    prepare()
    print('Mic positions',dist.min(),dist.max(),flush=True)
    v=v8()
    engine,amp=microphones(v)
    room=field()
    effects=gearbox()+terrain_sound()
    music=score()
    parts={'01-Motor':high(engine,32),'02-Trackside':high(room,34),'03-Road-and-gearbox':high(effects,32),'04-Guitars':high(music,31)}
    if os.getenv('SAVE_RAW'):
        for name,x in parts.items():np.save(OUT/(name+'.npy'),x)
    master=sum(parts.values())
    mix,stems=limit(master,parts)
    write('Mix.wav',mix)
    for k,x in stems.items():
        print(k,round(float(db(rms(x))),2),round(float(db(np.abs(x).max())),1),flush=True)
        write(k+'.wav',x)
    print('Null test',np.abs(sum(stems.values())-mix).max(),'seconds',len(mix)/R)
    with open(OUT/'Levels.csv','w',newline='')as f0:
        w=csv.writer(f0);w.writerow(('t_start_s','RMS dBFS','Peak dBFS',*(k+' dBFS' for k in stems)))
        for k in range(60):
            h=slice(k*(R//2),(k+1)*(R//2))
            w.writerow((k*.5,round(float(db(rms(mix[h]))),2),round(float(db(np.max(np.abs(mix[h])))),2),*[round(float(db(rms(v[h]))),2) for v in stems.values()]))
if __name__=='__main__':main()

