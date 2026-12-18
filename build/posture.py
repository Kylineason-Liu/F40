"""Two rigid bone segments per leg. Driver local space, measured in millimetres.
The lengths are an assumed adult fit for this bucket. Knees are solved from
pelvis and ankle locations. Only the garment bridges the patella.
"""
import numpy as np
from math import pi
FEMUR=426.
TIBIA=357.
N=92
def unit(q):
    return q/np.maximum(1.e-10,np.linalg.norm(q,axis=-1,keepdims=True))
def ease(t):
    t=np.minimum(1.,np.maximum(0.,t))
    return t*t*(3.-2.*t)
def bones(side):
    hip=np.array([80.,367.+side*87.,-132.])
    ankle=np.array([793.,431.,-222.]) if side>0 else np.array([791.,224.,-220.])
    y=460. if side>0 else 291.
    p=ankle[::2]-hip[::2]
    r=np.linalg.norm(p)
    e=p/r
    bend=np.array([-e[1],e[0]])
    a=FEMUR**2-(hip[1]-y)**2
    b=TIBIA**2-(ankle[1]-y)**2
    along=(a-b+r*r)*.5/r
    x,z=hip[::2]+e*along+bend*np.sqrt(a-along**2)
    knee=np.array([x,y,z])
    assert abs(np.linalg.norm(knee-hip)-FEMUR)<1e-6
    assert abs(np.linalg.norm(ankle-knee)-TIBIA)<1e-6
    return hip,knee,ankle
def profile(q,samples):
    # Monotone, C1 cubic between cloth sections without radius overshoot.
    a=np.array(samples)
    x=a[:,0]; y=a[:,1:]
    dx=np.diff(x)[:,None]
    sec=np.diff(y,axis=0)/dx
    slope=np.zeros_like(y)
    v=sec[1:];u=sec[:-1]
    slope[1:-1]=np.divide(2*u*v,u+v,out=np.zeros_like(v),where=u*v>0)
    slope[0]=sec[0];slope[-1]=sec[-1]
    j=np.clip(np.searchsorted(x,q)-1,0,len(x)-2)
    f=np.clip((q[:,None]-x[j,None])/dx[j],0.,1.)
    return y[j]+(y[j+1]-y[j])*ease(f)+dx[j]*f*(1-f)*((1-f)*slope[j]-f*slope[j+1])
