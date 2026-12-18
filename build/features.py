"""Circuit furniture and the public areas around the track.
The observed 163a board, catch fencing and signal boxes are modelled by eye.
Locations of movable equipment are illustrative.
"""
from cinema import *
from palette import mat
import visitors as vis
def roadframe(r,s,h,margin):
    p=r.xyz(s,h*(r.rail(s,h)+margin),ground=True)
    a=math.atan2(*r.u(s)[::-1])
    return p,a
def label(col,center,fr,up,string,size,color):
    loc=V(center)
    n=V(fr).normalized();side=V(up).cross(n).normalized()
    rot=M([side,n.cross(side),n]).transposed()
    d=bpy.data.curves.new('Sign • '+string,'FONT')
    d.body=string;d.size=size;d.align_x='CENTER';d.align_y='CENTER'
    d.materials.append(color)
    d.resolution_u=4
    d.space_character=.942
    d.offset=size*.007
    o=obj(d.name,d,col)
    o.location=loc;o.rotation_euler=rot.to_euler()
    return o
def signs(col,roads):
    b=Batch('Track signs & marshal panels',col)
    steel=mat['Galvanized'];white=mat['Post white'];black=mat['Post black']
    for k,s,h,mode in [('K',-21,-1,'screen'),('K',12,1,'rescue'),('K',134,-1,'light'),
            ('B',2156,1,'screen'),('B',2254,-1,'light'),('B',2371,-1,'163 a'),
            ('B',2418,1,'screen'),('B',2509,1,'rescue'),('B',2552,-1,'light'),
            ('P',3050,1,'rescue'),('P',3107,-1,'screen'),('P',3208,-1,'light'),
            ('P',3266,1,'screen'),('P',3323,1,'rescue'),('P',3480,-1,'light'),
            ('P',3619,1,'light'),('P',3721,-1,'screen'),('P',3886,1,'rescue'),('P',3951,-1,'screen')]:
        r=roads[k]
        p,theta=roadframe(r,s,h,.47)
        # Small reflectors, black display panels, two-tone marshal markers.
        g=vis.Local(b,p,theta+pi+h*.24)
        e=np.zeros(3)
        if mode=='screen':
            g.tube((0,0,-.3),(0,0,2.48),.052,steel)
            g.box((0,0,2.066),(.19,.829,1.373),white)
            g.box((.101,0,2.06),(.026,.713,1.251),black)
            g.box((.115,0,2.06),(.019,.658,1.167),mat['Road black'])
            g.box((-.114,0,2.084),(.076,.312,.469),black)
            for z in [1.48,2.645]:
                g.box((-.111,0,z),(.106,.69,.058),steel)
        elif mode=='light':
            g.tube((0,0,-.28),(0,0,1.52),.046,steel)
            g.box((0,0,1.396),(.262,.256,.484),black)
            for z0 in [1.279,1.507]:
                g.tube((.138,0,z0),(.157,0,z0),.086,mat['Signal amber'] if z0>1.4 else vis.tail,12)
        elif mode=='rescue':
            for l in (-.84,.84):
                g.tube((0,l,-.22),(0,l,1.88),.031,steel)
            g.box((0,0,1.562),(.079,.9,.51),white)
            g.tube((0,-.92,1.62),(0,.92,1.62),.025,steel)
            g.box((.061,0,1.56),(.01,.377,.1),mat['Paint R'])
            g.box((.062,0,1.56),(.011,.1,.376),mat['Paint R'])
        else:
            g.tube((0,0,-.28),(0,0,1.303),.026,steel)
            g.box((0,0,1.207),(.037,.485,.302),white)
            label(col,g.at((.02,0,1.218)),g.X[0],g.X[2],mode,.232,black)
    b.finish(b=.004)
