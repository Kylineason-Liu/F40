"""Microsurfaces in car, fabric or road coordinates. Coordinates are in metres.
Original channel maps can be reconstructed with weather_maps.py.
"""
from stock import *
def separate(g,tex,x,y):
    split=g.n('SeparateXYZ',x,y)
    g.put(tex,split.inputs[0])
    return split.outputs[0],split.outputs[1],split.outputs[2]
def plus(g,a,b,x,y):return g.math('ADD',a,b,x,y)
def times(g,a,b,x,y):return g.math('MULTIPLY',a,b,x,y)
def coating(g,colour,coat,normal,rough,x,z,wind):
    # Traces of the underlying composite print through the thin colour coat.
    # The height of this weave affects the specular lobe much more than hue.
    mapped=g.boxes(FILM/'Lacquer.png',1./.962,False,x=-2604,y=-1281)
    grime,twill,spots=separate(g,mapped,-2290,-1280)
    under=g.emboss(twill,.000038,.396,normal,x=-926,y=-1758)
    clear=g.emboss(twill,.000043,.478,coat,x=-636,y=-1169)
    # Road film accumulates on the lower returns, around the wheel openings,
    # immediately behind each wheel and on the leading edge.
    below=g.range(z,.96,.078,-.394,.119,-2062,-1560)
    bow=g.range(x,.0,.817,1.733,2.211,-2064,-1805)
    tail=g.range(x,.0,.462,-.779,-1.989,-2064,-2123)
    shield=plus(g,bow,tail,-1790,-1898)
    windward=plus(g,below,shield,-1558,-1760)
    dry=g.noise(8.94,4.74,.695,.344,c=g.bind(g.pos,(.41,1.,2.44),-2553,-2321),x=-2281,y=-2419)
    stain=g.mix(grime,dry,op='MIX',fac=.348,x=-1866,y=-2361)
    wash=g.range(stain,.0,.137,.326,.733,-1485,-2367)
    patina=times(g,wash,windward,-1212,-2229)
    contrast=g.ma(windward,.391,.081,-1350,-2675)
    dust=times(g,spots,contrast,-1090,-2621)
    glaze=g.mix(colour,(.139,.089,.052,1.),op='MIX',fac=patina,x=-260,y=-1995)
    particles=g.mix(glaze,(.102,.082,.059,1.),op='MIX',fac=dust,x=-19,y=-1807)
    # Minute brightness modulation in the diffuse coat prevents perfectly
    # flat colour in shadow but leaves the grazing reflection uncoloured.
    shade=g.range(grime,.818,1.132,.125,.924,-679,-2460)
    pigment=g.mix(particles,shade,x=287,y=-1350)
    # A second scale resolves a small number of stone marks on long
    # lenses. Most droplets live on vertical returns and behind the wheels.
    macro=g.boxes(FILM/'Lacquer.png',(.483,.521,.62),False,x=-2598,y=-2916)
    residue,_,stipple=separate(g,macro,-2238,-2817)
    thin=g.range(stipple,.0,1.,.218,.87,-1904,-2940)
    apron=g.range(z,.611,.045,-.317,.149,-1942,-3429)
    front=g.range(x,.0,.316,1.168,2.149,-1942,-3731)
    dirt=plus(g,apron,front,-1522,-3367)
    fleck=times(g,thin,dirt,-1293,-2971)
    dark=g.mix(pigment,(.058,.039,.021,1.),op='MIX',fac=fleck,x=576,y=-1526)
    grain=g.range(residue,.889,1.095,.239,.81,-1246,-3412)
    pigment=g.mix(dark,grain,x=796,y=-1688)
    base=g.emboss(spots,.000161,.512,under,x=-464,y=-1591)
    micro=g.emboss(spots,.000151,.42,clear,x=-126,y=-1095)
    film=plus(g,patina,dust,-837,-2159)
    flags=plus(g,film,fleck,-947,-3026)
    gloss=plus(g,rough,times(g,flags,.497,-574,-2167),21,-842)
    g.set(Base_Color=pigment,Normal=base,Coat_Normal=micro,Coat_Roughness=gloss)
    g.p.location=(1237,265);g.out.location=(1653,176)
def laminate(g,a,tint):
    # Dried dots in glass are sparsely distributed. Their transmission is
    # much less affected than their reflected light.
    field=g.boxes(FILM/'Lacquer.png',.73,False,x=-1948,y=-1342)
    passmark,_,fines=separate(g,field,-1591,-1272)
    dust=g.range(fines,.0,.208,.12,.809,-1198,-1380)
    clear=g.range(passmark,.616,1.389,.081,.856,-862,-1228)
    spec=a.inputs['Roughness']
    g.put(plus(g,times(g,spec.links[0].from_socket,clear,-517,-658),dust,-281,-661),spec)
    for item in list(g.t.nodes):
        if item.type!='BSDF_TRANSPARENT':continue
        ash=g.range(fines,0.,.343,.121,.793,-878,-1469)
        g.put(g.mix((*tint,1.),(.237,.212,.173,1.),op='MIX',fac=ash,x=-417,y=-1327),item.inputs[0])