def skin(side):
    hip,knee,ankle=bones(side)
    u=unit(knee-hip); v=unit(ankle-knee)
    s=np.linspace(-53.,FEMUR+TIBIA+29.,222)
    # The outside seam runs over a single continuous kneecap. The femur
    # itself is never bowed. Average the two tangents only at that joint.
    w=52.
    q=s[:,None]-FEMUR
    f=np.clip((q+w)/(2*w),0.,1.)
    arc=np.where(q>w,q,2*w*f**3*(1.-.5*f))
    center=hip+u*s[:,None]+arc*(v-u)
    along=unit(u+ease(f)*(v-u))
    up=unit(np.cross(along,[0.,1.,0.]))
    lateral=np.cross(up,along)
    t=np.arange(N)[None,:]*(2*pi/N)
    co=np.cos(t);si=np.sin(t)
    radii=profile(s,[(-53.,3.,3.),(-41.,39.,29.),(-22.,68.,51.),(-2.,77.,73.),(15.,79.,80.),
        (65.,78.,84.),(127.,75.,80.),(196.,71.,75.),(250.,68.,69.),
        (313.,61.8,61.8),(365.,56.,57.),(403.,55.,57.),(430.,57.,59.),
        (458.,54.,55.),(505.,50.,51.),(559.,55.,55.),(617.,52.,55.),
        (689.,47.,48.),(746.,40.,43.),(779.,40.,40.),(800.,28.,24.),(815.,2.,2.)])
    z=s[:,None];phase=.81*side
    top=ease((si+.39)/1.28)
    # Raised wale and a less reflective trough from a double fold.
    def bell(x,c,r):
        return np.exp(-((x-c)/r)**2)
    r=1.22*np.sin(2.3*t+z*.016+phase)+.72*np.cos(5*t-.039*z+phase)
    r+=.72*np.sin(.113*z+3.7*np.cos(t+.0022*z)+phase)*(.32+bell(z,138,66))
    r+=.44*np.cos(9.*t+.018*z+1.84*np.sin(2*t+.041*z))
    r+=.53*np.cos(14*t-.04*z+phase)
    # Suit wrinkles are small, asymmetric and tapered across the leg.
    for c,pitch,angle,scale,depth in [(67,31,.4,8,2.7),(117,-22,2.03,6,1.7),
            (182,25,-.28,14,1.9),(246,-18,2.26,9,1.04),(302,24,2.3,7,2.14),
            (333,19,1.54,8,2.96),(352,23,2.02,6.4,3.1),(371,-10,2.24,8,2.1),
            (394,14,.6,8,1.5),(480,16,2.12,7.,2.4),(506,-23,1.8,8.,2.6),
            (569,24,2.,8.,1.4),(691,-15,2.2,6.,2.32),(713,17,2.4,8.,2.34),(741,13,.93,6.,2.15)]:
        phi=t+phase*.32
        path=c+pitch*np.cos(phi+.19*phase)+4*np.sin(t*3+phase)
        a=np.exp(-2.04*(1.-np.cos(t-(angle if side<0 else pi-angle))))
        r+=a*depth*(.85*bell(z,path-scale*1.05,scale*1.13)-bell(z,path,scale*.72))
    # The fabric stretches over the cap and gathers in the crease behind it.
    r+=top*3.9*bell(z,425.,30.)*bell(co,0.,.63)
    r+=bell(z,426.,47.)*(1.-top)*(1.7*np.sin(z*.227+t*3.86)+2.1*np.cos(.382*z-3.21*si))
    r*=ease((z+78.)/40.)*ease((814.-z)/38.)
    def power(x):return np.sign(x)*np.abs(x)**.97
    out=center[:,None,:]+lateral[:,None,:]*((radii[:,0,None]+r)*power(co))[...,None]
    out+=up[:,None,:]*((radii[:,1,None]+r)*power(si))[...,None]
    # Soft cloth follows the curved seat and bears down on the cushion.
    bottom=ease((-si-.17)/.83)
    compression=(4.42*bell(out[:,:,0],126.,49.)+5.82*bell(out[:,:,0],213.,53.)+1.2*bell(out[:,:,0],246.,24.)-5.5*bell(out[:,:,0],290.,26.))
    out[:,:,2]-=bottom*compression*ease((z+17.)/34.)
    return out,center,s
def shoe(side):
    # Shape follows the bank of the drilled pedals. Rounded heel and a
    # low curved toe over a thin rubber sole. Boot shaft receives the cuff.
    _,_,ankle=bones(side)
    z=np.linspace(-288.85,-46.,100)
    xplane=(870.0 if side>0 else 877.2)+.27*(z+189.)
    xplane-=((6.3*ease((z+176)/75.)) if side>0 else 0.)
    xplane-=6.4*np.exp(-((z+281)/15)**2)+13.*np.exp(-((z+43)/23.)**2)
    yy=(413. if side>0 else 216.)+ease((-z-119.)/105.)*(ankle[1]-(413. if side>0 else 216.))
    r=profile(z,[(-288.85,22.,13.),(-283.,55.,30.),(-252.,69.,36.),(-222.,71.,38.),
        (-190.,64.,43.),(-154.,48.,44.),(-121.,37.,45.),(-90.,32.,44.),(-66.,29.,38.),
        (-52.,18.,24.),(-46.,.5,1.)])
    t=np.linspace(0,2*pi,50,endpoint=False)[None]
    def p(a):return np.sign(a)*np.abs(a)**.76
    x=xplane[:,None]-r[:,0,None]*(1.-p(np.cos(t)))
    y=yy[:,None]+r[:,1,None]*p(np.sin(t))
    return np.stack([x,y,z[:,None]+0*x],-1)

