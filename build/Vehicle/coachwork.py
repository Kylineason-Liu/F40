"""Seat restraint through the two shell returns, recessed central tunnel,
low parking lever and lacquered selector cap. Local units are millimetres.
The metalwork is sized from the 1990 cabin photographs, not factory drawings.
"""
from forge import *

def harness(h):
    # Each row gives the position and cross-belt orientation. The woven
    # webbing turns onto the bolster, then feeds through the shoulder eye.
    stations=[
        (2100,544,213,0.,1.,0.),
        (2100,546,252,0.,1.,0.),
        (2100,546,316,0.,.849,.527),
        (2101,546,329,.0,.72,.694),
        (2105,546,337,.0,.622,.78),
        (2117,543,340,.0,.63,.78),
        (2146,533,346,.071,.635,.78),
        (2192,514,368,.17,.724,.687),
        (2222,505,398,.251,.85,.43),
        (2252,498,451,.355,.916,.031),
        (2282,497,505,.392,.912,-.09),
        (2303,496,562,.371,.904,-.183),
        (2332,494,621,.269,.94,-.22),
        (2361,485,680,.11,.978,-.145),
        (2391,470,736,-.05,.96,.046),
        (2415,461,771,-.04,1.,.041),
        (2427,458,781,-.03,1.,0.),
        (2446,457,784,0,1.,0.),
        (2483,457,784,0,1.,0.),
        (2497,458,784,0,1.,0.),
        (2530,477,780,-.439,.904,.0),
        (2579,506,764,-.412,.914,.0)]
    profiles=[pchip(*enumerate(x))for x in zip(*stations)]
    def locate(t):
        x,y,z,ax,ay,az=[fn(t) for fn in profiles]
        return V((x,h*y,z)),V((ax,h*ay,az)).normalized()
    t0=lin(0.,len(stations)-1,187)
    def at(k,u=0.,e=0.):
        m,B=locate(k)
        direction=(locate(k+.013)[0]-locate(k-.013)[0]).normalized()
        n=direction.cross(B).normalized()*h
        return m+B*u+n*(e-.74*(u/21.)**2)
    belt=rows('Seat belt', [[at(t,x)for x in lin(-20.9,20.9,9)]for t in t0],
         'ribbon',solid=-1.83,flip=h<0)
    for j in (-1,1):
        wire('Belt • web edge', [at(t,20.82*j) for t in t0],1.024,'black')
        wire('Restraint • selvedge', [at(t,18.8*j,1.)for t in t0],.437,'gaiter')
        line=[[at(t,17.56*j,1.01),at(t+.039,17.56*j,1.01)] for t in lin(5.2,16.56,180)]
        wire('Belt • stitch loops',line,.265,'black',res=0)
    foot,_=locate(.0)
    block('Restraint • bottom shoe', foot - Z * 10, (22, 51, 34), 'iron', 5)
    cyl('Restraint • washer', foot - X * 11 - Z * 7, X, 11.3, 2.2, 'bright steel', .83, 28)
    cyl('Restraint • securing nut', foot - X * 14 - Z * 7, X, 7, 6.51, 'polish', .77, 6, sm=False)
    top,axis=locate(len(stations)-1.)
    rod('Restraint • shoulder boss',top,top+V((35,h*17,0)),14.5,'black',30,1)
    block('Restraint • pivot cover',top+V((6.,0.,1.)),(27,49,18),'heater duct',5)
    cyl('Restraint • shoulder stud',top+Z*10.,Z,9.,4.,'anodised',1,24)
    cyl('Restraint • stud centre',top+Z*12.,Z,6.,3.,'iron',1,6,sm=False)
    # Slot cut completely through the bright-steel tongue.
    t=11.06
    ctr,along=locate(t)
    tangent=(locate(t+.04)[0]-locate(t-.04)[0]).normalized()
    normal=tangent.cross(along).normalized()*h
    lateral=normal.cross(tangent).normalized()
    block('Belt • lock slide',ctr+normal*3.,(13,54.,23.),'black',4.03,(normal,lateral,tangent))
    block('Belt • cushion',ctr+normal*8.,(6.,44.,14.),'heater duct',2.46,(normal,lateral,tangent))
    origin=ctr+normal*9.
    def tab(x,y):return origin+x*lateral+y*tangent
    outer=rr(0,-22,22.,36.,3.86);hole=rr(0,-30,14.,9.,1.61)
    patch('Belt • latch',outer,[hole],tab,'bright steel',step=2.,solid=-3.27)
    for path in [outer,hole]:wire('Belt • coined rim',[tab(*p)+normal*1.13 for p in path],.745,'iron',True,res=2)


