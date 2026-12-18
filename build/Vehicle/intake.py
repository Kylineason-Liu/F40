"""Radiator and brake inlets of the European front apron, in design mm.
The centre ridge, inner lead-in, upper/lower returns and screen have different
sections. The red shoulder has a broad tangential transition into each small port.
"""
from forge import *
from shell import leading, ramp, fair_knots
from materials import shader

# (height, longitudinal correction) across the central blade and shallow chin.
profile = fair_knots((100,-17.2), (102,-21.7), (106,-25.1),
                     (112,-26.7), (128,-23.65), (151,-15.4),
                     (175,-7.95), (215,-.2), (260,1.56), (293,.04),
                     (313,-1.), (331,-1.6), (349,0))
# Convex, gently leaning end of the central mouth. The height spline avoids
# a second ridge under the mouth and blends into the existing chin.
post = fair_knots((100,5.9), (105,4.4), (113,4.1), (132,9.7), (148,15.5),
                  (163,19.2), (180,20.45), (203,19.25), (225,17.15),
                  (254,15.02), (279,13.55), (298,6.8), (313,2.1), (331,.32), (349,0.))
SIDE_DEPTH = 38.0
MAIN_DEPTH = 17.5
STEPS = 32


def face_offset(y,z):
    v=abs(y)
    # The centre-facing end of each pillar stays visible from the side.
    # Keep the original panel joins at the belt, splitter and rolled corners.
    c=profile(z)*fade(772,686,v)
    toe=ramp(182,505,v)*(1-.66*ramp(511,686,v))*(1-ramp(731,772,v))
    return c-post(z)*toe


def side_ring(i):
    """Contours travel clockwise when seen from the front on the screen right.
    Vary the root independently of the outer radius. Keep corner tangents common
    to the straights; the inner bottom and top end ahead of the aperture."""
    phi=i/STEPS*pi*.5
    q=1-cos(phi)
    r=sin(phi)
    a=.795*r+.205*q
    d=13*q+(SIDE_DEPTH-13)*q*q
    lo=lerp(532.7,596.5,a)
    hi=lerp(764.6,757.9,r)
    zt=lerp(286.1,273.0,r)
    zb=lerp(160.3,171.5,r)
    # Horizontal and vertical radii. Keep the screen-side inboard edge square.
    tl=(lerp(15.7,4.7,a),lerp(12,5,r))
    tr=(lerp(29.5,21.,r),lerp(31,22,r))
    br=(lerp(42.,35.,r),lerp(56.,43.,r))
    bl=(lerp(16.5,4.6,a),lerp(12,5.2,r))
    path=[]
    def line(p,t,n):
        path.extend([(lerp(p[0],t[0],j),lerp(p[1],t[1],j)) for j in lin(0,1,n)[:-1]])
    def arc(c,rr,a,b,n):
        path.extend([(c[0]+rr[0]*cos(t),c[1]+rr[1]*sin(t)) for t in lin(a,b,n)[:-1]])
    line((lo,zb+bl[1]),(lo,zt-tl[1]),29)
    arc((lo+tl[0],zt-tl[1]),tl,pi,pi*.5,18)
    line((lo+tl[0],zt),(hi-tr[0],zt),56)
    arc((hi-tr[0],zt-tr[1]),tr,pi*.5,0,17)
    line((hi,zt-tr[1]),(hi,zb+br[1]),12)
    arc((hi-br[0],zb+br[1]),br,0,-pi*.5,29)
    line((hi-br[0],zb),(lo+bl[0],zb),46)
    arc((lo+bl[0],zb+bl[1]),bl,-pi*.5,-pi,18)
    # Trim the lower outer corner towards the centre without skewing the
    # square inboard corners. A small draft is also visible at the screen.
    def shear(y,z):
        u=(y-lo)/(hi-lo)
        t=(zt-z)/(zt-zb)
        return y+(3.1*t-1.23+1.1*sin(t*pi))*a*(1-u)-15.4*u*t*t*t, z+.94*u*t
    return [shear(y,z) for y,z in path],d


def middle_ring(main,i):
    phi=i/STEPS*pi*.5
    q=1.-cos(phi)
    s=sin(phi)
    d=11.1*q+(MAIN_DEPTH-11.1)*q*q
    return scale2(main,(1-.0328*s,1-.191*s),(0,222.6)),d


