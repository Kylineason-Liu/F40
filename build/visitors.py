"""Detail for the public area across the double fence at Brünnchen.
Everything lives in the scene and also shows up in reflections.
"""
from tailor import *
from palette import mat
rng=np.random.default_rng(98236)
costume=np.random.default_rng(157153)
def follow(p,upper,pose,marshal):
    # Hips are the rotation pivot. Feet and legs keep their contact points.
    shoulder=upper.finish(sm=True)
    pivot=V(p.at((0.,0.,.824)))
    shoulder.data.transform(M.Translation(-pivot))
    shoulder.location=pivot
    if marshal or costume.random()<.096:return
    begin,end=(245,553)if p.pos[0]>300 else (554,720)
    ids=np.arange(begin,end+1,4)
    track=motion['position'][np.searchsorted(motion['frame'],ids),:]-p.pos
    aim=np.arctan2(track@p.left,track@p.X[0])
    aim=np.unwrap(aim)
    aim-=round(np.median(aim)/tau)*tau
    amp=costume.uniform(.565,.785) if pose in (1,2) else costume.uniform(.243,.487)
    # Small change of posture and individually delayed tracking of the car.
    angle=amp*np.tanh(aim*1.33)
    nod=costume.uniform(.0,.061)*np.sin(.088*ids+costume.uniform(0,tau))
    tilt=-.028*np.sin(1.11*angle)
    key(shoulder,'rotation_euler',ids+costume.uniform(-2.41,3.92),np.c_[nod,tilt,angle])

def setup():
    global paints,clothes,rubber,window,hub,high,tail,plate,matte,jeans,skin,hair,hiVis,alb
    paints=[coat('Park • enamel %02d'%i,c,.32,.26,coat=.54)for i,c in enumerate([
      (.59,.59,.55),(.671,.622,.527),(.55,.612,.64),(.291,.308,.301),(.087,.11,.126),
      (.019,.025,.031),(.008,.009,.013),(.057,.056,.056),(.12,.133,.156),(.14,.023,.023),
      (.23,.025,.006),(.384,.083,.003),(.39,.251,.005),(.013,.047,.145),(.006,.074,.30),(.015,.04,.053)])]
    clothes=[coat('Fans • top %02d'%i,c,.77,sh=.081) for i,c in enumerate([(.008,.014,.019),(.017,.021,.024),(.07,.082,.09),(.016,.022,.08),(.287,.29,.305),(.548,.541,.59),(.661,.592,.523),(.388,.051,.021),(.048,.149,.312),(.029,.079,.114),(.065,.12,.072),(.249,.169,.042),(.154,.138,.102),(.496,.010,.009)])]
    skin=[coat('Fans • skin %02d'%i,s,.64)for i,s in enumerate([(.391,.203,.13),(.31,.121,.067),(.565,.343,.231),(.124,.063,.04),(.45,.226,.15)])]
    hair=[coat('Fans • hair %02d'%i,s,.64)for i,s in enumerate([(.018,.014,.009),(.045,.03,.014),(.241,.169,.094),(.079,.04,.018),(.161,.127,.093)])]
    jeans=[coat('Fans • denim %02d'%i,s,.81)for i,s in enumerate([(.039,.065,.111),(.047,.057,.055),(.022,.026,.038),(.173,.19,.23),(.20,.156,.121),(.098,.12,.14)])]
    hiVis=coat('Streckenposten • hi-vis',(.922,.131,.004),.731)
    rubber=coat('Park • rubber',(.008,.009,.01),.65)
    window=coat('Park • smoked windows',(.012,.021,.032),.161,.391,coat=.93)
    hub=coat('Park • alloy',(.271,.29,.305),.259,.869)
    high=coat('Park • headlamp',(.55,.594,.621),.116,.47,coat=.61)
    tail=coat('Park • red resin',(.30,.003,.002),.18,.128,coat=.84)
    plate=coat('Park • plate',(.682,.696,.653),.255,.183)
    matte=coat('Park • satin',(.082,.084,.086),.483,.56)
    alb=coat('Park • white',(.712,.724,.731),.637)