def floor_console():
    # Road car: offset shift gate, a much lower parking handle, and a
    # genuine open stowage pocket below the grip.
    from materials import shader
    shader('Brake • release',(.09,.083,.078),.361,.319,.359,noise=412.,grain=.000049)
    shader('Gaiter • grain',(.0124,.0113,.0127),.034,.431,.285,.11,.319,noise=1249.,grain=.000283)
    shader('Thread • warm',(.051,.048,.047),.07,.661,.224,noise=1890.,grain=.000071)
    shader('Pocket • flock',(.0036,.0039,.0044),.045,.617,.267,noise=1425.,grain=.000317)
    # Cushion, controls and steering locations were checked against
    # a wide driver-door view as well as the selector close-up.
    import forge
    present=set(forge.master.children)
    block('Centre tunnel • core',(2124,12,276),(1072,170,75.5),'alcantara',12)
    outside=rr(2124,12,1072,170,9.,13)
    mouth=rr(1919,28.,104.2,78.,8.53,13)
    box=rr(2196,21.6,383.,77.,5.73,13)
    def top(x,y):
        v=fade(74.,86.,abs(y-12.))
        return x,y,374.55-4.81*v*v-1.2*exp(-((x-1787.)/2.56)**2)
    patch('Centre tunnel • flocked upper field',outside,[mouth,box],top,'alcantara',5.12,cn=True,flip=True)
    walls=[list(map(lambda p:top(*p),outside))]
    for i,z in ((.66,367.),(1.42,359.),(1.42,298.)):
        walls.append([(a,b,z)for a,b in rr(2124,12,1072+2*i,170+2*i,9.,13)])
    rows('Centre tunnel • curved sides',walls,'alcantara',close=True)
    for j,hole in enumerate([mouth,box]):
        profile=[[(x,y,z)for x,y in hole]for z in [374.5,373.73,370.11,366.21,351.,323.]]
        rows('Recess • throat',profile,'Pocket • flock',close=True)
        prism('Recess • lining',profile[-1],Z*(-4.3),'Pocket • flock',1.18)
        wire('Centre tunnel • trim',[(x,y,374.39)for x,y in hole],1.255,'alcantara',True,res=2)
    wire('Handbrake • recessed piping',[(x,y,373.08)for x,y in rr(2196,21.6,380.,74.,5.35,13)],1.43,'Duct • cavity',True,res=3)
    wire('Antracite • diagonal join',[top(1787.,y)for y in lin(-73,97,115)],.76,'gaiter',res=1)
    for j in (-1,1):
        wire('Centre tunnel • joint',[(1787.,12.+j*86.,z)for z in lin(221.,368.,10)],.77,'alcantara')
    # Shifter sphere and chromed sloping stem. The neutral throw crosses
    # the Z=378.9 mm plate on the slot centreline.
    g=V((1911.8,28.,584.))
    a=V((1919.43,28.,366.8))
    ray=(g-a).normalized()
    rod('Selector • chrome stem',a,g,5.216,'chrome',48)
    turn('Selector • chrome collet',g,ray,[(-32.14,5.25),(-31.84,7.32),(-31.21,7.83),(-30.14,7.88),
           (-28.1,7.),(-26.,8.8),(-24.3,10.),(-22.9,10.18),(-21.,9.27)],'chrome',52)
    cyl('Selector • chrome locknut',g-28.8*ray,ray,8.6,4.12,'bright steel',.68,6,sm=False)
    ball('Gear knob',g,(23.5,23.5,23.5),'enamel',n=96)
    for d,t in [(-4.45,'R 2 4'),(4.45,'1 3 5')]:
        badge('Knob legend',g+X*d+Z*23.5,-Y,-X,t,7.31,'white',depth=.047)
    # Handle pivot below the cutout. Most of the bright release is hidden
    # inside the moulded cap, as seen from the passenger seat.
    p=V((2138.,21.6,388.1));v=V((1.,0.,-.106)).normalized()
    up=v.cross(Y).normalized()
    turn('Handbrake • grip',p,v,[(-.36,10.81),(.23,14.94),(1.15,16.23),(3.3,16.73),
             (8.7,17.15),(46,17.36),(88.,17.18),(103.8,16.42),(105.4,15.13),(108.,14.)],'hide',58)
    turn('Release • plunger',p,v,[(-9.7,4.26),(-8.92,6.37),(-7.92,6.66),(-.11,6.5),(.19,6.2)],'Brake • release',40)
    for j in (1.3,3.7,104.3):
        ring('Handbrake • join',p+j*v,v,16.35,.699,'Switch • bakelite',48,8)
    wire('Handbrake • mould parting line',[p+t*v+up*r for t,r in [(3,16.7),(9,17.1),(46,17.29),(88,17.165),(103,16.32)]],.454,'Gaiter • grain')
    # Leather bellows sit under the back edge of the handle. Ruled cloth
    # cross-sections grow into a boot that folds back into the tunnel.
    cm=[(100.,16.,15.,1.7),(104.,17.21,16.5,1.5),(110.,18.52,18.66,1.1),
        (122.,21.8,19.71,-.1),(143.,23.71,21.13,-2.),(162.,25.,23.,-2.63),
        (185.,25.54,24.,-3.93),(207.,28.6,24.,-6.08),(223.,31.,21.4,-9.3),
        (239.,33.8,19.4,-13.84),(246.,34.,18.47,-19.)]
    fy,fz,dz=[pchip(*[(x,values[i])for x,*values in cm])for i in range(3)]
    def surf(t,theta,lift=0.):
        wav=sin(t*.178+1.67*cos(theta*2.56+.0047*t))
        b=fade(104.,123.,t)*fade(247.,216.,t)
        scale=b*(1.32*wav-2.61*max(0,wav)**4+.59*sin(t*.33+theta*3.))
        sy,sz=cos(theta),sin(theta)
        return p+t*v+Y*((fy(t)+scale+lift)*sy)+up*((fz(t)+scale+lift)*sz+dz(t))
    grid('Handbrake • pleated gaiter',lin(0,TAU,65)[:-1],lin(100.,246.,95),lambda a,t:surf(t,a),'Gaiter • grain',close=True,cap=True)
    for i in [-1.,1.]:
        angle=pi/2+i*.117
        wire('Handbrake • gaiter seam',[surf(t,angle,.21)for t in lin(110,242,94)],.831,'black')
        wire('Handbrake • stitching',[[surf(t+s,angle+.075*i,.62)for s in (0.,1.4)]for t in lin(112.,239.,43)],.241,'Thread • warm',res=1)
    for j in range(2):
        v0=V((2375.,21.6+(2*j-1)*24.5,352.4))
        cyl('Handbrake • retainer',v0,Z,6.,8.,'iron',1.,12)

    for ob in set(forge.master.children)-present:
        ob.location+=V((.056,-.012,-.068))

