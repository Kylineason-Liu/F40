"""Small mesh batches and render utilities. World units are metres."""
import bpy,os,sys,time,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
from roads import *
from math import cos,sin,tau,pi,radians
clock0=time.perf_counter()
def log(*info):print(f'[{time.perf_counter()-clock0:6.1f}s]',*info,flush=True)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def collection(title,parent=None):
    c=bpy.data.collections.get(title)
    if c is not None:return c
    c=bpy.data.collections.new(title)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def obj(name,data=None,col=None):
    o=bpy.data.objects.new(name,data)
    (col or bpy.context.scene.collection).objects.link(o)
    return o
def img(path,color=True):
    im=bpy.data.images.load(str(path),check_existing=True)
    if not color:im.colorspace_settings.name='Non-Color'
    return im
def affix(ob,parent):
    ob.parent=parent
    return ob
def surface(name,verts,faces,material,col,uv=None,ids=None,sm=False,colors=None):
    """Fast creation of indexed, all-triangle or all-quad geometry."""
    vs=np.ascontiguousarray(verts,np.float32).reshape(-1,3)
    fc=np.ascontiguousarray(faces,np.int32)
    m=bpy.data.meshes.new(name)
    o=obj(name,m,col)
    if not isinstance(material,(tuple,list)):material=[material]
    for s in material:
        if s is not None:m.materials.append(bpy.data.materials[s] if isinstance(s,str) else s)
    m.vertices.add(len(vs));m.vertices.foreach_set('co',vs.ravel())
    m.loops.add(fc.size);m.loops.foreach_set('vertex_index',fc.ravel())
    m.polygons.add(len(fc))
    m.polygons.foreach_set('loop_start',np.arange(0,fc.size,fc.shape[1],dtype=np.int32))
    if ids is not None:m.polygons.foreach_set('material_index',np.ascontiguousarray(ids,np.int32).ravel())
    if sm:m.polygons.foreach_set('use_smooth',np.full(len(fc),True,dtype=bool))
    m.update(calc_edges=True)
    if uv is not None:
        u=np.asarray(uv,np.float32).reshape(-1,2)
        lay=m.uv_layers.new(name='Mapped')
        lay.data.foreach_set('uv',np.ascontiguousarray(u[fc] if len(u)==len(vs) else u).ravel())
    if colors is not None:
        ca=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        ca.data.foreach_set('color',np.ascontiguousarray(colors,np.float32).ravel())
    return o
def quads(shape,wrap=False):
    ni,nj=shape[:2]
    a=np.arange(ni*nj,dtype=np.int32).reshape(ni,nj)
    b=np.roll(a,-1,axis=1)
    q=np.stack([a[:-1],a[1:],b[1:],b[:-1]],axis=2)
    if not wrap:q=q[:,:-1]
    return q.reshape(-1,4)
def grid(name,array,material,col,uv=None,sm=True,ids=None,flip=False,wrap=False,colors=None):
    q=quads(array.shape,wrap)
    return surface(name,array,q[:,::-1]if flip else q,material,col,uv,ids,sm,colors)
def bevel(o,w=.01,n=2):
    b=o.modifiers.new('Radius','BEVEL')
    b.width=w;b.segments=n;b.limit_method='ANGLE';b.angle_limit=.61;b.harden_normals=True
    o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
    return o