class Local:
    def __init__(self,batch,base,angle,scale=1.,up=None):
        self.b=batch;self.pos=np.array(base)
        self.up=np.asarray(up if up is not None else (0,0,1.))
        self.scaling=scale
        self.left=norm(np.cross(self.up,(cos(angle),sin(angle),0)))
        self.X=np.stack((np.cross(self.left,self.up),self.left,self.up))
    def at(self,p):
        return self.pos+(np.array(p)*self.scaling)@self.X
    def box(self,c,size,m,axis=None):
        self.b.box(self.at(c),np.asarray(size)*self.scaling,m,self.X if axis is None else axis@self.X)
    def tube(self,a,b,r,m,n=8,caps=True):
        self.b.tubes(self.at(a),self.at(b),r*self.scaling,m,n,caps)
    def surface(self,path,m,w=True):
        self.b.add(self.at(path),quads(path.shape,w)[:,::-1],m)
    def round(self,c,r,m,n=8,k=6):
        self.surface(sphere(c,r,n,k),m)
    def fold(self,pts,rs,m,n=8,guide=(0,1,0)):
        self.surface(sweep(pts,rs,n,guide,1),m)
def pick(a):
    return a[rng.integers(0,len(a))]
def parked(loc,paint,style,lights=True):
    v=loc
    vanish=style=='van'
    cab=style=='camper'
    trunk=style=='wagon'
    saloon=style=='coupe'
    stretch=1.21 if cab else 1.115 if vanish else 1.02 if trunk else 1.
    right=1.93*stretch
    left=-2.103*stretch
    ht=1.98 if vanish else 2.75 if cab else 1.63 if trunk else 1.29 if saloon else 1.46
    base=.968 if vanish or cab else .908 if trunk else .808 if saloon else .87
    W=.995 if cab else .96 if vanish else .876
    belly=[
        (left-.05,0,.49,.67,.124),(left+.01,0,.521,W*.967,.289),
        (left+.22,0,base*.58,W,.438*base),
        (-1.42,0,base*.59,W,.454*base),(-.7,0,base*.596,W,.445*base),
        (.73,0,base*.57,W,.423*base),
        (right-.35,0,.459,W,.34),(right,0,.447,W*.961,.284),
        (right+.098,0,.434,W*.847,.186),(right+.11,0,.438,W*.7,.071)]
    v.surface(loft(belly,18,1,.329,axis=0),paint)
    for side in (-1,1):
        for j in (-1,1):
            x=j*1.32*stretch
            rad=.341 if cab or vanish else .311
            v.tube((x,side*(W-.2),rad),(x,side*(W+.047),rad),rad,rubber,14)
            v.tube((x,side*(W+.05),rad),(x,side*(W+.061),rad),rad*.611,hub,14)
            v.tube((x,side*(W+.063),rad),(x,side*(W+.067),rad),rad*.364,matte,10)
        v.box((left+.013,side*W*.789,base*.792),(.143,.311,.151),tail)
        v.box((right+.013,side*W*.729,base*.702),(.147,.374,.135),high)
        v.box((.06,side*W*.998,.24),(2.2,.023,.091),rubber)
        v.box((.503,side*W*1.10,base+.091),(.156,.193,.107),paint)
        v.box((.457,side*W,base+.053),(.124,.167,.047),matte)
    v.box((right+.104,0,.419),(.066,1.019,.18),rubber)
    v.box((right+.148,0,.384),(.021,.45,.119),plate)
    v.box((left-.05,0,.497),(.041,.48,.113),plate)
    v.box((left-.013,0,.305),(.106,1.59,.119),matte)
    if cab:
        v.box((-.647,0,1.61),(3.669,1.986,2.024),paint)
        for k in(-1,1):
            v.box((-.665,k*.994,1.879),(2.8,.026,.55),window)
            v.box((-1.012,k*1.012,1.879),(.21,.018,.562),paint)
            v.box((-.59,k*1.008,1.182),(3.62,.025,.1),matte)
        v.box((-.614,0,2.677),(1.07,1.1,.13),plate)
        v.box((1.263,0,1.371),(.178,1.846,1.122),paint)
        v.box((1.411,0,1.4),(.38,1.664,.68),window)
        return
    spec=[(base-.19,-.279,0,1.37,W*.96),(base-.016,-.29,0,1.419,W*.959),(base+.026,-.295,0,1.396,W*.953)]
    l2=left+.15 if vanish else left+.317 if trunk else left+.93 if saloon else left+.641
    r2=1.01 if vanish else .232 if saloon else .487
    if vanish:spec=[(base-.23,-.30,0,1.89,W*.95),(base+.02,-.30,0,1.87,W*.953)]
    center=(l2+r2)/2;half=(r2-l2)/2
    spec.extend([(ht-.118,center,0,half+.035,W*.84),(ht-.03,center,0,half,W*.799),(ht-.024,center,0,.001,.001)])
    v.surface(loft(spec,16,1,.354),window)
    v.surface(loft([(ht-.103,center,0,half+.083,W*.855),(ht-.023,center,0,half,W*.803),(ht+.003,center,0,half*.857,W*.712),(ht+.005,center,0,.01,.01)],16,1,.369),paint)
    for j in (-1,1):
        for start,end,rad,m in [(-2.045 if vanish else -1.538,l2+.125,.091 if trunk else .072,paint),
                                (-.566,-.525,.041,matte),
                                (1.424 if vanish else .955,r2-.03,.048,paint)]:
            v.tube((start,j*W*.849,base-.021),(end,j*W*.773,ht-.084),rad,m,6)
    v.box((0,0,.201),(3.58,1.38,.158),rubber)
