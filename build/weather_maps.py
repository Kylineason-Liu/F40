"""Seamless, deterministic material data. No photographs or baked lighting.
Rebuild with system Python, NumPy, SciPy and ffmpeg if a pattern changes.
Channels are linear data, not RGB albedo.
"""
from pathlib import Path
import numpy as np, subprocess
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[1]/'assets'/'Stock'
rng=np.random.default_rng(2884785)
def write(name,*channels):
    h,w=channels[0].shape
    buf=np.stack([np.rint(np.clip(q,0.,1.)*255).astype('u1')for q in channels],-1)
    assert buf.shape==(h,w,3)
    with (ROOT/(name+'.png')).open('wb')as dest:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
                '-i','-','-frames:v','1','-compression_level','6','-c:v','png','-pix_fmt','rgb24','-threads','3','-f','image2pipe','-'],
                input=buf.tobytes(),check=True,stdout=dest)
    print(name,w,h,'mu / sigma',np.round(buf.mean((0,1)),1),np.round(buf.std((0,1)),1),flush=True)
def blur(a,r):
    return gaussian_filter(a,r,mode='wrap')
def norm(a):
    return (a-a.mean())/(a.std()+1.e-6)
def field(n,scale,skew=1.,angle=0):
    # Enforce the same boundary values and slopes on both edges.
    n1,n2=max(3,round(n/scale)),max(3,round(n/(skew*scale)))
    a=rng.standard_normal((n1,n2),dtype='f')
    yy,xx=np.indices((n,n),dtype='f')
    xx=xx*n2/n;yy=yy*n1/n
    if angle:xx+=angle*yy*n2/n1
    return norm(map_coordinates(a,[yy,xx],order=1 if scale<=1.5 else 3,mode='grid-wrap'))
def flecks(n,density,radius,stretch=1.,scatter=.73):
    # Irregularly elliptical deposits. Small particles outnumber large ones.
    count=round(n*n*density)
    a=np.zeros((n,n),dtype='f')
    u=rng.uniform(0,n,count);v=rng.uniform(0,n,count)
    r=np.minimum(3.8,rng.lognormal(-.42,scatter,count))*radius
    orientation=rng.uniform(-np.pi*.5,np.pi*.5,count)/stretch
    co=np.cos(orientation);si=np.sin(orientation)
    force=rng.uniform(.31,1.,count)**.66
    for a0,a1 in [(0,.7),(.7,1.8),(1.8,3.9)]:
        k=np.flatnonzero((r>=a0*radius)&(r<a1*radius))
        ng=max(1,round(a1*radius*1.39*stretch))
        for j in range(-ng,ng+1):
            z=np.floor(v[k]).astype(int)+j
            dz=z-v[k]
            for i in range(-ng,ng+1):
                x=np.floor(u[k]).astype(int)+i
                dx=x-u[k]
                r2=((dx*co[k]+dz*si[k])/stretch)**2+(-dx*si[k]+dz*co[k])**2
                d=force[k]*np.clip((r[k]**2-r2+.37)/(.39+r[k]*.83),0.,1.)
                np.maximum.at(a,(z%n,x%n),d.astype('f'))
    return a
def finish(n=2048):
    # About 0.96 m on the car. A hint of twill under the pigmented finish.
    y,x=np.indices((n,n),dtype='f')
    t=np.float32(2*np.pi*244/n)
    u=(x+y+.52*field(n,42)+2.09*field(n,270))*t
    v=(x-y+.69*field(n,51)+2.32*field(n,291))*t
    height=.5+.153*(np.sin(u)*np.cos(.5*v)+np.sin(v)*np.cos(.5*u))
    height+=.066*np.sin(u*2)+.068*np.sin(v*2)+.086*field(n,2.4)
    haze=.5+.106*field(n,69.,3.)+.088*field(n,12.,5.)+.064*field(n,3.7,3.6)+.061*field(n,1.08)
    road=flecks(n,.0103,.932,1.45)
    road=np.maximum(road,flecks(n,.000192,2.4,1.33))
    road=blur(road,.361)*(.881+.149*field(n,53.))
    write('Lacquer',haze,height,road)
def asphalt(n=2048):
    # 6.3 m tile. Repeated contact along the positive u axis carries a
    # heterogeneous mix of tiny aggregate, scattered rubber and tar lines.
    a=norm(.71*field(n,7.,2.6)+.51*field(n,31.,3.3)+.51*field(n,114.,1.37)+.63*field(n,2.44))
    grains=field(n,1.15)
    v=.538+.104*grains+.088*a+.061*field(n,7.8)+.041*field(n,1.57,6.45)
    rubber=flecks(n,.00414,1.42,1.51)*np.clip(.52+.336*a,0.,1.)
    rubber+=.36*np.clip(-v*4.7+1.222,0.,1.)
    # Hairline repairs with two widths and occasional broken, frayed edges.
    r=field(n,320.,1.64)
    crack=np.minimum(np.abs(r+.085*field(n,61.)+.053*field(n,28.)+.016*field(n,5.)),2.)
    crack*=.61+.39*np.clip(a+.89,0,1)
    interrupted=expit(-a*.531+field(n,119)*1.44-.366)
    tar=interrupted*(.68*np.exp(-(crack/.0182)**2)+.24*np.exp(-(crack/.0533)**2))
    scuff=field(n,2.4,13.5)+.62*field(n,11.,7.8)+.73*field(n,54.,6.44)
    rubber=np.maximum(rubber,tar)+.137*np.clip(1.2*scuff-1.459,0.,1)
    write('Aggregate',v,.51+.131*a+.038*grains,rubber)
def trim(n=1536):
    # Material nap, small flecks and rubbed fibres in the cabin.
    f=field(n,1.6)+.53*field(n,2.9,3.6)+.22*field(n,7.,1.9)
    a=norm(field(n,17.3,1.27)+.681*field(n,63.)+.506*field(n,4.7))
    worn=.114*f+.5+.105*a
    fluff=flecks(n,.0083,.741,1.25)
    trims=flecks(n,.0027,.66,4.9,.41)
    hair=.1*field(n,2.,1.5)+.052*field(n,1.18)+.47+.087*field(n,14.)
    write('Lint',worn,hair,np.maximum(trims*.664,fluff))
if __name__=='__main__':
    finish()
    asphalt()
    trim()

