"""Aged wearing courses, ribbed curbing, road grime and galvanised barriers.
Keep the surveyed markings, local metres and track alignment in register.
"""
from stock import *
import wear
def roadbed(m,which,lo,hi):
    g=Film(m)
    t=g.p.inputs
    under=t[0].links[0].from_socket
    surf=t['Normal'].links[0].from_socket
    a=next(n for n in g.t.nodes if n.type=='BSDF_DIFFUSE')
    binder=next(n for n in g.t.nodes if n.type=='MIX_SHADER')
    geom=g.n('TexCoord',-3426,-441)
    uv=geom.outputs['UV']
    origin=g.n('VectorMath',-3165,-611);origin.operation='MULTIPLY_ADD'
    g.put(uv,origin.inputs[0]);g.put((hi-lo,14.,1.),origin.inputs[1]);g.put((lo,-7.,0.),origin.inputs[2])
    u=origin.outputs[0]
    def sample(name,y,sz):
        tile=g.scale(u,(*sz,1.),-2867,y)
        return g.img(FILM/(name+'.jpg'),tile,-2557,y,False)
    grit=sample('asphalt_07_Diffuse',-227,(.231,.276))
    sand=sample('asphalt_02_Displacement',-538,(.132,.226))
    pores=sample('asphalt_02_Rough',-878,(.132,.226))
    scuff=sample('asphalt_05_Displacement',-1216,(.321,.407))
    # Natural bands parallel to the course. They also break the tiling of
    # the macro measurements where the road continues across an atlas split.
    q=g.bind(u,(.081,1.37,1.),-2808,-1672)
    rubber=g.noise(1.42,4.,.631,.361,c=q,x=-2226,y=-1680)
    tone=g.noise(.414,4.11,.674,.221,c=u,x=-2219,y=-2033)
    albedo=g.coloration(grit,.547,1.392,.213,.381,under,x=-1324,y=-1272)
    rough=g.range(pores,.462,.911,.572,.924,x=-1738,y=-929)
    stony=g.coloration(sand,.639,1.204,.402,.80,albedo,x=-944,y=-1419)
    finer=g.coloration(scuff,.625,1.315,.31,.55,stony,x=-554,y=-1517)
    tyre=g.coloration(rubber,.614,1.298,.19,.77,finer,x=-159,y=-1632)
    patched=g.coloration(tone,.774,1.257,.256,.746,tyre,x=241,y=-1785)
    # Several pale aggregate bands are cast-in-place concrete, not paint.
    if which=='K':
        stone=sample('brushed_concrete_04_Diffuse',-2458,(.134,.264))
        bright=g.range(under,.058,.75,.09,.28,-1165,-2286)
        raw=g.coloration(stone,.501,1.239,.276,.45,under,x=-821,y=-2489)
        patched=g.mix(patched,raw,op='MIX',fac=bright,x=432,y=-2055)
    normal=g.emboss(sand,.00157,.488,surf,x=-648,y=-854)
    patched,normal,rough=wear.carriageway(g,u,patched,normal,rough,which)
    g.set(Base_Color=patched,Normal=normal,Roughness=rough,Specular_IOR_Level=.322)
    g.put(patched,a.inputs[0]);g.put(normal,a.inputs['Normal'])
    g.put(g.range(rubber,.267,.421,.28,.685,142,-1237),binder.inputs[0])
    # Lay out the final shader nodes separately from the measurement maps.
    a.location=(865,-631);g.p.location=(839,346)
    binder.location=(1248,476);g.out.location=(1512,463)
