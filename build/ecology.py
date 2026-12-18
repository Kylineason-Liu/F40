"""Sun-bleached summer growth under the catch fencing and at the verges."""
from stock import *
def redirect(g,rgb):
    # Preserve the same albedo on the transmitting side of the leaf.
    g.put(rgb,g.p.inputs[0])
    for n in g.t.nodes:
        if n.type in ('BSDF_TRANSLUCENT','BSDF_DIFFUSE'):g.put(rgb,n.inputs[0])
    if g.p.inputs['Emission Color'].is_linked:g.put(rgb,g.p.inputs['Emission Color'])
    g.p.location=(739,309)
    g.out.location=(1263,241)
    for n in g.t.nodes:
        if n.type=='MIX_SHADER':n.location=(1074,507)
def light_mottle(name):
    m=bpy.data.materials.get('NS • '+name)
    if m is None:return
    g=Film(m)
    orig=g.p.inputs[0].links[0].from_socket
    r=g.n('ObjectInfo',-1133,1128).outputs['Random']
    cool=(.76,.929,.976,1)
    warm=(1.597,1.057,.687,1)
    if name=='Crown / needles':
        warm=(1.082,.963,.814,1)
        cool=(.67,.785,1.09,1)
    if name=='Mown fescue':
        warm=(1.163,1.027,.843,1)
        cool=(.557,.912,.835,1)
        g.p.inputs['Emission Strength'].default_value= .067
    tint=g.mix(cool,warm,op='MIX',fac=r,x=-826,y=1122)
    diff=g.mix(orig,tint,x=-448,y=1061)
    w=g.n('NewGeometry',-1985,1574).outputs['Position']
    if name in ['Mown fescue','grass_medium_02']:
        scaled=g.bind(w,(.564,.464,1.),-1706,1698)
    else:scaled=g.bind(w,(.16,.141,.231),-1706,1698)
    a=g.noise(1.,3.75,.604,.15,c=scaled,x=-1342,y=1670)
    aged=g.range(a,.453,1.562,.25,.77,-961,1421)
    pepper=g.noise(2.37,3.2,.674,.47,c=w,x=-1387,y=2226)
    fleck=g.range(pepper,.658,1.28,.256,.751,-897,2208)
    foliage=g.mix(diff,aged,x=-245,y=1743)
    rgb=g.mix(foliage,fleck,x=96,y=1186)
    redirect(g,rgb)
def meadow(name):
    g=Film(mat[name])
    orig=g.p.inputs[0].links[0].from_socket
    w=g.n('NewGeometry',-1951,1477).outputs['Position']
    f=g.noise(.171,5.93,.653,.51,c=w,x=-1543,y=1499)
    h=g.noise(1.395,4.611,.611,.17,c=w,x=-1543,y=1062)
    # Sun, trampling and a small variation in the hue of mown strips.
    shade=g.mix(f,h,op='MIX',fac=.327,x=-1041,y=1477)
    a=g.range(shade,0.,1.,.335,.66,-719,1278)
    tint=g.mix((.539,.624,.556,1),(1.32,1.229,1.122,1),op='MIX',fac=a,x=-445,y=1396)
    dyed=g.mix(orig,tint,x=-105,y=1179)
    dry=g.range(h,.643,1.324,.219,.777,-588,826)
    edge=g.mix(dyed,dry,x=166,y=1114)
    grain=g.img(FILM/'Aggregate.png',g.scale(w,(.105,.167,1.),-2070,2151),-1707,2118,False)
    m=g.component(1,grain,-1367,2081)
    mottled=g.coloration(m,.502,1.433,.199,.824,src=edge,x=305,y=1664)
    redirect(g,mottled)
def install():
    for s in ['Crown / leaves','Crown / needles','shrub_02','shrub_01','shrub_04','Mown fescue','grass_medium_02']:
        light_mottle(s)
    for s in ['Verge','Terrain','Wooded background']:meadow(s)

