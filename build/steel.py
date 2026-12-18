"""W-beam barriers, splices, reflector posts and the welded catch fence."""
from cinema import *
from palette import mat,Graph,principled,colorvar
from ringspec import *
from mathutils import Vector as V
def fence_mesh():
    # Diamond mesh, locked to the erected posts, with mipmaps for long shots.
    tex=bpy.data.images.new('Catch fence • wire cells',width=256,height=256,alpha=False,float_buffer=False)
    i,j=np.indices((256,256))
    u,v=(i+j)%256,(i-j)%256
    dist=np.minimum(np.minimum(u,256-u),np.minimum(v,256-v))
    a=1.-smooth(7.2,12.4,dist)
    pix=np.stack([a,a,a,np.ones_like(a)],axis=2)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(pix.astype('f').ravel())
    tex.pack()
    base=principled('Diamond wire',(.085,.101,.098),.522,.754,.477)
    g=Graph(base)
    t=g.n('TexImage',-576,141)
    t.image=tex
    tr=g.n('BsdfTransparent',-313,328)
    mix=g.n('MixShader',257,108)
    g.put(t.outputs[0],mix.inputs[0]);g.put(tr.outputs[0],mix.inputs[1])
    g.put(g.p.outputs[0],mix.inputs[2])
    g.put(mix.outputs[0],base.node_tree.nodes['Material Output'].inputs[0])
    base.node_tree.nodes['Material Output'].location=(490,105)
def basis(r,s,side,offset):
    q=r.xyz(s,side*offset,ground=True)
    forward=np.diff(q[:,:2],axis=0)
    tangent=norm(np.gradient(q[:,:2],axis=0))
    return q,np.c_[tangent,np.zeros(len(s))],np.c_[tangent[:,::-1]*np.array([-1,1])*side,np.zeros(len(s))]
def rails(r,side,lo,hi,col,include=True):
    label=r.name+(' L' if side>0 else ' R')
    n=round((hi-lo)/4)
    ticks=np.linspace(lo,hi,n+1)
    # Physical overlap at a bolted splice on every four-metre section.
    s=np.sort(np.r_[np.linspace(lo,hi,n*6+1),ticks[1:-1]-.016,ticks[1:-1]+.037])
    d=r.rail(s,side)
    if r.name=='K' and side==1:
        # Avoid crossing the geometric centre of the very tight hairpin.
        d=np.minimum(d,28.63)
    p,t,m=basis(r,s,side,d)
    p[:,2]-=.018
    z=np.array([0,.011,.027,.039,.064,.107,.123,.139,.151,.159,.174,.181,.192,.206,.239,.264,.281,.306,.321])
    inward=np.array([-.075,-.07,-.019,.0,.0,-.062,-.078,-.085,-.085,-.083,-.081,-.077,-.068,-.046,-.005,.0,-.005,-.076,-.08])
    mback=-inward
    seam=np.minimum(np.abs(s-np.round((s-lo)/((hi-lo)/n))*((hi-lo)/n)-lo),1.)
    mback=mback[None,:]-.008*(seam<.03)[:,None]
    nRail=3
    if (r.name=='K' and side>0) or (r.name=='P' and side<0):nRail=2
    bulk=Batch(label+'   /   I-girders',col)
    zz=Batch(label+'   /   Zinc bolts',col)
    for j in range(nRail):
        # Subtle height variation between corrugations. A single rolled face
        # is smoother under a moving highlight than an applied micro-normal.
        height=.091+.316*j
        q=p[:,None,:]+m[:,None,:]*mback[:,:,None]+np.array([0,0,1])*(height+z)[None,:,None]
        seg=(s[1:]+s[:-1])*.5
        ids=np.zeros((len(s)-1,len(z)-1),'i')
        ids[:,7:10]=1
        perimeter=np.diff(s)<.022
        ids[perimeter,:]=1
        red=np.zeros(len(seg),bool)
        white=red.copy()
        # White/red returns at service entries and marshal stations.
        for tag,h,u,v in [('K',-1,36,45),('B',-1,2367,2377),('B',1,2504,2514),('P',1,3314,3326),('P',-1,3712,3725),('P',1,3891,3901)]:
            if tag!=r.name or side!=h:continue
            zone=(seg>=u)&(seg<v)
            even=np.mod(np.floor((seg-u)/1.87),2)==0
            red|=zone & even;white|=zone & ~even
        bands={'K':{1:[(-135,-86,0),(183,214,0)],-1:[(-34,69,0),(74,107,1),(109,197,0)]},
               'B':{1:[(2173,2205,1),(2223,2295,0),(2309,2351,0),(2368,2498,2),(2501,2531,1)],
                    -1:[(2204,2254,0),(2271,2332,1),(2415,2488,0)]},
               'P':{1:[(3044,3107,0),(3214,3293,1),(3472,3499,0),(3695,3746,0),(3821,3893,0)],
                    -1:[(3177,3213,1),(3256,3323,0),(3767,3804,0),(3834,3874,0)]}}
        for a0,a1,tag in bands[r.name][side]:
            band=(seg>=a0)&(seg<a1)
            ids[band,:]=tag+4
        ids[red,:]=2;ids[white,:]=3
        uv=np.stack(np.broadcast_arrays(s[:,None],z[None,:]+height),axis=-1)
        grid(label+f'   /   Rolled barrier {j+1}',q,[mat[x] for x in ['Armco zinc','Rails recessed','Paint R','Paint W']]+[mat[(side,i0)]for i0 in range(3)],col,uv,ids=ids,flip=side<0)
        if include:
            b=ticks[1:-1]
            if len(b)>2:
                centre,along,out=basis(r,b,side,np.minimum(r.rail(b,side),28.63))
                for f,dz in [(-.043,.066),(.043,.238)]:
                    pos=centre+along*f+[0,0,height+dz]-.012*out
                    zz.tubes(pos+out*.014,pos-out*.004,.0136,mat['Anchor'],n=6)
                washer=centre+[0,0,.143+height]+out*.071
                zz.tubes(washer,washer-out*.014,.029,mat['Rails recessed'],n=8)
    # Posts with parallel flanges, shoulder plate and crimped upper lip.
    s=np.linspace(lo,hi,2*n+1)
    p,t,m=basis(r,s,side,np.minimum(r.rail(s,side),28.63))
    height=.093+.316*nRail
    c=p+m*.149+np.array([0,0,.5*height-.032])
    for sign in (-1,1):bulk.boxes(c+m*(sign*.065),[t*.097,m*.014,[0,0,height+.175]],mat['Galvanized'])
    bulk.boxes(c,[t*.015,m*.135,[0,0,height+.175]],mat['Rails recessed'])
    bulk.boxes(c+[0.,0.,.5*height+.059],[t*.103,m*.169,[0,0,.023]],mat['Galvanized'])
    if include:
        mask=np.arange(len(c))%12==7
        # Small white delineator / amber reflector on the road side.
        q=c[mask]+np.array([0,0,.5*height+.118])-m[mask]*.083
        bulk.boxes(q,[t[mask]*.036,m[mask]*.117,[0,0,.123]],mat['Post white'])
        bulk.boxes(q+.019*t[mask],[t[mask]*.007,m[mask]*.084,[0,0,.085]],mat['Post black'])
        bulk.boxes(q-.021*t[mask],[t[mask]*.008,m[mask]*.075,[0,0,.071]],mat['Signal amber' if side<0 else 'Post white'])
    bulk.finish()
    zz.finish()