class Batch:
    """Batched construction for guardrail posts, painted blocks and repeated details."""
    def __init__(self,name,col):
        self.col,self.name=col,name
        self.v=[];self.f=[];self.m=[];self.mid=[];self.n=0
    def add(self,p,q,mat,ids=None):
        if mat not in self.m:self.m.append(mat)
        vs=np.asarray(p).reshape(-1,3)
        self.v.append(vs)
        self.f.append(np.asarray(q,dtype='i').reshape(-1,4)+self.n)
        self.mid.append(np.full(len(self.f[-1]),self.m.index(mat),dtype='i') if ids is None else np.asarray(ids,dtype='i').ravel())
        self.n+=len(vs)
    def boxes(self,c,abc,mat):
        absC=np.asarray(c,dtype=float).reshape(-1,3)
        factors=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
        vs=absC[:,None,:]+np.einsum('ij,kjl->kil',factors,np.stack(np.broadcast_arrays(*(np.asarray(t).reshape(-1,3)for t in abc)),axis=1))
        faces=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        self.add(vs,faces+8*np.arange(len(vs))[:,None,None],mat)
    def box(self,center,dims,mat,axes=None):
        self.boxes(center,(np.eye(3) if axes is None else np.asarray(axes))*np.array(dims)[:,None],mat)
    def tubes(self,a,b,r,mat,n=8,caps=True):
        a,b=np.broadcast_arrays(np.asarray(a).reshape(-1,3),np.asarray(b).reshape(-1,3))
        w=norm(b-a)
        u=norm(np.cross(w,np.where((np.abs(w[:,2])<.88)[:,None],[0,0,1.],[1.,0,0.])))
        v=np.cross(w,u)
        th=np.arange(n)*tau/n
        q0=np.arange(n);q1=(q0+1)%n
        offset=(np.cos(th)[None,:,None]*u[:,None,:]+np.sin(th)[None,:,None]*v[:,None,:])*np.asarray(r).reshape(-1,1,1)
        parts=[a[:,None,:]+offset,b[:,None,:]+offset]
        q=[np.stack([q0,q1,q1+n,q0+n],axis=1)]
        if caps:
            assert n%2==0
            parts.extend([a[:,None,:],b[:,None,:]])
            k=np.arange(0,n,2)
            c=np.stack([k,k+1,(k+2)%n,np.full_like(k,2*n)],axis=1)
            q.extend([c[:,::-1],c+[n,n,n,1]])
        self.add(np.concatenate(parts,axis=1),np.concatenate(q)[None,:,:]+np.arange(len(a))[:,None,None]*(2*n+(2 if caps else 0)),mat)
    def finish(self,sm=False,b=0):
        if not self.v:return
        out=surface(self.name,np.concatenate(self.v),np.concatenate(self.f),self.m,self.col,ids=np.concatenate(self.mid),sm=sm)
        self.v.clear();self.f.clear();self.mid.clear()
        if b:bevel(out,b)
        return out
def tube(name,pts,r,mat,col,closed=False,res=1):
    paths=pts if np.ndim(pts[0][0]) else [pts]
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=res
    c.materials.append(bpy.data.materials[mat] if isinstance(mat,str) else mat)
    for path in paths:
        spline=c.splines.new('POLY')
        spline.points.add(len(path)-1)
        spline.points.foreach_set('co',np.ascontiguousarray(np.column_stack((path,np.ones(len(path)))),np.float32).ravel())
        spline.use_cyclic_u=closed
    return obj(name,c,col)
def key(target,prop,frames,values,mode='LINEAR'):
    # Insert a single sample using RNA, then populate its channel bag in
    # bulk. Animation stays editable without a per-frame Python handler.
    a=np.asarray(values,dtype=float)
    if a.ndim==1:a=a[:,None]
    assert len(frames)==len(a) and not np.any(~np.isfinite(a)),str(prop)
    data=target.id_data
    path=target.path_from_id(prop) if target!=data else prop
    target.keyframe_insert(data_path=prop,frame=1)
    act=data.animation_data.action
    bag=act.layers[0].strips[0].channelbag(data.animation_data.action_slot)
    code=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items[mode].value
    pts=np.column_stack((np.asarray(frames,'f'),np.zeros(len(frames),'f')))
    for axis in range(a.shape[1]):
        f=bag.fcurves.find(path,index=axis)
        if f is None:raise KeyError((target.name,prop,axis))
        f.keyframe_points.add(len(frames)-1)
        pts[:,1]=a[:,axis]
        f.keyframe_points.foreach_set('co',pts.ravel())
        f.keyframe_points.foreach_set('interpolation',np.full(len(frames),code,dtype=np.int32))
        f.update()
def coherent(quats):
    q=np.array(quats)
    flip=(q[:-1]*q[1:]).sum(axis=1)<0
    return q*np.r_[1.,np.cumprod(np.where(flip,-1.,1.))][:,None]
def xyz(v):return np.asarray(v,dtype=float)
def axis(x):
    a=np.zeros(np.shape(x)+(3,))
    return a

