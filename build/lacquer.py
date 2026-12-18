"""Substrate, clear, contact dirt and laminated glass of the moving car.
Object coordinates are the coordinates of each assembly at rest, in metres.
"""
from stock import *
import wear
def rosso():
    # Solid pigment. The orange peel affects gloss normals, while the
    # underlying colour changes very little except at the lower body.
    g=simple('red',(.403,.0053,.0042),.331,spec=.192,clear=.957,gloss=.091)
    z=g.component(2,x=-2020,y=612);x=g.component(0,x=-2030,y=825)
    floor=g.range(z,1.,0.,-.36,.04,-1545,596)
    nose=g.range(x,0.,1.,1.37,2.134,-1570,927)
    wind=g.noise(118.,3.9,.571,.19,c=g.bind(g.pos,(.27,1.,1.),-2096,192))
    powder=g.noise(593,1.79,.693)
    streak=g.noise(27.,3.,.53,.226,c=g.bind(g.pos,(.226,.91,1.),-2103,-388))
    dust=g.mix(wind,streak,op='MIX',fac=.67,x=-1430,y=283)
    mask=g.math('ADD',floor,g.math('MULTIPLY',nose,.344,-1384,1005),-1128,739)
    traces=g.range(dust,0.,.157,.338,.799,-1073,463)
    volume=g.math('MULTIPLY',traces,mask,-854,578)
    # Soft dust mixed with a very small number of pinprick impacts on the
    # upright front and rear surfaces. This is a driven, polished car.
    grit=g.range(powder,0.,.288,.727,.84,-1135,41)
    imp=g.math('MULTIPLY',grit,mask,-911,173)
    mix=g.math('ADD',volume,imp,-556,483)
    colour=g.mix(g.base,(.113,.068,.041,1.),op='MIX',fac=mix,x=-218,y=460)
    orange=g.noise(422.,2.1,.47,.33)
    waviness=g.noise(10.9,3.72,.56,.351)
    peel=g.emboss(orange,.0000323,.531,x=-906,y=-684)
    clear=g.emboss(waviness,.000147,.49,peel,x=-482,y=-661)
    gloss=g.range(wind,.069,.127,.284,.742,-914,-215)
    rough=g.math('ADD',gloss,g.math('MULTIPLY',mix,.732,-573,172),-259,-48)
    g.set(Coat_Normal=clear,Coat_Roughness=rough,Coat_IOR=1.502,
          Base_Color=colour,Normal=g.emboss(powder,.000006,.52,x=-270,y=-442))
    wear.coating(g,colour,clear,g.slots['Normal'].links[0].from_socket,rough,x,z,wind)
    g.p.label='Rosso Corsa   /   warm red base and lacquer'
def vulcanised():
    for name,c,spec,r in [('tyre',(.036,.035,.0335),.263,.644),('sidewall',(.024,.024,.024),.284,.529),('raised',(.031,.031,.03),.297,.422)]:
        if name not in bpy.data.materials:continue
        g=simple(name,c,r,spec=spec)
        p=g.noise(1213,2.52,.618,.367)
        h=g.noise(11.4,4.79,.674,.083)
        grain=g.mix(p,h,op='MIX',fac=.478,x=-950,y=176)
        mat=g.coloration(grain,.537,1.549,.261,.737)
        g.set(Roughness=g.range(h,r-.148,r+.125,.202,.79),Base_Color=mat,Normal=g.emboss(p,.000234,.641))
    for name in ('wheel satin','alloy','chrome','cast','Black nickel • rear expanded mesh','Pressed rear carrier','mesh','Black nickel • grille backplates'):
        m=bpy.data.materials.get(name)
        if not m:continue
        g=Film(m)
        tarnish=g.noise(27.,5.64,.634,.16)
        h=g.noise(816.,3.8)
        scale=g.mix(tarnish,h,op='MIX',fac=.313,x=-1169,y=151)
        spec=g.p.inputs['Roughness'].default_value
        low=.586 if name not in ('mesh','Pressed rear carrier') else .489
        high=1.056
        g.set(Roughness=g.range(scale,spec-.036,spec+.146,.306,.714),Base_Color=g.coloration(scale,low,high,.275,.715))
def glass():
    # Thin windscreens and vented engine cover reflect the track from
    # both sides. The direct sun passes through the same tint as the view.
    for name,amount,tint,blur in [('windscreen',1.51,(.696,.728,.725),.0177),('lexan',1.516,(.767,.785,.768),.0325),
                                  ('Lamp • clear pressed glass',1.06,(.975,.987,.993),.0241)]:
        m=bpy.data.materials.get(name)
        if not m:continue
        t=m.node_tree
        for a in list(t.nodes):
            if a.type=='MATH' and a.operation=='MULTIPLY':a.inputs[1].default_value=amount
            if a.type=='BSDF_TRANSPARENT':a.inputs[0].default_value=(*tint,1)
            if 'Roughness' in a.inputs and a.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'):
                a.inputs['Roughness'].default_value=blur
                if name.startswith('Lamp'):continue
                # Low curved-ground irregularity of laminated glass.
                g=Film.__new__(Film);g.ii=-424;g.t=t
                g.pos=g.n('TexCoord',-2121,-313).outputs['Object']
                wave=g.noise(6.67,2.7,.538,.142)
                h=g.noise(99,3.17,.61,.44)
                grain=g.noise(543,1.8,.626)
                grime=g.range(grain,.0,.104,.682,.857,x=-1387,y=-1000)
                r=g.range(h,.792*blur,1.57*blur,.319,.711,x=-1112,y=-621)
                g.put(g.math('ADD',r,grime,-854,-557),a.inputs['Roughness'])
                g.put(g.emboss(wave,.000212,.483,x=-858,y=-268),a.inputs['Normal'])
                wear.laminate(g,a,tint)
def lights():
    # Tubes and lenses with a baked studio lift lose this lift outdoors.
    # The keyframed brake filaments are independent and stay animated.
    for m in bpy.data.materials:
        if m.name.startswith(('NS •','P •','Strada •')) or not m.use_nodes:continue
        t=m.node_tree
        p=t.nodes.get('Principled BSDF')
        if p is None or not p.inputs.get('Emission Strength'):continue
        if t.animation_data and t.animation_data.action:continue
        q=p.inputs['Emission Strength']
        if q.is_linked:continue
        if m.name in ('lens well','Gill • recessed Rosso','Black nickel • rear expanded mesh','air guide'):q.default_value=0.
        if m.name.startswith(('Lamp •','Carello •')) or m.name in ('aluminised','beam','turn','bulb','indicator','signal flutes','signal return'):
            q.default_value*=.397
    for name in ['Lamp • amber well','Lamp • pressed amber','Lamp • amber return']:
        m=bpy.data.materials.get(name)
        if m:
            g=Film(m)
            col=tuple((np.array(g.base)*[.852,.598,.427,1.]).tolist())
            g.set(Base_Color=col)
def install():
    rosso()
    vulcanised()
    glass()
    lights()

