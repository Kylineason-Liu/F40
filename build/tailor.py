"""Lofted surfaces used for the driver's gear and spectator models."""
from cinema import *
def coat(name,rgb,rough=.42,met=0.,sh=0,coat=0.,fuzz=0,roughcoat=.15):
    ma=bpy.data.materials.new(name)
    ma.diffuse_color=(*rgb,1)
    ma.use_nodes=True
    graph=ma.node_tree
    bs=graph.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=ma.diffuse_color
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Sheen Weight'].default_value=sh
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=roughcoat
    if fuzz:
        bump=graph.nodes.new('ShaderNodeBump')
        bump.location=(-354,-300)
        noise=graph.nodes.new('ShaderNodeTexNoise')
        noise.location=(-656,-332)
        co=graph.nodes.new('ShaderNodeTexCoord')
        co.location=(-889,-316)
        noise.inputs['Scale'].default_value=820
        noise.inputs['Detail'].default_value=2.
        noise.inputs['Roughness'].default_value=.63
        bump.inputs['Strength'].default_value=fuzz
        bump.inputs['Distance'].default_value=.00042
        graph.links.new(co.outputs['Object'],noise.inputs[0])
        graph.links.new(noise.outputs[0],bump.inputs['Height'])
        graph.links.new(bump.outputs[0],bs.inputs['Normal'])
    return ma

def blend(cp,n=4,closed=False):
    """Interpolating Catmull-Rom, retaining material borders."""
    cp=np.array(cp,dtype=float)
    if closed:
        a,b,c,d=(np.roll(cp,i,axis=0)for i in (1,0,-1,-2))
    else:
        cp=np.concatenate((2*cp[:1]-cp[1:2],cp,2*cp[-1:]-cp[-2:-1]))
        a,b,c,d=cp[:-3],cp[1:-2],cp[2:-1],cp[3:]
    u=np.linspace(0.,1.,n,endpoint=False).reshape(n,*([1]*a.ndim))
    result=(b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a)))).swapaxes(0,1)
    q=result.reshape(-1,*a.shape[1:])
    if not closed:q=np.concatenate((q,c[-1:]))
    return q
def round2(a,p):return np.sign(a)*np.abs(a)**p

def loft(cp,n=36,interp=4,power=1,axis=2,warp=None,angle=None):
    rows=blend(cp,interp) if interp!=1 else np.asarray(cp)
    theta=np.arange(n)[None,:]*(tau/n) if angle is None else np.atleast_2d(angle)
    z,x,y,rx,ry=rows.T[:,:,None]
    ax=x+rx*round2(np.cos(theta),power)
    ay=y+ry*round2(np.sin(theta),power)
    az=z+0*ax
    if warp is not None:ax,ay,az=warp(ax,ay,az,theta)
    return np.roll(np.stack([ax,ay,az],axis=-1),axis-2,axis=-1)
def sphere(position,radii,n=22,m=14,power=1):
    a=np.linspace(-pi/2,pi/2,m)
    v=round2(np.sin(a),power)
    w=round2(np.cos(a),power)
    return loft(np.stack((v,0*v,0*v,w,w),axis=1),n,1,power)*np.array(radii)+np.array(position)
def sweep(points,radius,n=14,guide=(0,0,1),samples=4):
    path=blend(np.column_stack((points,np.broadcast_to(radius,len(points)))),samples)
    direction=norm(np.gradient(path[:,:3],axis=0))
    u=norm(np.cross(direction,guide));v=np.cross(direction,u)
    a=np.arange(n).reshape(1,-1,1)*tau/n
    return path[:,None,:3]+(u[:,None,:]*np.cos(a)+v[:,None,:]*np.sin(a))*path[:,None,3:4]