def curb_material(kind):
    g=Film(mat[kind])
    raw=g.p.inputs[0].links[0].from_socket
    uv=g.c.outputs['UV']
    x=g.component(0,uv,-1866,1299)
    attr=g.n('Attribute',-2048,1032);attr.attribute_name='Tint'
    across=g.component(0,attr.outputs[0],-1813,1033)
    brake=g.component(1,attr.outputs[0],-1824,779)
    pix=g.img(FILM/'brushed_concrete_04_Displacement.jpg',g.scale(uv,(.547,.456,1.),-2464,-691),-2177,-733,False)
    tide=g.noise(1.69,5.6,.663,.325,c=uv,x=-2114,y=67)
    chips=g.noise(12.76,3.27,.721,.365,c=uv,x=-2197,y=-391)
    grains=g.mix(chips,pix,op='MIX',fac=.426,x=-1726,y=-369)
    patch=g.mix(grains,tide,op='MIX',fac=.527,x=-1476,y=-157)
    shoulder=g.range(across,.927,.154,.152,.785,-1447,1003)
    peel=g.range(patch,.832,0.,.344,.469,-973,868)
    torn=g.math('MULTIPLY',g.math('ADD',shoulder,.278,-1208,1094),peel,-672,841)
    old=g.mix(raw,(.133,.122,.098,1),op='MIX',fac=torn,x=-241,y=864)
    # Small transverse indentations in the concrete, more worn at the apex.
    n=g.math('MULTIPLY',x,31.41592653,-1305,1416)
    wave=g.math('SINE',n,0.,-1056,1437)
    lip=g.range(wave,.642,1.,-.986,-.41,-816,1379)
    streaks=g.range(patch,.331,.873,.402,.626,-1111,-658)
    wear=g.math('MULTIPLY',brake,shoulder,-948,726)
    smudge=g.math('MULTIPLY',streaks,wear,-639,545)
    coated=g.mix(old,(.267,.259,.242,1),fac=smudge,x=83,y=863)
    dirt=g.range(tide,.558,1.185,.249,.741,-181,1083)
    clean=g.mix(coated,dirt,x=414,y=963)
    rgb=g.mix(clean,lip,fac=.863,x=691,y=1241)
    nm=g.emboss(pix,.00436,.694,x=67,y=-298)
    normal=g.emboss(lip,.00865,.483,nm,x=521,y=-161)
    a=next(n for n in g.t.nodes if n.type=='BSDF_DIFFUSE')
    g.put(rgb,a.inputs['Color']);g.put(normal,a.inputs['Normal'])
    g.set(Base_Color=rgb,Normal=normal)
    a.location=(1103,-519);g.p.location=(1049,367)
    next(n for n in g.t.nodes if n.type=='MIX_SHADER').location=(1460,219)
    g.out.location=(1740,198)
def steel_finish():
    for name,m in mat.items():
        if name not in ('Armco zinc','Rails recessed','Galvanized') and type(name)!=tuple:continue
        g=Film(m);p=g.p.inputs
        orig=p[0].links[0].from_socket
        uv=g.c.outputs['UV']
        # Along-line differences in rolling, oxidation and exposure to spray.
        coat=g.img(FILM/'metal_plate_Rough.jpg',g.scale(uv,(.437,1.362,1),-1726,-1042),-1432,-871,False)
        mark=g.img(FILM/'metal_plate_Displacement.jpg',g.scale(uv,(.273,1.11,1),-1747,-1388),-1414,-1321,False)
        film=g.noise(1.65,4.9,.682,.18,c=g.bind(uv,(.447,1.613,1.),-2151,1065),x=-1656,y=1145)
        tone=g.coloration(film,.332,1.103,.269,.684,orig,x=90,y=1092)
        patina=g.coloration(mark,.569,1.284,.291,.721,tone,x=352,y=968)
        depth=g.noise(37.,2.,.581,.086,c=uv,x=-1329,y=-1674)
        h=g.mix(mark,depth,op='MIX',fac=.614,x=-917,y=-1477)
        spec=g.range(coat,.391,.724,.399,.781,-761,-936)
        if p['Roughness'].is_linked:spec=g.mix(spec,p['Roughness'].links[0].from_socket,op='MIX',fac=.436,x=-412,y=-735)
        g.set(Base_Color=patina,Roughness=spec,Normal=g.emboss(h,.00173,.635))
        g.p.location=(823,322);g.out.location=(1190,339)
def install():
    curb_material('Kerb red')
    curb_material('Kerb chalk')
    steel_finish()

