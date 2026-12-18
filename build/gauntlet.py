"""Close camera gloves. Loose, curved and loaded poses retain a real patch
of contact around a 33.26 mm rim or a 47 mm ball. Dimensions in mm until install().
Object space +x points beyond the knuckles, +y out of the back of the glove,
+z along the wheel rim towards the index finger. Mirror y for the right hand.
"""
from math import pi,tau,sin,cos,sqrt,atan
import numpy as np
from tailor import norm,blend,smooth,loft
RIM=16.63
BALL=23.5
COLOURS=['Nappa graphite','Suede','Stitching','Blue black','Safety red','Shoulder details']
ROWS=['Momo','Lift','Release','Reach','Scoop','Selector']
RING=26
def patches(pose):
    # A stroke travels through these six contact states in either direction.
    out=[]
    seat=[1,.93,.47,0,0,0][pose]
    ball=[0,0,0,.08,.74,1][pose]
    arch=[0,.42,.90,1,.66,0][pose]
    def piece(name,p,m=0,wrap=False,reverse=False):
        assert p.ndim==3 and p.shape[2]==3
        out.append((name,np.asarray(p),m,wrap,reverse))
    def ribbon(name,p,w,m=0,guide=(0,0,1),n=6):
        p=np.array(p);angle=np.arange(n)[None,:,None]*tau/n
        L=norm(np.gradient(p,axis=0))
        B=norm(np.cross(L,guide));C=np.cross(L,B)
        radii=np.broadcast_to(w,len(p))[:,None,None]
        a=p[:,None,:]+radii*(B[:,None,:]*np.cos(angle)+C[:,None,:]*np.sin(angle))
        piece(name,a,m,True)
    def cotton(name,p,r=.28,mat=2,df=(0,0,1)):
        for a in range(0,len(p)-2,3):
            ribbon(name,p[a:a+3],[r*.31,r,r*.39],mat,df)
    def knuckles(z):
        jz=np.array([33.,11.,-11.1,-32.])
        bump=np.exp(-((z[...,None]-jz)/8.7)**2)
        return bump@np.array([2.,3.72,3.37,1.72])
    # The heel remains inside the cuff. Metacarpals spread individually
    # across the dorsal side and the index knuckle takes the highest load.
    wrist=[(-97,8,-4,1,1),(-85,10,-5,18,21),(-70,13,-4,22.3,30),(-61,17,-2,21,35),
           (-48,22,-1,19,39),(-31,27,0,16.8,42),(-16,31,0,14,44),
           (-3,31.3,1,12.9,45),(7,29.6,1,11.1,45),(13,26,1,7.6,41),(16,25,1,.84,4)]
    def cup(y,z,x,t):
        edge=smooth(-61.,-4.,x);p=smooth(-47.,-2.,x)
        y=y+6.17*ball*edge+arch*(4.6-3.72*p)
        u=np.cos(t)
        y-=p*(.00681*ball+.00331*seat)*z*z
        crown=knuckles(z)*np.exp(-((x+3+z*.051)/18.4)**2)
        y+=smooth(-.08,.63,u)*crown
        x=x+p*(-.006*(z-9.)**2+.73*crown)
        fold=np.sin(.421*x-.034*z+.722*np.sin(.23*z))+.71*np.sin(x*.266+.17*z+np.cos(3*t))
        wrinkle=.37*fold+.25*np.sin(t*5+x*.276)+.475*np.sin(6*t-1.81*np.sin(.196*x))
        v=smooth(-82,-32,x)
        return y+v*u*wrinkle,z+v*np.sin(t)*wrinkle,x+v*.29*fold
    palm=loft(wrist,92,6,.952,axis=0,warp=cup)
    piece('Palm',palm,0,True)
    # A shallow two-ply panel, bevelled by the rows at the edges. The real
    # silhouette remains defined by knuckles and separate gauntlet gussets.
    cover=np.concatenate([palm[18:48,-16:],palm[18:48,:17]],axis=1)
    I,J=np.indices(cover.shape[:2])
    ydim=np.maximum(0.,(1.-((I-14.5)/14.6)**8)*(1.-((J-16)/16.1)**8))
    cover[:,:,1]+=.21+.83*ydim**.46
    piece('Palm back',cover,1)
    for k in (1,31):
        p=cover[:,k]+[0,.27,0]
        ribbon('Binding',p,.53,3)
        cotton('Binding thread',p+[0,.46,0],.31)
    for k,w,m in [(9,.84,4),(13,.539,2)]:
        p=cover[4:23,k]+[0,.38,0]
        ribbon('Inlay',p,np.r_[.11,.67,np.ones(len(p)-5),.9,.41,.01]*w,m)
    for k in (19,21,23,25,27):
        for j in range(8+(k//2)%2,26,3):
            p=cover[j,k]
            l=norm(cover[j+1,k]-cover[j-1,k])
            u=norm(cover[j,k+1]-cover[j,k-1])
            n=norm(np.cross(u,l))
            t=np.arange(9)*tau/8
            circ=(np.cos(t)[:,None]*l+np.sin(t)[:,None]*u)*.582
            piece('Vent',np.stack([p+n*.212+circ,p+n*.29+circ*.02]),3)
    # Index, middle, ring and little finger. The flexion centres stagger
    # along the knuckle line. Each finger wraps independently.
    for j,(z,r) in enumerate([(33.34,11.28),(11.18,11.49),(-11.34,10.82),(-31.86,9.8)]):
        radius=r*np.array([.314,1.063,1.024,1.0,.949,.923,.925,.907,.844,.70,.409,.041])
        # Radius decreases from palm to fingertip. The rim curves along z.
        y0=np.sqrt(163**2-z*z)-163.
        off=[1.4,3.18,.27,-5.9][j]
        t=[.984,1.,.945,.807][j]
        f=[-.47,1.16,-.3,-1.63][j]
        spread=[1.06,.34,-.26,-1.][j]
        rim=np.array([(-15,30.),(0,29.5),(15.2,24.5),(23.5,16.7),(27.65,3.),
                      (25,-12),(17,-22.2),(6,-26.8),(-6,-26.7),(-10,-25.2),
                      (-14,-23.),(-15,-21.)])
        rim[:,1]+=y0
        rim[2:,0]+=f*.52
        rim[4:,0]+=(1-t)*np.array([.0,7.,17.,31.,46.,54.,61.,66.])
        rim[5:,1]+=(1-t)*np.array([1.,5.,7.,11.,14.,14.,14.])
        release=np.array([(-15,31.),(0,30.),(17,25.75),(27.9,18.4),(35.,9.5),(38.,-3.),
                          (37.,-15.),(33.,-25.),(26.,-35.),(23.,-37.),(19.,-38.5),(17.,-38.)])
        release[:,1]+=y0*.46
        release[4:,1]+=(1-t)*np.linspace(.0,56.,8)
        reach=np.array([(-15,31.),(0.,31.),(16.,29.),(29.,26.),(41.,21.),(53.,15.),(62.,8.8),
                        (69.,1.9),(76.,-6.1),(78.4,-10.),(79.8,-13.9),(79.9,-15.)])
        reach[3:,0]+=np.linspace(.04,1,9)*((t-1.)*69+off)
        reach[5:,1]+=np.linspace(.02,1.,7)*spread*4.2
        turn=np.array([(-15,43.),(-1,43.),(15.3,41.2),(27.,35.),(37.4,26.6),(42.9,12.),
                       (43.6,0.),(41.1,-12.),(35.,-23.),(32.,-26.4),(28.6,-29.),(27.1,-30.)])
        # Outer fingers hug the side of the polished sphere.
        fall=[9.48,.56,.612,6.85][j]
        turn[:,1]+=np.array([-.74,-.924,-.91,-.573,-.326,-.072,.04,.096,.2,.29,.31,.32])*fall
        turn[:,0]-=fall*np.array([.0,.0,.0,.193,.575,.864,.95,1.06,1.325,1.41,1.47,1.5])
        turn[4:,1]+=(1-t)*np.array([1.,10.,19.,31.,39.,45.,51.,54.])
        # Blend digit curl for the smaller diameter of the selector.
        turn=.492*turn+.508*rim
        turn[:,1]+=np.array([0.,0.,.7,.46,.32,.0,.0,-.74,-1.27,-1.34,-1.53,-1.52])
        if pose==0:q=rim
        if pose==1:q=release
        if pose==2:q=release*.51+reach*.49+[3.,2.]
        if pose==3:q=reach
        if pose==4:q=reach*.38+turn*.62+[5.,4.]
        if pose==5:q=turn
        q=q.copy()
        q[:3,0]+=off
        q[:4,1]+=np.array([2.2,1.8,.93,.32])*np.sin(j*.75)
        zz=z+spread*arch*np.linspace(.0,9.33,12)+spread*ball*np.linspace(.0,2.8,12)
        zz+=np.array([0,.32,.8,.95,.513,.344,0.,-.47,-.8,-.7,-.6,-.62])*f
        # Tuck the roots under the skin before they start to diverge.
        zz[:3]*=np.array([.72,.911,.98])
        if j==3:
            zz+=np.array([.6,1.8,2.,1.64,1.32,1.04,1.,1.,1.,1.,1.,1.])
            zz+=ball*np.linspace(1.75,1.4,len(zz))
        q[0,1]=29.+ball*(6.-abs(z)*.117)+arch*2.25
        q[0,0]-=2.61
        a=blend(np.c_[q,zz,radius],5)
        path=a[:,:3]
        L=norm(np.gradient(path,axis=0))
        T=norm(np.cross([.0,.0,1.],L));U=norm(np.cross(L,T))
        angles=np.arange(RING)*tau/RING
        distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        axial=distance[:,None]
        rr=a[:,3:4]
        # Flex bellows compress on the inside. Leather creases cross the knuckles.
        flex=np.exp(-((axial-40.)/8)**2)+.84*np.exp(-((axial-71.)/7.)**2)
        skin=rr+.134*np.sin(.33*axial+3.*angles)+.177*np.sin(.53*axial-.846+angles)*flex
        skin-=.392*flex*np.maximum(0,np.cos(axial*1.24+np.sin(angles)*1.1))**2
        skin+=.88*flex*np.cos(angles)
        skin[-4:]=rr[-4:]
        xy=(np.cos(angles)[None,:,None]*T[:,None,:])*skin[...,None]
        h=(np.sin(angles)[None,:,None]*U[:,None,:])*rr[...,None]*.947
        digit=path[:,None,:]+xy+h
        piece('Finger '+str(j+1),digit,0,True)
        facing=digit[11:51,8:19].copy()
        facing+=(facing-path[11:51,None,:])*.046
        piece('Finger grip',facing,1)
        for kk in (5,21):
            ledge=digit[7:49,kk]
            ribbon('Fork seam',ledge,.526,3)
        for kk in [17,30]:
            p=np.concatenate([digit[kk,-5:],digit[kk,:6]],axis=0)
            ribbon('Fold',p,.292,3,(1.,.3,.0))
        # Seam follows the outer sidewall of each digit.
        cotton('Fourchette',digit[10:35,4],.235,2)
    thumb=np.array([[-57,10,11],[-49,5,18],[-39,-1,25],[-32,-11,29],
                    [-23,-22,33],[-14,-28,36],[-5,-31,37],[1,-31,37],[5,-31,37],[7,-30,37.]])
    lifted=np.array([[-57,11,11],[-49,5,18],[-42,-3,25],[-38,-12,31],
                     [-35,-22,36],[-30,-33,39],[-21,-40,42],[-17,-42,43],[-13,-43,43],[-11,-43,43.]])
    freed=np.array([[-56,12,14],[-49,6,19],[-41,-3,29],[-32,-13,38],[-20,-21,45],[-10,-27,49],
                    [-1,-33,52],[3,-35,53],[6,-35,53],[8,-36,54.]])
    over=np.array([[-60,15,11],[-55.,10,16],[-48,0,23],[-42,-10,28],[-32,-19,32],
                   [-22,-26,36],[-11,-29,38],[-6,-30,38],[-2,-31,38],[0,-31,38.]])
    over=.49*over+.51*thumb
    th=[thumb,lifted,.66*lifted+.34*freed,freed,.38*freed+.62*over,over][pose]
    s=blend(np.column_stack((th,[19.3,18.,15.72,14.,13.,12.55,11.3,9.3,5.87,.266])),5)
    L=norm(np.gradient(s[:,:3],axis=0))
    T=norm(np.cross(L,[-.1,.2,1.]));U=norm(np.cross(L,T))
    t=np.arange(24)[None,:,None]*tau/24
    rad=s[:,3:4,None]
    mesh=s[:,None,:3]+rad*(T[:,None,:]*np.cos(t)+.948*U[:,None,:]*np.sin(t))
    piece('Thumb',mesh,0,True)
    ribbon('Thumb welt',mesh[5:42,5],.72,3)
    cotton('Thumb thread',mesh[7:42,6],.29)
    return out


def surfaces(poses):
    """Preserve inner radii between poses. Use intermediate anatomical poses
    for the first finger rotation so the tips pass in front of the rim."""
    def project(v,amount):
        vr=v.copy()
        y,z=v[:,1],v[:,2]
        radius=np.hypot(163+y,z)
        torus=np.c_[np.zeros(len(v)),163*(163+y)/radius-163,163*z/radius]
        if amount<=1.45:
            centre=torus
            # Slightly proud inner binding, three millimetres forwards
            # of the main torus. Keep the fingertips above the seam.
            bound=RIM+.014+1.18*np.exp(-((v[:,0]-3.)/3.96)**2)*smooth(160,152,radius)
            bound+=.91*np.exp(-((v[:,0]+9.81)/4.16)**2)*smooth(160,152,radius)
            mix=smooth(1.5,1.04,amount)
        else:
            centre=np.zeros_like(v)
            bound=BALL+.033
            mix=smooth(3.14,4.38,amount)
        direction=vr-centre
        dist=np.linalg.norm(direction,axis=-1)
        # Leave some compression in the nap. Auxiliary panels sit just
        # outboard of the leather substrate.
        span=dist-bound
        lift=.5*(np.sqrt((span-.181)**2+.029)-span+.181)
        vr+=norm(direction)*(mix*lift[:,None])
        if amount>3:
            # Leave space for the locknut and polished collar below the
            # lever ball. Resolve in hand coordinates; the wrist already
            # carries the knob's small changes of position.
            up=np.array([-cos(1.202)*sin(.087),sin(1.202),cos(1.202)*cos(.087)])
            z=vr@up
            horizontal=vr-z[:,None]*up
            radius=np.linalg.norm(horizontal,axis=1)
            amount=smooth(-15.5,-21.6,z)*np.maximum(0.,11.39-radius)
            vr+=norm(horizontal)*amount[:,None]
        return vr
    a=np.stack([np.concatenate([p[1].reshape(-1,3)for p in k])for k in poses])
    knots=np.array([.0,.25,.5,.75,1.,1.5,2.,3.,4.,4.5,5.])
    keys=[]
    for step in knots:
        n=int(step)
        part=step-n
        v=a[n].copy()
        if part!=0:
            p=a[n+1]
            v=v*(1.-part)+p*part
            if step<1:
                # The distal phalanges unwrap around the rim along an arc.
                bend=a[0,:,:2]-a[1,:,:2]
                v[:,:2]+=np.column_stack((-bend[:,1],bend[:,0]))*(.446*part*(1-part))
        keys.append(project(v,step))
    return knots,np.array(keys)

def weights(v,knots):
    a=np.floor(v).astype('i')
    progress=a+smooth(0.,1.,v-a)*.57+(v-a)*.43
    return np.array([np.interp(progress,knots,w) for w in np.eye(len(knots))]).T

def grip_positions(g,steer,transfer,side):
    from mathutils import Vector as V,Quaternion as Q
    X,Y,Z=map(V,np.eye(3))
    S=V((.417,.367,.169));F=V((-1,0,.415)).normalized()
    tilt=atan(.415)
    s=float(transfer)if side<0 else 0.
    q=Q(F,float(steer)-side*.648)@Q(Y,tilt)
    ring=S+q@(side*Y*.163)
    contact=ring
    if s:
        # World centre of the actual selector sphere, with lever pitch
        # and lateral travel. Unload the finger tips before separation.
        lever=V((.410+float(g[0]),.016+float(g[1]),-.161))
        rot=Q(Y,float(g[0])*.389)@Q(X,float(g[1])*(-.25))
        ball=lever+rot@V((.0072,0,.207))
        contact=ring.lerp(ball,s)+V((-.031-.019*(1-s),-.069-.017*(1-s),.087+.022*(1-s)))*sin(pi*s)
        q=q.slerp(Q(Z,-.47)@Q(X,-1.202)@Q(Y,.087),s)
    return contact,q


def prepare():
    patterns=[patches(i) for i in range(6)]
    return patterns[0],surfaces(patterns)

def dress(data,hand,group,side,patterns,keys):
    from cinema import bpy,surface,quads,key,affix
    tag='L' if side>0 else 'R'
    knots,sets=keys
    masks=weights(data['curl'],knots)
    assert np.isfinite(sets).all() and np.allclose(masks.sum(axis=1),1.)
    mats=[bpy.data.materials['P • '+n]for n in COLOURS]
    faces=[];ids=[];offset=0
    for name,p,slot,wrap,inv in patterns:
        q=quads(p.shape,wrap)+offset
        faces.append(q[:,::-1]if (side>0)^inv else q)
        ids.extend([slot]*len(q))
        offset+=p.shape[0]*p.shape[1]
    mirror=np.array([1.,side,1.])*.001
    mesh=affix(surface('Pilot | '+tag+' • Glove',sets[0]*mirror,np.concatenate(faces),
                mats,group,ids=np.array(ids),sm=True),hand)
    mesh.cycles.use_deform_motion=True
    if side<0:
        mesh.shape_key_add(name='Leather rim',from_mix=False)
        ts=data['frame']
        for i,v in enumerate(sets[1:],1):
            k=knots[i]
            name=ROWS[int(k)]+' • '+str(k)
            pose=mesh.shape_key_add(name=name,from_mix=False)
            pose.data.foreach_set('co',np.ascontiguousarray(v*mirror,dtype='f').ravel())
            # Identical flat portions of a weight stay flat without extra keys.
            val=masks[:,i]
            keep=(np.r_[True,np.diff(val)!=0] | np.r_[np.diff(val)!=0,True])
            key(pose,'value',ts[keep],val[keep])