def legend_wrap(scene):
    # Conform the enamel inscriptions to the top of the sphere.
    centre=position((1855.8,16.,516.))
    count=0
    for ob in scene.objects:
        if ob.type!='MESH' or not ob.name.startswith('Knob legend'):continue
        # Split type triangles before projection. Long straight chords
        # from the flat font can otherwise sink into the sphere.
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
        m=ob.matrix_world.copy()
        inv=m.inverted()
        for v in ob.data.vertices:
            x,y,z=m@v.co-centre
            height=sqrt(.023586**2-x*x-y*y)+.41*(z-.0235)
            v.co=inv@(centre+V((x,y,height)))
        ob.data.update()
        count+=1
    assert count==2,count


def feet():
    """Drilled aluminium pedal faces and small countersinks in the return."""
    def foot(name,o,u,n,w,h,columns,rows_n,dx,dy,r,material):
        outline=rr(0.,0.,w,h,min(8,h*.09),8)
        holes=[];angle=lin(0.,TAU,21)[:-1]
        for x in (np.arange(columns)-(columns-1)*.5)*dx:
            for y in (np.arange(rows_n)-(rows_n-1)*.5)*dy:
                holes.append([(x+r*cos(t),y+r*sin(t))for t in angle])
        def at(a,b,d=0.):
            return o-Y*a+u*b+n*(d+.941-(a*a+.14*b*b)*.000739)
        patch(name,outline,holes,at,material,6.5,cn=True)
        patch(name+' • backing',outline,holes,lambda a,b:at(a,b,-6.3),material,7.,cn=True,flip=True)
        rows(name+' • rim',[[at(x,y,z)for x,y in outline]for z in [0,-6.3]],material,close=True)
        for i,hole in enumerate(holes):
            rows(name+' • drilling',[[at(x,y,d)for x,y in scale2(hole,k)]for k,d in
                [(1.,0.),(.829,-.89),(.829,-5.75),(.971,-6.31)]],
                 ('bright steel','iron')[material=='dark'],close=True)
    u=V((-.27,0.,1.)).normalized()
    n=V((1.,0.,.27)).normalized()
    for j in range(3):
        q=V((1384 if j==0 else 1388,210+102*j,281 if not j else 327))
        rod('Pedal • arm',q-X*13,V((1341.,q.y,510.)),9.52,'anodised',32)
        block('Pedal • mount',q-X*8.,(17.,25.,42.),'iron',4.1,(n,Y,u))
        if j:
            foot('Pedal',q,u,n,70.6,96.3,4,5,15.83,17.33,5.42,'satin alloy')
        else:
            block('Throttle • rubber face',q,(17.,51.,175.),'black',6.74,(n,Y,u))
            for x in (-12.,1.,14.):
                for y in range(-71,75,17):
                    cyl('Throttle • traction',q+n*8.81+Y*x+u*y,n,4.61,1.7,'iron',.63,18)
    n=V((1.,0.,.36)).normalized();u=V((-.36,0.,1.)).normalized()
    foot('Dead pedal',V((1466,552,301)),u,n,58.,224.,3,12,16.2,17.6,5.32,'satin alloy')