def guest(p,marshal=False,pose=None):
    # Generic track visitors. Held cameras and hands differ by viewing direction.
    fixed=p.b
    upper=Batch('Tribune • sideline observer',fixed.col)
    p.b=upper
    fabric=pick(clothes)
    trousers=pick(jeans)
    if marshal:fabric=trousers=hiVis
    face=pick(skin)
    h=pick(hair)
    width=rng.uniform(.87,1.18)
    stance=rng.uniform(.09,.236)
    lean=rng.uniform(-.072,.128)
    hue=rng.random()
    if pose is None:pose=0 if marshal else int(rng.choice([0,0,0,1,1,2,2,3]))
    tiny=rng.random()<.23 and not marshal
    shorts=tiny and hue>.42
    coat0=[
       (.775,0,0,.137,.179*width),(.804,0,0,.151,.191*width),
       (.934,0,0,.132,.176*width),(1.02,0,0,.131,.173*width),
       (1.28,lean*.77,0,.147,.207*width),(1.366,lean,0,.14,.222*width),
       (1.418,lean,0,.119,.194*width),(1.46,lean,0,.09,.102),
       (1.47,lean,0,.047,.07)]
    def wrinkle(x,y,z,t):
        dr=1+.041*np.sin(t*3+.54*np.sin(t*4)+z*42.)+.035*np.sin(t*2-z*27.+2*np.sin(t))
        return x*dr,y*dr,z
    p.surface(loft(coat0,14,2,.868,warp=wrinkle),fabric)
    if not marshal:
        rib=costume.random()
        if rib<.46:
            # Ribbed collar and sleeves, dark zips or a two-tone sports top.
            p.round((lean+.014,.0,1.449),(.089,.123,.038),fabric,10)
            p.round((lean-.109,.0,1.379),(.084,.154,.079),fabric,9)
            p.tube((.146,0.,.833),(.14+lean,0.,1.39),.009,rubber)
        elif rib>.73:
            u=1.115+costume.random()*.106
            p.surface(loft([(u,.73*lean,0,.154,width*.207),(u+.051,.79*lean,0,.158,.216*width)],14,1,.876),alb if rib<.863 else matte)
        elif rib>.62:
            p.tube((lean+.164,0.,1.26),(lean+.164,0.,1.295),.037,alb)

    neck=(.02+lean,0.,1.532)
    p.tube((lean,0,1.411),neck,.069,face,8)
    p.surface(loft([(1.46,lean+.078,0,.047,.05),(1.529,lean+.047,0,.093,.081),
                    (1.61,lean+.04,0,.106,.089),(1.69,lean+.034,0,.101,.084),
                    (1.731,lean+.025,0,.072,.073),(1.751,lean+.028,0,.002,.003)],10,1),face)
    p.round((lean+.144,0,1.576),(.026,.023,.032),face)
    brow=costume.uniform(-.019,.024)
    p.round((lean+.011,0,1.671+brow),(.119,.099,.086),h,12)
    p.round((lean-.023,0,1.614),(.072,.096,.078),h,10)
    if hue>=.42 and costume.random()<.24:
        p.round((lean-.067,.0,1.474),(.075,.108,.182),h,11,7)
    for sign in (-1,1):
        p.round((lean+.043,.09*sign,1.586),(.021,.009,.029),face,7)
        if hue<.57:
            p.tube((lean+.13,.029*sign,1.618),(lean+.126,.066*sign,1.622),.0078,h,6)
    if .32<hue<.51:p.round((lean+.099,0,1.507),(.059,.071,.046),h,9)

    if hue<.42 or marshal:
        cap=pick(clothes) if not marshal else plate
        p.round((lean+.026,0,1.702),(.12,.1,.078),cap,10)
        p.box((lean+.14,0,1.68),(.166,.172,.014),cap)
    elif hue>.732:
        p.round((lean-.062,0,1.556),(.082,.094,.145),h)
    if pose==1:
        p.box((lean+.234,0,1.612),(.095,.186,.109),rubber)
        p.tube((lean+.282,0,1.622),(lean+.46,0,1.625),.062,hub if hue<.31 else rubber)
        p.tube((lean+.443,0,1.625),(lean+.507,0,1.624),.069,rubber)
    if pose==2:
        p.box((lean+.396,0,1.519),(.023,.148,.083),rubber)
    if marshal:
        for z in (.974,1.125):
            p.surface(loft([(z,.012,0,.153,.199*width),(z+.064,.012,0,.155,.204*width)],12,1,.84),alb)
    if hue<.17 and not marshal:
        p.round((lean-.157,0,1.123),(.124,.174,.26),pick(jeans),10)
        for s in [-1,1]:
            p.tube((lean+.123,s*.13,1.12),(lean+.04,s*.13,1.423),.02,rubber)
    # Matching shoes, individual weight shift and stagger.
    boot=rubber if costume.random()<.73 else plate
    for sign in (1,-1):
        p.b=fixed
        y=.211*width*sign
        # Feet are independently staggered with a small bend in the knees.
        a=rng.uniform(-.176,.13)
        pick([rubber,rubber,matte,plate])
        p.round((a+.055,sign*stance,.077),(.133,.063,.06),boot,10)
        p.round((a+.056,sign*stance,.039),(.142,.063,.032),rubber if boot==plate else matte,10)

        knee=[a*.47+.049,.511*sign*(.087+stance),.484]
        ankle=[a,sign*stance,.105]
        p.fold([ankle,[(a*.91),stance*sign,.274],knee],[.056,.077,.07],trousers if not shorts else face)
        p.fold([knee,[.011+(.3*a),.11*sign,.612],[0,.094*sign,.783],[0,.094*sign,.889]],[.073,.095,.105,.101],trousers)
        p.b=upper
        shoulder=(lean,y,1.338)
        if pose==0:
            hand_x=costume.uniform(.014,.231)
            elbow=(.07+lean,y*costume.uniform(1.02,1.36),1.072)
            hand=(hand_x+lean,y*.927,costume.uniform(.808,.943))
        elif pose==1:
            elbow=(.191+lean,y*1.3,1.246)
            hand=((.30 if sign>0 else .23)+lean,.086*sign,1.562)
        elif pose==2:
            elbow=(.202+lean,y*1.128,1.223)
            hand=(.393+lean,.085*sign,1.497)
        else:
            elbow=(.097+lean,y*1.22,1.117)
            hand=(.195+lean,-.113*sign,1.117+.069*sign)
        # Two-tone sleeves and hands.
        mid=np.array(shoulder)*.5+np.array(elbow)*.5
        p.fold([shoulder,mid,elbow],[.087,.074,.061],fabric)
        p.fold([elbow,np.array(elbow)*.6+np.array(hand)*.4,hand],[.063,.055,.041],face if tiny else fabric)
        p.round(shoulder,(.092,.081,.087),fabric)
        p.round(elbow,(.064,.06,.064),face if tiny else fabric)
        p.round(hand,(.055,.042,.062),face)
        if hue>.56:p.round((lean+.11,.049*sign,1.619),(.041,.047,.029),window)
    p.b=fixed
    follow(p,upper,pose,marshal)
    return p
