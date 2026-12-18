"""Finish the camera-side cabin. Local patches and trim move with the car."""
from stock import *
import wear
from tailor import loft,blend,sphere
from mathutils import geometry
def mats(kind):return bpy.data.materials['Strada • '+kind]
def textiles():
    for k,c,bump,sh in [('Nap',(.0347,.0334,.0383),.000448,.24),('Felt',(.026,.0258,.0303),.000496,.223)]:
        g=simple(mats(k),c,.823,spec=.16,sheen=sh)
        hair=g.weave('scuba_suede',.312)
        fleck=g.weave('velour_velvet',.434)
        nap=g.noise(482,2,.646,.176)
        low=g.noise(15.4,5,r=.573,distort=.12)
        tex=g.mix(g.mix(hair,fleck,op='MIX',fac=.465,x=-983,y=-307),nap,op='MIX',fac=.47,x=-784,y=-349)
        light=g.coloration(low,.812,1.212,.224,.763,y=503)
        colour=g.coloration(tex,.299,1.82,.352,.638,src=light,y=274)
        g.set(Base_Color=g.ao(colour,.053,.69),Roughness=g.range(hair,.635,.89,.31,.68,-699,-181),Normal=g.emboss(tex,bump,.809),Sheen_Roughness=.826)
        wear.plush(g,.333,.112,.573)
    g=simple('wheel leather',(.0171,.01592,.01555),.376,spec=.275,clear=.103,gloss=.393)
    grain=g.weave('brown_leather',.586)
    pepper=g.noise(1852,1.7,.641,.47)
    creases=g.noise(57.,6,.49,.27)
    grain0=g.mix(grain,pepper,op='MIX',fac=.125,x=-1139,y=-348)
    cell=g.n('TexVoronoi',-1699,-984)
    cell.feature='DISTANCE_TO_EDGE';cell.voronoi_dimensions='3D'
    g.put(g.pos,cell.inputs['Vector']);g.put(377.,cell.inputs['Scale'])
    islands=g.range(cell.outputs['Distance'],.09,.91,.0,.174,-1398,-905)
    hard=g.mix(grain0,islands,op='MIX',fac=.417,x=-901,y=-548)
    color=g.coloration(hard,.43,1.576,.335,.707)
    touched=g.range(creases,.279,.512,.26,.752,-371,55)
    g.set(Base_Color=color,Roughness=touched,Normal=g.emboss(hard,.000478,.743))
    g=simple(mats('Wheel alloy'),(.058,.059,.061),.361,.593)
    n=g.noise(28,2.3,c=g.bind(g.pos,(18,1.,95),-2084,-411))
    g.set(Base_Color=g.coloration(n,.652,1.34),Roughness=g.range(n,.23,.394),Normal=g.emboss(n,.000029,.39),Anisotropic=.46) if 'Anisotropic' in g.slots else g.set(Base_Color=g.coloration(n,.72,1.25),Roughness=g.range(n,.215,.454),Normal=g.emboss(n,.000046,.38))
    g=create('Strada • Cone bolt',(.297,.268,.228),.325,.939)
    a=g.noise(228,4.5)
    g.set(Base_Color=g.coloration(a,.75,1.16),Roughness=g.range(a,.17,.48))
    g=simple(mats('Gear stalk'),(.789,.786,.751),.116,.971)
    n=g.noise(64.,4.1,c=g.bind(g.pos,(47,43,1.36),-2042,16))
    g.set(Roughness=g.range(n,.096,.234),Normal=g.emboss(n,.000028,.233))
    g=simple(mats('Black resin'),(.0039,.0049,.0059),.141,.029,.439,.78,.068)
    g.set(Coat_Roughness=g.range(g.noise(181.,4.22),.027,.161))
    g=simple(mats('Sulphur'),(.843,.492,.006),.273,.13,.39,.75,.124,br=.048)
    for name in ['fabric','ribbon','hide']:
        m=bpy.data.materials.get(name)
        if not m:continue
        g=Film(m)
        if name=='fabric':
            h=g.weave('denim_fabric_05',.277)
            c=g.coloration(h,.32,1.63,.24,.71)
            g.set(Base_Color=c,Normal=g.emboss(h,.000661,.673))
