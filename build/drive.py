"""Build a racing line and a time-indexed set of poses. Run with NumPy
and SciPy outside of Blender. No simulation plug-in required in the .blend.
The tyre / suspension model is for animation, not a performance prediction.
"""
from roads import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from scipy.integrate import cumulative_trapezoid
from scipy.signal import lfilter
import os,csv,json
FPS=30
DURATION=30
TOTAL=FPS*DURATION
g=9.80665
# The first attack of the guitar is just after the three-beat lead-in.
def beat(n):
    return int(round((n+3)*FPS*60/140))
# frame windows are half-open, start frame zero.
BLOCKS=[('K',0,beat(16),-7),('B',beat(16),beat(40),2188),
        ('P',beat(40),beat(53),3057),('P',beat(53),TOTAL,3628)]
# Knots at the entry, apex and exit of the concrete channel. The rest
# of the circuit uses a bounded curvature minimisation in track coordinates.
def smooth(x0,x1,t):
 p=np.clip((t-x0)/(x1-x0),0.,1.)
 return p*p*(3.-2.*p)
def line(road):
    r=road
    t=r.t
    key=r.name
    ds=.5
    if key=='K':
        x,y=np.array([(-260,.4),(-176,-1.5),(-122,-2.03),(-78,-.73),(-39,-1.82),(-24,-.28),(-8,1.84),(1,2.23),(14,2.39),(31,2.68),(61,2.9),(91,2.92),(116,2.85),(137,2.78),(149,2.54),(159,1.10),(178,-1.56),(202,-1.48),(250,1.32),(285,-1.22),(340,-.66),(403,.35),(430,0)]).T
        return CubicSpline(x,y)(t)
    # The limit follows the width measured at the local white edge.
    # Use at most a few cm of kerb with the outside of a tyre.
    k=r.k(t)
    kt=gaussian_filter1d(k,16)
    ds=5 if key=='B' else 6
    nodes=np.linspace(r.lo,r.hi,1+round((r.hi-r.lo)/ds))
    offset=r.w(nodes)-.989
    d0=r.xy(nodes)
    n=r.u(nodes)[:,::-1]*[-1,1]
    # Derivatives with respect to chainage, normalized to roughly 5 m.
    a=np.eye(len(nodes))
    m2=np.diff(a,2,axis=0)
    m3=np.diff(a,3,axis=0)
    hess=m2.T@m2+1.45*m3.T@m3
    v=hess@d0
    hh=hess*(n@n.T)
    b=(v*n).sum(axis=1)
    reg=.00025
    target=np.zeros(len(nodes))
    wt=np.full(len(nodes),reg)
    # Give the car space to straighten at the crest. This is a soft
    # guide only. The optimiser enforces the same objective everywhere.
    if key=='P':
        for station,dx,weight in [(3184,-1.97,.00055),(3253,2.08,.00035),(3358,-1.85,.00045),(3745,1.97,.00016),(3795,1.21,.00012)]:
            x=np.exp(-.5*((nodes-station)/23)**2)
            target+=dx*x
            wt+=weight*x
    hh+=np.diag(wt)
    b=b-wt*target
    def loss(q):
        u=hh@q
        return .5*q@u+q@b,u+b
    q=minimize(loss,np.zeros(len(nodes)),jac=True,method='L-BFGS-B',bounds=list(zip(-offset,offset)),options={'ftol':1e-11,'maxiter':2800,'gtol':1e-7,'maxcor':30}).x
    fit=CubicSpline(nodes,q)(t)
    return gaussian_filter1d(np.clip(fit,-r.w(t)+.971,r.w(t)-.971),7.8)
def gauss(y,m):
 return gaussian_filter1d(y,m,axis=0,mode='nearest')
def different(x,t):
 return np.gradient(x,t,axis=0)
def fair(y,sigma):
 return 2*gauss(y,sigma)-gauss(y,sigma*1.41421356)