def shelter(p,size,m):
    for i in (-1,1):
        for j in(-1,1):
            p.tube((i*size*.489,j*size*.489,-.43),(i*size*.489,j*size*.489,2.),.026,hub)
    a=loft([(1.96,0,0,.5*size,.5*size),(2.26,0,0,.506*size,.506*size),(2.82,0,0,.156*size,.07),(2.84,0,0,.006,.01)],20,1,.139)
    p.surface(a,m)
    p.box((0,0,.637),(2,.85,.076),matte)
    p.tube((0,0,-.16),(0,0,.627),.071,matte)

def terrain(x,y):
    return bilinear(dtm,(np.array(y)-gx)/dx,(np.array(x)-gx)/dx)
def place(b,x,y,yaw,scale=1.0,road=False):
    center=terrain(x,y)
    up=norm(np.array([(terrain(x-1.3,y)-terrain(x+1.3,y))/2.6,(terrain(x,y-1.3)-terrain(x,y+1.3))/2.6,1.0]))
    return Local(b,(x,y,center-(.049 if road else .018)),yaw,scale,up if road else None)
def motorway(c):
    b=Batch('Brünnchen • parked cars and paddock',c)
    filled=[]
    for i,row in enumerate([[(703,225), (708,189), (770,150)], [(729,225),(735,194),(749,149)], [(738,231),(746,197),(773,159)]]):
        for (x0,y0),th,slots in zip(row,[pi-.04,pi+.1,pi/2-.115],[12,8,20]):
            if y0==149 or y0==159:continue
            for a in range(slots):
                if rng.random()<.32:continue
                x=x0-3.12*a*sin(th)+rng.uniform(-.43,.43)
                y=y0+3.12*a*cos(th)+rng.uniform(-.48,.48)
                if any(np.hypot(u-x,v-y)<3.13 for u,v in filled):continue
                if y0==150 and any(np.hypot(u-x,v-y)<6.3 for u,v in filled):continue
                filled.append((x,y))
                ang=th+np.pi*(rng.random()>.59)+rng.uniform(-.097,.097)
                style=pick(['wagon','golf','wagon','coupe','golf','coupe','coupe','van','van','camper'])
                color=pick(paints[:3] if style=='camper' else paints)
                p=place(b,x,y,ang,rng.uniform(.93,1.04),True)
                parked(p,color,style)
    for x,y,angle,style in [(711,211,.24,'van'),(716,198,1.38,'camper'),(687,270,pi*.76,'van'),(671,277,-.66,'van'),(643,295,.15,'golf'),(714,247,.18,'coupe'),(251,-475,1.14,'van'),(255,-434,1.4,'golf')]:
        parked(place(b,x,y,angle,1.,True),pick(paints[:6]),style)
    log("Vehicles",len(filled)+8)
    # The public viewing area is separated from the parking apron.
    for x,y,angle,l in [(690,228,-1.536,39),(693,188,-1.556,32),(703,184,-.201,36)]:
        q=np.array([x,y])
        axis=np.array([cos(angle),sin(angle)])
        for i in range(0,l,3):
            a=q+axis*i;z=terrain(*a)
            c0=(*a,z);a2=a+axis*3
            b.tubes((*a,z-.24),(*a,z+.94),.063,mat['Earth'])
            for level in [.39,.84]:b.tubes((*a,z+level),(*a2,terrain(*a2)+level),.038,mat['Earth'],6)
    for x,y,a,size,m in [(697,207,0.,3.3,clothes[4]),(703,164,-.22,4.,plate),(676,270,-.83,3.85,clothes[6]),(694,239,.1,3.,clothes[3]),(244,-480,.21,2.77,clothes[9]),(716,160,.22,3.,clothes[2])]:
        shelter(place(b,x,y,a),size,m)
    b.finish()