def enclosure(c,r):
    import steel
    # Service posts and inner fence. Offset measured from the actual infield.
    steel.fence(r,1,-7.8,176.,c,2.29,1.41,True)
    b=Batch('Karussell • service fence',c)
    for j,x,y,theta in [(0,-699.5,443.,-.9),(1,-711.57,428.3,.45),(2,-694.42,457.,-.89),(3,-713.5,436.24,.98)]:
        # Low utility boxes are clustered beside the access track.
        g=vis.place(b,x,y,theta)
        g.box((0,0,.321),(.5,.9,.85),mat['Anchor'])
        g.box((0,0,.889),(.54,.96,.31),mat['Galvanized' if j%2 else 'Fence green'])
        g.box((0,0,1.09),(.536,1.02,.063),mat['Post white'])
    # Continuous sponsor backplate along the concrete banking.
    s=np.linspace(52,71,39)
    p=r.xyz(s,-r.rail(s,-1)-1.08,ground=True)
    ax=np.gradient(p,axis=0);ax=norm(ax)
    for i in range(0,len(p),4):
        b.tubes(p[i]-.3*np.array(Z),p[i]+3.71*np.array(Z),.065,mat['Galvanized'])
    for i in range(0,len(p)-1):
        a=p[i];d=p[i+1]
        b.boxes((a+d)*.5+[0,0,2.86],[d-a,np.cross(Z,ax[i])*.069,[0,0,1.44]],mat['Post white'])
        b.boxes((a+d)*.5+[0,0,2.24]+np.cross(Z,ax[i])*.037,[d-a,np.cross(Z,ax[i])*.021,[0,0,.17]],mat['Paint R'])
    # Individual letters follow the shallow curvature and remain editable.
    for j,word in enumerate(['NORDSCHLEIFE','NÜRBURGRING','NORDSCHLEIFE']):
        for k,ch in enumerate(word):
            a=(j+.5)*6.1+52.3+(k-.5*(len(word)-1))*.464
            p0=r.xyz(a,-r.rail(a,-1)-1.023,2.831,True)
            u=r.u(a)
            label(c,p0,[-u[1],u[0],0.],Z,ch,.754,mat['Post black'])
    b.finish()
def install(roads,data,trace):
    c=collection('16  /  Beyond the fence')
    vis.populate(c,roads,data)
    signs(c,roads)
    enclosure(c,roads['K'])
    in_the_breeze(c)

def in_the_breeze(c):
    """Small fan flags: travelling folds leave the hoist attached to the pole."""
    b=Batch('Flagpoles',c)
    colors=[vis.coat('Bunting '+str(i),rgb,.652,sh=.07)for i,rgb in enumerate([
        (.57,.016,.014),(.009,.011,.012),(.71,.689,.615),(.815,.427,.012),(.009,.168,.045),(.026,.071,.28)])]
    specs=[(694.9,202.5,5.02,1.81,0),(679.8,246.7,4.26,1.52,1),(686.6,165.4,4.06,1.48,2),
           (714,223.,4.64,1.6,3),(681,264,4.82,1.84,4),(639.2,294.,3.71,1.47,0),
           (251.6,-461.,4.2,1.6,1),(248.,-394.4,3.84,1.37,0)]
    for i,(x,y,h,w,mode)in enumerate(specs):
        z=vis.terrain(x,y)
        b.tubes((x,y,z-.217),(x,y,z+h+.09),.027,mat['Galvanized'])
        a=.88+.121*sin(12.7*i)
        axis=np.array([cos(a),sin(a),0])
        bend=np.array([-sin(a),cos(a),0])
        u,v=np.meshgrid(np.linspace(0,1,31),np.linspace(0,1,16),indexing='ij')
        palette=[[1,0,3],[4,2,0],[0,2,0],[5,2,0],[1,2,0]][mode]
        k=(u if mode==1 else v)[:-1,:-1]
        p=np.round(k*300)/100
        ids=np.array(palette)[np.floor(p).astype('i')]
        if mode==4:
            ids=1+np.mod(np.floor(10*u[:-1,:-1]+.01)+np.floor(5*v[:-1,:-1]+.01),2).astype('i')
        anchor=np.array([x,y,z+h])+(w*(u-.13*u**2)+.022)[...,None]*axis-(v*w*.568+(.24+.13*sin(13*i))*u**1.65)[...,None]*np.array(Z)
        out=grid('Fan flag '+str(i+1),anchor,colors,c,ids=ids.ravel())
        out.shape_key_add(name='Hoist')
        times=np.arange(1,902,2)
        speed=2*pi*(1.39+.156*np.cos(i*3.18))
        now=(times-1)/30
        for harmonic,amp,rates in [(1,.099,1.),(2,.029,1.72)]:
            phase=9.12*harmonic*u+1.92*v+math.sin(i)+.44*np.cos(v*4+u*3)
            pos=(u**.8*w*amp)[:,:,None]
            t=now*speed*rates+.297*np.sin(now*2.85-i)+.927*i
            for fn,wave in [(np.sin,np.cos(t)),(np.cos,-np.sin(t))]:
                points=anchor+pos*(bend*fn(phase)[...,None]+.236*np.array(Z)*fn(phase+1.7)[...,None])
                sk=out.shape_key_add(name='Travelling fold')
                sk.slider_min=-1.;sk.slider_max=1.
                sk.data.foreach_set('co',np.ascontiguousarray(points,'f').ravel())
                key(sk,'value',times,wave)
    b.finish()