def clocks():
    g=simple(mats('Gauge graphite'),(.0221,.0197,.0194),.67,spec=.24,br=.08)
    g.set(Base_Color=g.coloration(g.noise(211.,2.6),.81,1.232))
    g=simple(mats('Print'),(.801,.826,.745),.51,spec=.33,br=.107)
    g=simple(mats('Bezel'),(.021,.021,.023),.341,.363,.392,.25,.24)
    g.set(Normal=g.emboss(g.noise(1354,1.8),.000057,.31))
    g=simple(mats('Needle'),(.931,.835,.617),.31,.245,.497,.13,.19,br=.218)
    # Thin cover glass with two internal reflections and a soft antireflection layer.
    t=mats('Sapphire').node_tree
    for n in t.nodes:
        if n.type=='MATH' and n.operation=='MULTIPLY':
            n.inputs[1].default_value=.897
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.968,.973,.948,1.)
        if n.type in ('BSDF_GLOSSY','BSDF_ANISOTROPIC'):
            n.inputs[0].default_value=(.728,.785,.844,1.)
            n.inputs['Roughness'].default_value=.056
def loop(x,y,a,b,rad):
    p=[]
    for signa,signb,k in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
        for t in np.linspace(k*pi/2,(k+1)*pi/2,14):
            p.append((x+signa*(a*.5-rad)+rad*cos(t),y+signb*(b*.5-rad)+rad*sin(t)))
    return p
def gate(c,base):
    g=create('INOX • brushed gate',(.586,.604,.637),.239,.958)
    g.pos=g.n('TexCoord',-2430,-413).outputs['Object']
    tilt=g.bind(g.pos,(.27,29.,1.),-2011,56)
    striae=g.noise(113.,2.,c=tilt)
    z=g.noise(9.35,3.)
    h=g.mix(striae,z,op='MIX',fac=.228,x=-1031,y=-24)
    g.set(Roughness=g.range(h,.159,.331,.216,.792),Normal=g.emboss(striae,.000054,.626),Base_Color=g.coloration(h,.716,1.149))
    metal=g.m
    # CNC cut: three parallel rounded slots linked by a neutral channel.
    # Centre of the shaft is aligned with the real lever rig, even mid-shift.
    outer=loop(0,0,102.9,76.7,8.12)
    H=[]
    for m in [1,-1]:
        for j in [-1,0,1]:
            yy=j*21.05
            H.append((m*8.81,m*(yy-6.55)))
            H.extend([(m*(31.1+6.55*cos(t)),m*(yy+6.55*sin(t)))for t in np.linspace(-pi*.5,.5*pi,27)])
            H.append((m*8.81,m*(yy+6.55)))
            if j<1:
                H.extend([(m*(8.81+2.23*cos(t)),m*(yy+8.78+2.23*sin(t)))for t in np.linspace(-.5*pi,-pi,8)[1:]])
                H.extend([(m*(8.81+2.23*cos(t)),m*(yy+12.27+2.23*sin(t)))for t in np.linspace(pi,.5*pi,8)[:-1]])
    ns=[list(range(len(outer))),list(range(len(outer),len(outer)+len(H)))]
    vs,_,faces,_,_,which=geometry.delaunay_2d_cdt(outer+H,[],ns,1,.00001,True)
    pts=[(x*.001,y*.001,0.)for x,y in vs]
    tri=[t for t,ref in zip(faces,which) if len(ref)==1 and ref[0]==0]
    assert all(len(k)==3 for k in tri)
    steel=surface('Cambio • slotted plate',pts,tri,metal,c)
    steel.location=(.410,.016,-.1591)
    affix(steel,base)
    solid=steel.modifiers.new('Depth of steel','SOLIDIFY');solid.thickness=.0051;solid.offset=-1.
    bevel(steel,.00059,4)
    # A dark cast housing under the polished ledge.
    b=Batch('Cambio • recess',c)
    b.box((.410,.016,-.1775),(.103,.077,.0054),'black')
    affix(b.finish(b=.0016),base)
    for sign in (-1,1):
        center=(.410+sign*.04396,.016,-.15886)
        b=Batch('Cambio • retaining head',c)
        b.tubes(center,(center[0],center[1],center[2]-.0014),.00543,'iron',36)
        b.tubes((center[0],center[1],center[2]+.000176),center,.00494,'steel',36)
        center=tuple(np.array(center)+[.0,.0,.000187])
        a=sign*.41+1.
        for r in (a,a+.5*pi):
            b.box((center[0],center[1],center[2]+.000043),(.00621,.00146,.000164),'black',[(cos(r),sin(r),0),(-sin(r),cos(r),0),(0,0,1)])
        affix(b.finish(b=.000087),base)
    log('Gated five-speed',len(tri),'faces')


def install(data):
    c=collection('14b  /  Modena • Textiles and trim')
    base=bpy.context.scene.objects['F40 | Suspension']
    textiles()
    clocks()
    wear.fittings()
    gate(c,base)
    hardware(c)
    soft_goods()
    pendula(data)