def fence(r,side,a,b,col,h=3.34,stand=.0,paint=False):
    q=max(2,round((b-a)/3.03))
    s=np.linspace(a,b,2*q+1)
    dist=np.minimum(29.517,r.rail(s,side)+stand)
    p,t,n=basis(r,s,side,dist)
    # The top returns toward the track.
    y=np.array([.0,.0,.0,-.449])
    z=np.array([-.084,h*.61,h,h+.497])
    v=p[:,None,:]+y[None,:,None]*n[:,None,:]+np.array([0,0,1])*z[None,:,None]
    l=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    uv=np.stack(np.broadcast_arrays(l[:,None]/.128,(z+np.array([0.,0.,0.,.191]))[None,:]/.143),axis=-1)
    grid('Catch fence • woven panels',v,mat['Diamond wire'],col,uv,flip=side<0)
    bits=Batch('Fence • cranks and tension cables',col)
    color=mat['Fence green' if paint else 'Galvanized']
    for j in (0,2):
        dirs=(v[::2,j+1 if j==2 else 2]-v[::2,j])
        bits.boxes(v[::2,j]+dirs*.5,[t[::2]*.079,n[::2]*.081,dirs],color)
    for ulev in [1,2,3]:
        edge=v[:,ulev,:]
        bits.tubes(edge[:-1],edge[1:],.016 if ulev!=1 else .01,color,6,False)
    for f in range(0,len(p)-2,12):
        bits.tubes(v[f,0],v[f+2,1],.026,color,6,False)
    bits.finish()
def tags():
    for h in [-1,1]:
        for i in range(3):
            # Different paint intervals on the two sides. Chips interrupt the topcoat.
            m=mat['Armco zinc'].copy()
            m.name='Fan tags '+str(i)+' • '+('R' if h<0 else 'L')
            mat[(h,i)]=m
            g=Graph(m)
            source=g.p.inputs[0].links[0].from_socket
            uv=g.n('TexCoord',-1508,906)
            x=g.scale(uv.outputs['UV'],(h/64.,.89,1.),-1250,917)
            im=g.n('TexImage',-986,926)
            im.image=img(AS/'Surface'/f'Armco_{i}.png')
            g.put(x,im.inputs[0])
            g.put(g.mix(source,im.outputs[0],op='MIX',fac=im.outputs[1],x=-258,y=601),g.p.inputs[0])
            g.put(g.ma(im.outputs[1],-.871,.766,-583,766),g.p.inputs['Metallic'])
            g.put(g.ma(im.outputs[1],.31,.412,-574,565),g.p.inputs['Roughness'])
def install(roads,data,trace):
    fence_mesh();tags()
    # Actual changes of setback are measured from aerial photography;
    # vertical sections and the number of W-beams are photographic estimates.
    limits=[('K',1,-200,-8,2.16,1.82),('K',1,176,306,2.21,1.61),('K',-1,-204,309,2.81,1.11),
        ('B',1,1968,2174,2.5,1.74),('B',1,2186,2430,3.03,1.44),('B',1,2430,2698,3.47,1.54),
        ('B',-1,1968,2347,2.47,2.38),('B',-1,2390,2698,2.77,1.72),
        ('P',1,2790,3278,3.27,1.16),('P',1,3278,3333,2.68,2.03),('P',1,3338,4200,2.94,2.27),
        ('P',-1,2790,3333,2.88,1.56),('P',-1,3341,3720,2.56,1.7),('P',-1,3728,4180,2.82,1.94)]
    for k,r in roads.items():
        col=collection('13'+k+'  /  '+r.labels+' • track limits')
        for h in (1,-1):
            rails(r,h,*BUILT[k],col)
        for tag,h,a,b,high,margin in limits:
            if tag!=k:continue
            fence(r,h,a,b,col,high,margin,k=='K' or (k=='B' and h>0))
    log('Steelwork')

