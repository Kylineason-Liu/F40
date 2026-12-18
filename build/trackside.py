"""Sparse rubber pickup by the gutter, fallen leaves and dry seedheads.
All positions are in the surveyed road coordinate system. Sample the actual
triangles so small objects are planted even on the steep bank.
"""
from cinema import *
from ringspec import FILM
from palette import Graph,principled
from mathutils.bvhtree import BVHTree
def carpet(parts):
    total=0;verts=[];faces=[]
    for ob in parts:
        v=np.empty(len(ob.data.vertices)*3,'f')
        ob.data.vertices.foreach_get('co',v)
        verts.append(v.reshape(-1,3))
        ob.data.calc_loop_triangles()
        f=np.empty(3*len(ob.data.loop_triangles),'i')
        ob.data.loop_triangles.foreach_get('vertices',f)
        faces.append(f.reshape(-1,3)+total)
        total+=len(ob.data.vertices)
    return BVHTree.FromPolygons(np.vstack(verts),np.vstack(faces),all_triangles=True)
def settle(mesh,positions):
    p=np.empty_like(positions)
    n=np.empty_like(positions)
    for j,pos in enumerate(positions):
        loc,normal,_,dist=mesh.ray_cast(V(pos)+Z*1.1,-Z,2.2)
        if loc is None or abs(normal.z)<.48:
            p[j]=np.nan
            continue
        p[j]=loc;n[j]=normal if normal.z>0 else -normal
    mask=np.isfinite(p[:,2])
    return p[mask],n[mask]
def shade(name,r=.87):
    m=principled(name,(.214,.14,.09),r,0.,.228)
    g=Graph(m);a=g.n('Attribute',-341,582)
    a.attribute_name='Tint'
    g.put(a.outputs[0],g.p.inputs[0])
    return m
def emit(name,col,source,indices,colours,m):
    n=len(source)
    if not n:return
    a=source.shape[1]
    faces=np.asarray(indices,dtype='i')[None,:,:]+a*np.arange(n)[:,None,None]
    tint=np.ones((*source.shape[:2],4),'f')
    if colours.ndim==2:tint[:,:,:3]=colours[:,None,:]
    else:tint[:,:,:3]=colours
    surface(name,source,faces.reshape(-1,3),m,col,colors=tint)
def orientations(axis,theta):
    x=norm(np.cross(axis,np.array([0.,1.,0.])))
    y=np.cross(x,axis)
    v=np.cos(theta)*x+np.sin(theta)*y
    return v,np.cross(axis,v)
def rubber(r,col,mat,rng):
    co=[];leaf=[]
    l,h=FILM[r.name]
    for sign in [1,-1]:
        n=round(4.46*(h-l))
        # Clusters outboard of the main tyre path rather than a uniform
        # speckle layer across the racing line.
        s=rng.uniform(l,h,n)
        pocket=np.clip(.62+.36*np.sin(.147*s)+.28*np.cos(.315*s+.53*sign)+.13*np.sin(.61*s),.19,1.)
        s=s[rng.random(n)<pocket]
        d=sign*(r.w(s)-np.clip(rng.exponential(.409,len(s)),.017,2.012))
        co.append(r.xyz(s,d))
        s=rng.uniform(l,h,round(.291*(h-l)))
        d=sign*(r.w(s)-rng.exponential(.134,len(s)))
        leaf.append(r.xyz(s,d))
    mesh=carpet([o for o in col.objects if '|   Asphalt' in o.name])
    p,n=settle(mesh,np.concatenate(co));k=len(p)
    radius=rng.uniform(.0038,.0117,(k,1))*(.65+.63*rng.random((k,1)))
    u,v=orientations(n,rng.uniform(-pi,pi,(k,1)))
    u*=radius*rng.uniform(1.07,1.86,(k,1));v*=radius*.71
    d=n*radius
    base=p-d*.25
    pts=np.stack([base-u,base-v,base+u,base+v,base-.07*v+.21*u+d*.86],axis=1)
    f=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]]
    colours=np.array([[.023,.021,.018],[.039,.034,.029],[.149,.114,.097],[.195,.164,.137]])[rng.choice(4,k,p=[.47,.337,.114,.079])]
    emit(r.name+' • shoulder fragments',col,pts,f,colours,mat)
    p,n=settle(mesh,np.concatenate(leaf));k=len(p)
    scale=rng.uniform(.021,.054,(k,1))
    u,v=orientations(n,rng.uniform(-pi,pi,(k,1)))
    u*=scale;v*=scale*rng.uniform(.334,.681,(k,1))
    d=scale*n
    p=p+.02*d
    pts=np.stack([p-u+.11*d,p-.33*u-.77*v,p+.31*u-v+.016*d,p+u+.12*d,p+.51*u+v+.051*d,p-.33*u+.93*v+.017*d,p+.073*u+.125*d],axis=1)
    colours=np.array([[.108,.055,.019],[.159,.091,.022],[.151,.114,.046],[.084,.034,.009],[.124,.112,.029]])[rng.choice(5,k)]
    emit(r.name+' • leaves at the white line',col,pts,[[i,(i+1)%6,6]for i in range(6)],colours*rng.uniform(.62,1.68,(k,1)),mat)