def tangent_normals(rings,front,sign):
    # Normal of the body carried exactly onto the first row of the return.
    a=np.asarray(rings,dtype=float)
    u=np.roll(a,-1,axis=1)-np.roll(a,1,axis=1)
    v=np.gradient(a,axis=0,edge_order=2)
    n=np.cross(u,v)*sign
    for j,(x,y,z) in enumerate(rings[0]):
        slope=lambda b,c: front(b,c)[0]
        n[0,j]=(-.1,slope(y+.05,z)-slope(y-.05,z),slope(y,z+.05)-slope(y,z-.05))
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    return n.reshape((-1,3))


def lattice(polyline, fn, pitch, slope, rad):
    """Clip both wire families to the actual throat, so no ends protrude."""
    a=np.asarray(polyline)
    b=np.roll(a,-1,axis=0)
    ln=[]
    for k in (-slope,slope):
        v=a[:,1]-k*a[:,0]
        w=np.roll(v,-1)
        for j in np.arange(floor0(v.min(),pitch)+.29*pitch,v.max(),pitch):
            idx=np.where((v>j)!=(w>j))[0]
            if not len(idx):continue
            pts=a[idx]+((j-v[idx])/(w[idx]-v[idx]))[:,None]*(b[idx]-a[idx])
            pts=pts[np.argsort(pts[:,0])]
            for start,end in zip(pts[::2],pts[1::2]):
                dist=np.linalg.norm(end-start)
                if dist<.72:continue
                ln.append([fn(*(start+(end-start)*r)) for r in lin(0,1,max(1,math.ceil(dist/5.8)))])
    return wire('Grille • wire weave',ln,rad,'Intake • expanded mesh',res=1)


def floor0(x,step):
    return math.floor(x/step)*step


def install(main,front):
    shader('Intake • expanded mesh',(.048,.051,.056),.52,.386,.438,.08,.235)
    shader('Intake • throat',(.0054,.0057,.0064),.165,.52,.27)
    for sign in (0,1,-1):
        lateral=bool(sign)
        h=sign or 1
        name='Brake inlet' if lateral else 'Radiator inlet'
        sections=[side_ring(i) if lateral else middle_ring(main,i) for i in range(STEPS+1)]
        def ramp_point(y,z,d):
            x=front(h*y,z)[0]
            if lateral:
                # A flat raked screen behind a curved nose. At the inner end
                # the red tongue extends further than at the outboard fillet.
                anchor=144.60+.226*(y-600)+.037*(z-222)
                x=lerp(x,anchor,min(1.,d/SIDE_DEPTH))+max(0.,d-SIDE_DEPTH)
            else:
                x+=d
            return x,h*y,z
        rings=[[ramp_point(u,v,d) for u,v in p] for p,d in sections]
        ob=rows(name,rings,'red',close=True,flip=h==1,normals=tangent_normals(rings,front,h))
        ob['Sections']=len(rings)
        ob['Perimeter points']=len(rings[0])
        ob['Centreline depth mm']=float(rings[-1][0][0]-front(rings[-1][0][1],rings[-1][0][2])[0])
        p,d=sections[-1]
        # The lacquer ends on a slim black rebate. A closed return blocks
        # stray light without filling in the diamond openings.
        if lateral:
            centre=(682,222.5)
            scale=.974,.962
        else:
            centre=(0,223.8)
            scale=.995,.958
        q=scale2(p,scale,centre)
        walls=[]
        for v,dist in [(p,d),(p,d+.9),(q,d+1.65),(q,d+3.82),(p,d+6),(p,d+84)]:
            walls.append([ramp_point(y,z,dist) for y,z in v])
        rows('Intake • dark rebate',walls,'Intake • throat',close=True,flip=h==1)
        g=lambda y,z:ramp_point(y,z,d+2.92)
        pitch,ratio,thick=(11.9,1.04,.821) if lateral else (11.74,1.02,.817)
        lattice(q,g,pitch,ratio,thick)
        if lateral:
            wire('Intake • inner rail',[ramp_point(u,v,d+1.74) for u,v in q],1.12,'anodised',True,res=2)
        patch('Intake plenum',p,[],lambda u,v:ramp_point(u,v,d+84),'dark',8,flip=False)