def profile(r):
    t=r.t
    L=line(r)
    xyz=r.xyz(t,L)
    xyz[:,2]=roadheight(r,t,L)
    xy=fair(xyz[:,:2],12 if r.name=='K' else 15)
    if r.name!='K':
        # Eliminate small overcorrections at individual survey nodes.
        along=r.u(t)
        L+=((xy-xyz[:,:2])*along[:,::-1]*[-1,1]).sum(axis=1)
        L=np.clip(L,-r.w(t)+.934,r.w(t)-.934)
        L=gauss(L,4)
    xyz=r.xyz(t,L)
    slope0=np.gradient(xyz[:,2],t)
    chain=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xyz,axis=0),axis=1))]
    tangent=norm(different(fair(xyz[:,:2],8),chain))
    yaw=np.unwrap(np.arctan2(tangent[:,1],tangent[:,0]))
    k=gauss(different(yaw,chain),6)
    slope=gauss(different(xyz[:,2],chain),6)
    kv=gauss(different(slope,chain),6)
    alpha=r.bank(t,L)
    # A production road car on warm road tyres. Grade, bank, the changing
    # vertical load over the crests and a combined-acceleration budget all
    # affect the forward and backward passes.
    mu=1.025
    bank=np.clip(np.tan(alpha)*-np.sign(k),-.10,.345)
    cap=np.sqrt(g*(mu+bank)/np.maximum(.0008,np.abs(k)*(1-mu*bank)-mu*np.clip(kv,-.0035,.0014)))
    cap=np.clip(cap,12.,69.5)
    v=np.minimum(cap,58.2)
    if r.name=='K':
        v=np.minimum(v,interp(t,[(-260,47),(-96,42),(-25,31),(4,23.3),(15,21.5),(61,21.3),(117,21.8),(148,22.99),(171,29.25),(222,39.8),(408,61.8)]))
    if r.name=='B':
        v=np.minimum(v,interp(t,[(1890,49),(2180,38.5),(2250,29.3),(2280,30),(2350,37.3),(2410,35.8),(2450,29),(2480,28.55),(2510,30.8),(2600,43.)]))
    if r.name=='P':
        v=np.minimum(v,interp(t,[(2700,50),(3000,44.5),(3080,47),(3145,50.9),(3190,52.0),(3208,51.45),(3227,48.69),(3235,47.64),(3245,47.5),(3252,47.24),(3260,46.3),(3360,36),(3470,44),(3590,45.5),(3742,48.05),(3757,47.28),(3810,54.1),(3910,48.),(4150,54.5)]))
    # A light car loses normal load over a crest. Reserve grip for the
    # actual lateral force in the banked road frame before applying torque.
    sn,cs=np.sin(alpha),np.cos(alpha)
    for _ in range(4):
        for forward in (False,True):
            step=1 if forward else -1
            for i in (range(len(v)-1) if forward else range(len(v)-1,0,-1)):
                n=i+step
                vv=v[i]**2
                zload=g+vv*kv[i]
                lateral=abs(k[i]*vv*cs[i]+sn[i]*zload)
                down=max(1.31,cs[i]*zload-vv*k[i]*sn[i]+.000215*vv)
                available=np.sqrt(max(.14,(mu*down)**2-lateral**2))
                drag=.000335*vv+.135
                if forward:
                    room=min(5.58,245./max(15.,v[i])-.00022*vv,available)-drag-g*slope[i]
                else:
                    room=min(8.70,available*.94)+drag+g*slope[i]
                v[n]=min(v[n],np.sqrt(max(70.,v[i]*v[i]+2*max(.35,room)*abs(chain[n]-chain[i]))))
    v=gauss(v,7.5)
    tm=cumulative_trapezoid(1/v,chain,initial=0)
    return dict(s=t,d=L,world=xyz,alpha=alpha,k=k,kv=kv,slope=slope,tangent=tangent,v=v,time=tm,dist=chain)
if __name__=='__main__':
    for name,r in load().items():
        a=profile(r)
        print(name,'GRIP',round(float(np.max(np.abs(a['k'])*a['v']**2)/g),3))
        for k,b,e,s0 in BLOCKS:
            if name!=k:continue
            z=np.interp(s0,a['s'],a['time'])+np.arange(b,e+1)/FPS-b/FPS
            ids=np.searchsorted(a['time'],z)
            print('times',b,e,'range',a['s'][ids[[0,-1]]],'speed',np.round(a['v'][ids][::30]*3.6,1),'d',np.round(a['d'][ids][::30],2))
            print('k',np.round(a['k'][ids][::30],3))
        np.savez(AS/'Survey'/(name+'_line.npz'),**a)