def tufts(r,col,mat,rng):
    pts=[]
    l,h=FILM[r.name]
    for side in [1,-1]:
        n=round(1.97*(h-l))
        s=rng.uniform(l,h,n)
        s=s[rng.random(n)<(.599+.32*np.cos(s*.432)+.19*np.sin(s*.312+.82))]
        d=r.w(s)+rng.uniform(.32,1.923,len(s))+kerb(s,r.name,side)*1.78
        near=r.rail(s,side)-rng.uniform(.03,.418,len(s))
        mask=rng.random(len(s))>.67
        d[mask]=near[mask]
        valid=(d<r.rail(s,side)+.14)&(d>r.w(s)+.32)&(d<r.w(s)+7.5)
        if r.name=='B'and side==1:valid&=(s<2483)|(s>2607)
        pts.append(r.xyz(s[valid],d[valid]*side,ground=True))
    ground=carpet([o for o in col.objects if 'graded verge' in o.name])
    p,n=settle(ground,np.concatenate(pts))
    h=rng.uniform(.083,.211,(len(p),1))
    k=7
    p=np.repeat(p,k,0);h=np.repeat(h,k,0)
    a=len(p)
    th=rng.uniform(-pi,pi,(a,1))
    v=np.concatenate([np.cos(th),np.sin(th),np.zeros_like(th)],1)
    u=np.cross(v,[0,0,1])
    h*=rng.uniform(.62,1.172,(a,1))
    p=p+[0,0,-.014]+rng.normal(0,.022,(a,1))*v
    tip=p+h*([.172,-.077,1.]+rng.uniform(.129,.476,(a,1))*u)
    mid=p+.61*h*([.143,-.071,.991]+.121*u)
    w=rng.uniform(.00097,.0021,(a,1))*v
    out=np.stack((p-w,p+w,mid-w*.727,mid+w*.727,tip-2.14*w,tip+2.14*w,tip+[.003,.0,.021]),axis=1)
    col0=rng.uniform(.427,1.511,(a,1))*np.array([.127,.122,.045])
    tint=col0[:,None,:]*np.array([.47,.47,.89,.89,1.44,1.44,2.15])[None,:,None]
    emit(r.name+' • dry seedheads',col,out,[[0,1,2],[1,3,2],[2,3,4],[3,5,4],[4,5,6]],tint,mat)
def install(roads):
    rng=np.random.default_rng(488197)
    m=shade('Racing line falloff')
    grass=shade('Verge • straw')
    for r in roads.values():
        c=collection('12'+r.name+'  /  '+r.labels+' • paving')
        rubber(r,c,m,rng)
        tufts(r,c,grass,rng)
    log('Lane edges dressed')

