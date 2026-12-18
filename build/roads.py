"""Local metric road surface. X east, Y north, Z up.
Scene origin (357500, 5581500, 550) in ETRS89 / UTM zone 32N and DHHN.
s is chainage relative to the start of the mapped Karussell way.
d is the signed, horizontal distance to the left of the travel direction.
"""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
AS=ROOT/'assets'
def smooth(a,b,x):
    q=np.clip((x-a)/(b-a),0,1)
    return q*q*(3.-2.*q)
def norm(q):
    return q/np.maximum(1.e-10,np.linalg.norm(q,axis=-1,keepdims=True))
def bilinear(a,i,j):
    i=np.clip(i,0,a.shape[0]-1.00001)
    j=np.clip(j,0,a.shape[1]-1.00001)
    p=i.astype('i');q=j.astype('i')
    u=i-p;v=j-q
    return ((a[p,q]*(1-v)+a[p,q+1]*v)*(1-u)+(a[p+1,q]*(1-v)+a[p+1,q+1]*v)*u)
def field(a,s,begin,ds=.5):
    x=np.clip((np.asarray(s)-begin)/ds,0,len(a)-1.00001)
    i=x.astype('i')
    if a.ndim>1:return a[i]+(a[i+1]-a[i])*(x-i)[...,None]
    return a[i]+(a[i+1]-a[i])*(x-i)
def interp(x,points):
    return np.interp(x,*np.asarray(points).T)
class Sector:
    def __init__(self,name,archive=None):
        r=archive or np.load(AS/'Survey'/'Circuit.npz')
        self.name=name
        self.t=r[name+'_s']
        self.lo,self.hi=self.t[0],self.t[-1]
        self.rows=r[name+'_frame'].astype(float)
        self.heights=r[name+'_elev'].astype(float)
        self.ds=float(self.t[1]-self.lo)
        self.relief=r[name+'_sides'].astype(float)
        self.labels={'K':'Caracciola-Karussell','B':'Brünnchen','P':'Pflanzgarten • Sprunghügel'}[name]
    def get(self,t,i):
        return field(self.rows[:,i],t,self.lo,self.ds)
    def u(self,t):
        return norm(self.get(t,slice(2,4)))
    def w(self,t):
        return self.get(t,4)
    def rail(self,t,h):
        return self.get(t,5 if h>0 else 6)
    def k(self,t):
        return self.get(t,7)
    def xy(self,t,d=0):
        frame=field(self.rows,t,self.lo,self.ds)
        return frame[...,:2]+np.stack([-frame[...,3],frame[...,2]],axis=-1)*np.asarray(d)[...,None]
    def z(self,t,d=0):
        return bilinear(self.heights,(np.asarray(t)-self.lo)/self.ds,4*np.asarray(d)+48)
    def ground(self,t,d=0):
        return bilinear(self.relief,(np.asarray(t)-self.lo)/self.ds,np.asarray(d)*2+56)
    def xyz(self,t,d=0,h=0,ground=False):
        xy=self.xy(t,d)
        zz=(self.ground(t,d) if ground else self.z(t,d))+np.asarray(h)
        return np.stack(np.broadcast_arrays(xy[...,0],xy[...,1],zz),axis=-1)
    def bank(self,t,d=0):
        return np.arctan2(self.z(t,np.asarray(d)+.81)-self.z(t,np.asarray(d)-.81),1.62)
    def drain(self,t):
        return smooth(-3,14,t)*smooth(161,143,t) if self.name=='K' else np.zeros_like(t,dtype=float)
    def slabs(self,t):
        return (interp(t,[(-4,.52),(10,.1),(28,.54),(66,1.1),(101,1.44),(134,1.36),(154,.92)]),self.w(t)-.39)
# Actual intervals of painted kerb seen in the public orthophotography.
KERBS={
 'K':[(1,-207,-12),(-1,-119,-16),(-1,190,239),(-1,327,388)],
 'B':[(1,1890,1935),(-1,1944,2011),(1,2037,2142),(-1,2201,2283),(1,2284,2404),(-1,2404,2521),(1,2488,2593),(-1,2637,2689)],
 'P':[(1,2770,2832),(-1,2835,2860),(1,3043,3099),(-1,3135,3185),(1,3208,3294),(-1,3304,3459),(1,3503,3578),(1,3710,3749),(1,3767,3869),(-1,3914,4014),(1,4004,4078),(-1,4119,4190)]}
def kerb(t,segment,h):
    a=np.zeros_like(t,dtype=float)
    for sign,i,j in KERBS[segment]:
        if sign==h:a=np.maximum(a,smooth(i,i+3.2,t)*smooth(j,j-3.2,t))
    return a
def roadheight(sec,s,d):
    z=sec.z(s,d)
    w=sec.w(s)
    for h in (1,-1):
        t=np.clip((h*np.asarray(d)-w-.103)/.982,0,1)
        amount=kerb(s,sec.name,h)
        z=z+(.071*t+.013*np.sin(np.pi*t))*amount*smooth(1.64,1.04,h*np.asarray(d)-w)
    return z
def load():
    with np.load(AS/'Survey'/'Circuit.npz') as a:return {k:Sector(k,a) for k in ['K','B','P']}