def hardware(c):
    steering=bpy.context.scene.objects['F40 | Steering wheel']
    axis=np.array([-.9236212,0,.383306])
    across=np.array([.383306,0,.9236212])
    bolts=Batch('Momo • six countersunk fasteners',c)
    b=mats('Cone bolt')
    # Dark steel surround, countersunk seat, tool socket and bearing surface.
    for a in np.arange(6)*tau/6:
        f=.03795*(across*np.cos(a)+np.array([0.,np.sin(a),0.]))+.014*axis
        bolts.tubes(f-.001*axis,f+.000114*axis,.00564,'dark',36)
        bolts.tubes(f,f+.000487*axis,.00519,b,36)
        bolts.tubes(f+axis*.000481,f+axis*.000535,.00299,'black',12)
        bolts.tubes(f+axis*.000529,f+axis*.000636,.00241,'dark',6)
    affix(bolts.finish(b=.000094),steering)
    # Contrasting hand sewing along the inside edge. Cut the stitch lines at
    # the spoke pads. The resulting fragments turn with the real steering axis.
    side=np.array([0.,1.,0.])
    def arc(phi,u):
        r=.163+.01683*np.cos(u)
        return r*(side*np.cos(phi)+across*np.sin(phi))+axis*.01683*np.sin(u)
    stitches=[]
    for j,p in enumerate(np.arange(194)*tau/194):
        if np.min(np.abs(np.angle(np.exp(1j*(p-np.array([.157,pi-.157,-.5*pi]))))))<.155:continue
        th=p+np.arange(4)*.00855
        w=2.52+np.linspace(-.082,.082,4)*(-1.)**j
        stitches.append([arc(t,u) for t,u in zip(th,w)])
    affix(tube('Momo • whip stitch',stitches,.000353,'P • Suede',c),steering)
def soft_goods():
    for name,base,kind,size,amp,r,sh,depth in [
        ('P • Nappa graphite',(.021,.0219,.025),'brown_leather',.32,.645,.506,.069,.00044),
        ('P • Nomex',(.0161,.0168,.0209),'denim_fabric_03',.355,.61,.736,.112,.00047),
        ('P • Suede',(.024,.025,.027),'scuba_suede',.408,.714,.721,.156,.00051),
        ('P • Woven harness',(.36,.009,.002),'denim_fabric_05',.249,.59,.688,.106,.000407),
        ('P • Stitching',(.55,.531,.473),'denim_fabric_05',.26,.46,.63,.157,.00022),
        ('P • Shoulder details',(.514,.53,.51),'denim_fabric_05',.252,.47,.81,.167,.000325)]:
        if name not in bpy.data.materials:continue
        g=simple(name,base,r,spec=.246 if name.endswith('graphite')else .152,sheen=sh)
        h=g.weave(kind,size)
        f=g.noise(57.,3.3,.63,.567)
        t=g.mix(h,f,op='MIX',fac=.289,x=-1130,y=472)
        colour=g.coloration(t,1-amp,1+amp,.371,.631)
        g.set(Base_Color=colour,Normal=g.emboss(h,depth,.763),Roughness=g.range(t,r-.114,r+.119,.341,.68))
        if name in ('P • Suede','P • Nomex','P • Nappa graphite'):
            wear.plush(g,.296,.082,.43)
    if 'P • Safety red' in bpy.data.materials:
        g=simple('P • Safety red',(.38,.012,.003),.57,spec=.275,sheen=.065)
        h=g.noise(839,2.7)
        g.set(Base_Color=g.coloration(h,.63,1.33),Normal=g.emboss(h,.00026,.41))
def pendula(data):
    # Angular response of the key fob / fabric tag to specific force.
    # Integrate each run separately to avoid any transient at a location cut.
    t=data['frame'];grp=data['part']
    a=data['accel']+9.81*data['body_matrix'][:,2,0]
    lat=data['lat']
    d=9.81*np.maximum(.56,data['load'])
    for name,w,loss,gain in [('Key ring',12.7,.316,.524),('Safety tag',9.62,.47,.44)]:
        acc=np.c_[-np.arctan2(lat,d),np.arctan2(a,d),np.arctan2(lat+.21*a,d)*.371]
        acc=np.clip(acc*gain,[-.428,-.262,-.56],[.19 if name.startswith("Key") else .38,.389,.56])
        out=np.zeros_like(acc)
        for idx in np.unique(grp):
            js=np.flatnonzero(grp==idx)
            v=np.zeros(3);q=acc[js[0]].copy()
            for j in js:
                v+=((acc[j]-q)*w*w-2.*loss*w*v)*(1./120.)
                q+=v*(1./120.)
                out[j]=q
        key(bpy.context.scene.objects['F40 | '+name],'rotation_euler',t,out)