def fans(c,roads):
    b=Batch('Brünnchen • public enclosure',c)
    def group(path,q,face,ends=np.pi):
        n=0
        for xy in path:
            for row in range(2):
                if rng.random()>(q if row==0 else q*.42):continue
                j=xy+np.array([rng.uniform(.03,.254)+1.*row,rng.uniform(-.17,.17)])
                a=face+rng.uniform(-.47,.47)+(-.23 if rng.random()<.27 else .26)
                guest(place(b,j[0],j[1],a,rng.uniform(.908,1.106)))
                n+=1
        return n
    n=0
    for x,y,u,v,den in [(625,287.5,648,280,.23),(649,280,667,267,.59),(668,267,677,255,.72),(677,254,680,232,.81),(680,231,683,194,.69),(683,188,685,159,.32),(685,158,685,147,.648),
                         (696,233,696,199,.191),(244,-423,246,-447,.48),(246,-454,247,-474,.67),(244,-397,244,-414,.38)]:
        d=np.hypot(u-x,v-y)
        path=np.linspace((x,y),(u,v),round(d/.86))
        n+=group(path,den,np.arctan2(v-y,u-x)-pi/2)
    # Marshals behind the guardrails.
    entries={'K':[(24,-1),(102,1),(135,1)],'B':[(2373,-1),(2508,1),(2163,1)],'P':[(3319,1),(3899,1),(3717,-1)]}
    for k,sites in entries.items():
        r=roads[k]
        for s,h0 in sites:
            for kx in [0,1]:
                t=s+1.51*kx
                d=h0*(r.rail(t,h0)+.88)
                if abs(d)>23:continue
                pos=r.xyz(t,d,-.053,True)
                a=np.arctan2(*r.u(t)[::-1])-h0*1.91
                guest(Local(b,pos,a,rng.uniform(.94,1.07)),True,0 if kx==0 else 3)
                n+=1
    b.finish(sm=True)
    log('Park spectators and marshals',n)
def populate(c,roads,data):
    global dtm,gx,dx,motion
    motion=data
    q=np.load(AS/'Survey/Landscape.npz')
    dtm=q['elevation']*.01;gx=q['x'][0];dx=q['x'][1]-gx
    setup()
    motorway(c)
    fans(c,roads)