def carriageway(g,u,raw,normal,rough,k):
    # Streaks, loose stones and broken patch edges continue across atlas joins.
    uv=g.bind(u,(.1297,.1789,1.),-3524,-3038)
    tex=g.img(FILM/'Aggregate.png',uv,-3292,-3069,False)
    stone,worn,repairs=separate(g,tex,-2958,-3018)
    q=g.bind(u,(.0431,.0621,1.),-3518,-3507)
    q2=g.img(FILM/'Aggregate.png',q,-3283,-3517,False)
    _,uncured,tar=separate(g,q2,-2957,-3480)
    walk=g.noise(.563,3.25,.688,.248,c=g.bind(u,(.496,1.86,1.),-3500,-3899),x=-3203,y=-3942)
    edge=g.range(walk,.041,.827,.292,.729,-2759,-3920)
    # Broad warm and cool runs, with irregular wear near the braking zone.
    colour=g.mix((.845,.902,.958,1.),(1.129,1.057,.96,1.),op='MIX',fac=edge,x=-2144,y=-3818)
    coast=g.mix(raw,colour,x=-1813,y=-3125)
    micro=g.coloration(stone,.651,1.394,.227,.863,src=coast,x=-1294,y=-3110)
    coarse=g.coloration(worn,.783,1.217,.176,.832,src=micro,x=-875,y=-3091)
    ages=g.range(uncured,.706,1.259,.101,.893,-1688,-3698)
    large=g.mix(coarse,ages,x=-408,y=-3427)
    seams=times(g,repairs,g.range(walk,.226,.971,.132,.74,-2049,-4151),-1684,-4164)
    blemish=times(g,g.range(tar,.0,.565,.019,.896,-1772,-4540),edge,-1170,-4255)
    dirt=plus(g,seams,blemish,-801,-4102)
    asphalt=g.mix(large,(.18,.181,.162,1.),fac=dirt,x=13,y=-3217)
    a=g.emboss(stone,.00184,.713,normal,x=-1078,y=-3609)
    h=g.range(repairs,1.,.13,.016,.94,-680,-3732)
    bump=g.emboss(h,.00243,.643,a,x=-266,y=-3829)
    r=g.mix(rough,g.range(worn,.53,.911,.122,.72,-742,-4566),op='MIX',fac=.24,x=-381,y=-4484)
    return asphalt,bump,r
def nap(g,raw,normal,rough,side,lint,fibre):
    patch=g.boxes(FILM/'Lint.png',1./side,x=-2417,y=-1595)
    cloth,hair,dust=separate(g,patch,-2052,-1608)
    grey=g.coloration(cloth,.72,1.287,.173,.804,src=raw,x=-1243,y=-1732)
    spot=g.range(dust,0.,lint,.041,.933,-1670,-2137)
    weft=g.mix(grey,(.271,.235,.189,1.),op='MIX',fac=spot,x=-713,y=-1726)
    nap=g.emboss(hair,.00037,fibre,normal,x=-937,y=-2017)
    r=g.mix(rough,g.range(cloth,.631,.929,.078,.849,-1426,-2379),op='MIX',fac=.234,x=-787,y=-2338)
    g.set(Base_Color=weft,Normal=nap,Roughness=r)
    g.p.location=(493,239);g.out.location=(937,197)
def plush(g,side,lint,fibre):
    grab=lambda k:g.p.inputs[k].links[0].from_socket
    nap(g,grab('Base Color'),grab('Normal'),grab('Roughness'),side,lint,fibre)
def fittings():
    for name in ['HVAC • moulding','Switch • bakelite','Strada • Bezel','rubber','metal edge','Plastic • switch','black','Strada • Black resin']:
        mat=bpy.data.materials.get(name)
        if not mat or not mat.use_nodes or not mat.node_tree.nodes.get('Principled BSDF'):continue
        g=Film(mat)
        if g.slots['Metallic'].default_value>.62:continue
        rough=g.slots['Roughness'].default_value
        lo=max(.14,rough-.069)
        grain=g.boxes(FILM/'Lint.png',2.91,False,x=-2178,y=-1204)
        material,pit,fuzz=separate(g,grain,-1849,-1248)
        r=g.range(material,lo,lo+.224,.185,.822,-1079,-1273)
        glaze=g.p.inputs[0]
        c=glaze.links[0].from_socket if glaze.is_linked else g.base
        pattern=g.coloration(pit,.806,1.221,.166,.773,src=c,x=-1139,y=-1543)
        lint=g.range(fuzz,.0,.063,.37,.96,-1089,-1815)
        out=g.mix(pattern,(.183,.141,.107,1.),op='MIX',fac=lint,x=-655,y=-1582)
        g.set(Base_Color=out,Roughness=r,Normal=g.emboss(pit,.000075,.283,x=-585,y=-1246))

