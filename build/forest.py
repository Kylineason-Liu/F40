"""Nursery meshes and deterministic vegetation scattering through native geometry nodes."""
from cinema import *
from palette import mat,Graph,principled,colorvar
def scatter(src,data,col):
    name='Stand • '+src.name
    pts=bpy.data.meshes.new(name)
    cloud=obj(name,pts,col)
    pts.vertices.add(len(data))
    pts.vertices.foreach_set('co',np.ascontiguousarray(data[:,:3],np.float32).ravel())
    for n,a in [('Scale XYZ',data[:,3:6]),('Inclination',data[:,6:])]:
        at=pts.attributes.new(n,'FLOAT_VECTOR','POINT')
        at.data.foreach_set('vector',np.ascontiguousarray(a,np.float32).ravel())
    pts.update()
    cloud['Count']=len(data)
    cloud['Description']='True three-dimensional plants. Positions and stature use laser height data and local overrides.'
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    l=g.links.new
    def node(kind,x,y):
        n=g.nodes.new(kind);n.location=(x,y)
        return n
    i=node('NodeGroupInput',-603,376)
    o=node('NodeGroupOutput',312,340)
    f=node('GeometryNodeInstanceOnPoints',43,334)
    l(i.outputs[0],f.inputs['Points'])
    model=node('GeometryNodeObjectInfo',-526,190)
    model.inputs['Object'].default_value=src
    l(model.outputs['Geometry'],f.inputs['Instance'])
    for j,(name,kind) in enumerate([('Scale XYZ','Scale'),('Inclination','Rotation')]):
        n=node('GeometryNodeInputNamedAttribute',-493,-82-j*181)
        n.data_type='FLOAT_VECTOR'
        n.inputs['Name'].default_value=name
        l(n.outputs[0],f.inputs[kind])
    l(f.outputs[0],o.inputs[0])
    cloud.modifiers.new('Distribution','NODES').node_group=g
    return cloud
def field_surface(name,base,variation=.65,grassy=False):
    ma=principled(name,base,.88,0,.19)
    g=Graph(ma)
    objec=g.n('ObjectInfo',-1190,296)
    col=g.n('Attribute',-1190,-151);col.attribute_name='Tint'
    v=g.ma(objec.outputs['Random'],variation,1-variation*.5,-875,391)
    a=g.mix(col.outputs[0],(*base,1),x=-615,y=41)
    rgb=g.mix(a,v,x=-332,y=222)
    g.put(rgb,g.p.inputs[0])
    if grassy:
        g.put(rgb,g.p.inputs['Emission Color'])
        g.p.inputs['Emission Strength'].default_value=.164
    return ma
def meadow(src,rng,index):
    n=99 if index!=3 else 84
    xy=rng.uniform(-.286,.286,size=(n,2))
    q=np.c_[xy,np.zeros(n)]
    height=rng.uniform(.065,.127,n)*(.52+.48*np.clip(1.-np.linalg.norm(xy,axis=1)*1.86,0,1))
    height*=1.43 if index==2 else .87 if index==4 else 1.07
    angle=rng.uniform(0,tau,n)
    side=np.c_[np.cos(angle),np.sin(angle),np.zeros(n)]
    width=rng.uniform(.0019,.0061,n)
    dev=np.c_[-np.sin(angle),np.cos(angle),np.zeros(n)]*rng.uniform(.12,.77,(n,1))*height[:,None]
    c=rng.uniform(.48,1.45,n)[:,None]
    tops=rng.uniform(.97,1.83,n)[:,None]
    w=side*width[:,None]
    foot=q-np.array([0,0,.018])
    mid=q+.31*dev+np.array([0,0,1])*.61*height[:,None]
    tip=q+dev+np.array([0,0,1])*height[:,None]
    mesh=np.stack((foot-w,foot+w,mid-.69*w,mid+.69*w,tip+.009*w,tip-.009*w),axis=1)
    faces=np.array([[0,1,3,2],[2,3,4,5]])+np.arange(n)[:,None,None]*6
    tint=np.ones((n,6,4),'f')
    tint[:,0:2,:3]=(.25*c)[:,None]
    tint[:,2:4,:3]=c[:,None]
    tint[:,4:,:3]=tops[:,None]*np.array([1.16,.99,.93])
    dried=rng.random(n)<(.062+.071*index)
    tint[dried,:,0]*=1.81;tint[dried,:,1]*=.875
    return surface('Fescue'+str(index),mesh,faces.reshape(-1,4),mat['Mown fescue'],src,sm=True,colors=tint)
def install(roads,data,trace):
    generator=np.random.default_rng(34228)
    plants=collection('14  /  Eifel • forest')
    source=collection('98  /  Propagation nursery')
    grass=collection('15  /  Verge vegetation')
    file=AS/'Woodland.blend'
    with bpy.data.libraries.load(str(file),link=False)as (a,b):b.objects=list(a.objects)
    bank={}
    for o in b.objects:
        if o and o.type=='MESH':
            source.objects.link(o)
            bank[o.name]=o
    field_surface('Mown fescue',(.112,.129,.052),.743,True)
    for i in range(5):
        p=meadow(source,generator,i);bank[p.name]=p
    cfg=dict(np.load(AS/'Survey/Stand.npz'))
    additions=np.load(AS/'Survey/Ridge.npz')
    for k,v in additions.items():cfg[k]=np.concatenate([cfg[k],v]) if k in cfg else v
    if not os.getenv('SPARSE'):
        with np.load(AS/'Survey/Boundary.npz')as border:
            for k,v in border.items():cfg[k]=np.concatenate([cfg[k],v]) if k in cfg else v
    n=0
    for title,o in bank.items():
        o.hide_render=True
        o.hide_set(True)
        if title not in cfg:continue
        values=cfg[title]
        # The service-side tree next to the final crane threw a few outlying
        # leaf cards across the optical path. Preserve the trunk and stature.
        if title=='tree_small_02_LOD1':
            tree=np.hypot(values[:,0]+110.9391,values[:,1]+803.3383)<.025
            values[tree,3:5]*=.714
        isSmall=title.startswith(('Fescue','grass','shrub_01','shrub_04','fern_'))
        jump=max(1,int(os.getenv('GRASS_STEP','1')if isSmall else os.getenv('TREE_STEP','1')))
        if os.getenv('PLANTS','all')=='trees' and isSmall:continue
        if os.getenv('NOFAR') and title.startswith(('Picea','Fagus')):continue
        scatter(o,values[::jump],grass if isSmall else plants)
        n+=len(values[::jump])
    missing=set(cfg)-set(bank)
    if missing:raise KeyError(sorted(missing))
    log('3D plant instances',n)

