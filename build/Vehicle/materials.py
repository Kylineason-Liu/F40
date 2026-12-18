"""Rosso Corsa solid colour, clear lacquer, alloy, composite, tinted optics and upholstery."""
from forge import *


def shader(name, color, metal=0., rough=.38, spec=.48, coat=0., clear=.10, glow=0, noise=0, grain=.00004):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    mat.metallic = metal
    mat.roughness = rough
    mats[name] = mat
    t = mat.node_tree
    p = t.nodes.get('Principled BSDF')
    p.location = (0, 100)
    for k, v in {'Base Color': (*color, 1), 'Metallic': metal, 'Roughness': rough, 'Specular IOR Level': spec, 'Coat Weight': coat, 'Coat Roughness': clear, 'Emission Color': (*color, 1), 'Emission Strength': glow}.items():
        p.inputs[k].default_value = v
    if noise:
        N = t.nodes.new
        L = t.links.new
        tx = N('ShaderNodeTexCoord')
        tx.location = (-1010, 0)
        tex = N('ShaderNodeTexNoise')
        tex.location = (-775, 0)
        L(tx.outputs['Object'], tex.inputs['Vector'])
        tex.inputs['Scale'].default_value = noise
        tex.inputs['Detail'].default_value = 2
        bump = N('ShaderNodeBump')
        bump.location = (-330, -180)
        bump.inputs['Strength'].default_value = .39
        bump.inputs['Distance'].default_value = grain
        L(tex.outputs['Fac'], bump.inputs['Height'])
        L(bump.outputs['Normal'], p.inputs['Normal'])
        if name == 'red':
            L(bump.outputs['Normal'], p.inputs['Coat Normal'])
            p.label = 'Rosso Corsa  ·  solid base + clear lacquer'
            tex.label = 'Fine peel  ·  position in metres'
        else:
            mix = N('ShaderNodeMixRGB')
            mix.location = (-375, 190)
            mix.inputs[1].default_value = (*[v * .62 for v in color], 1)
            mix.inputs[2].default_value = (*[v * 1.38 for v in color], 1)
            L(tex.outputs['Fac'], mix.inputs[0])
            L(mix.outputs[0], p.inputs['Base Color'])
    return mat


def pane(name, col, factor, rough=.016):
    m = shader(name, (.034, .048, .058), rough=.13)
    t = m.node_tree
    N = t.nodes.new
    L = t.links.new
    p = t.nodes.get('Principled BSDF')
    t.nodes.remove(p)
    f = N('ShaderNodeFresnel')
    f.inputs['IOR'].default_value = 1.49
    f.location = (-690, 260)
    geo = N('ShaderNodeNewGeometry')
    geo.location = (-1250, 450)
    ior = N('ShaderNodeMath')
    ior.operation = 'MULTIPLY_ADD'
    ior.location = (-915, 534)
    ior.inputs[1].default_value = 1 / 1.49 - 1.49
    ior.inputs[2].default_value = 1.49
    L(geo.outputs['Backfacing'], ior.inputs[0])
    L(ior.outputs[0], f.inputs['IOR'])
    mul = N('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = factor
    mul.location = (-440, 270)
    L(f.outputs[0], mul.inputs[0])
    transparent = N('ShaderNodeBsdfTransparent')
    transparent.inputs[0].default_value = (*col, 1)
    transparent.location = (-470, 60)
    mirror = N('ShaderNodeBsdfGlossy')
    mirror.location = (-460, -100)
    mirror.inputs['Roughness'].default_value = rough
    mix = N('ShaderNodeMixShader')
    mix.location = (-130, 160)
    for j, src in enumerate([mul, transparent, mirror]):
        L(src.outputs[0], mix.inputs[j])
    L(mix.outputs[0], t.nodes.get('Material Output').inputs[0])


def make():
    shader('red', (.58, .0069, .0043), 0, .241, .165, .573, .061, noise=1570, grain=.0000095)
    shader('exhaust trim', (.205, .192, .161), .705, .322, .414, .1, .154, noise=941, grain=.000042)
    shader('air guide', (.071, .073, .071), .214, .493, .38, .156, .188, .054, noise=1200, grain=.000038)
    shader('mirror metal', (.485, .59, .686), .96, .053, .46, .12, .033)
    shader('red return', (.267, .004, .003), .05, .34, .34, .3)
    shader('blue', (.005, .065, .289), .65, .24)
    shader('shade', (.055, .0012, .0008), 0, .43, .18)
    shader('seam', (.003, .0014, .0011), 0, .62, .11)
    shader('rubber', (.011, .012, .0135), 0, .425, .32, noise=1780)
    shader('tyre', (.052, .051, .05), 0, .577, .315, noise=2800, grain=.000067)
    shader('sidewall', (.044, .043, .042), 0, .545, .326, noise=2450)
    shader('raised', (.051, .05, .048), 0, .418, .34)
    shader('tread', (.0065, .0065, .0065), 0, .61, .22)
    shader('black', (.003, .0033, .004), 0, .38, .23)
    shader('louvre satin', (.073, .077, .085), .41, .33, .5)
    shader('dark', (.0013, .0015, .0017), 0, .67, .08)
    shader('Black nickel • rear expanded mesh',(.054,.055,.057),.544,.399,.38,.077,.252,.005,noise=478,grain=.000013)
    shader('Black nickel • grille backplates',(.05,.052,.051),.287,.456,.448,.206,.172,.004)
    shader('Satin • rear heat shield',(.54,.537,.493),.705,.314,.46,.085,.163,.047,noise=326,grain=.00023)
    shader('Nickel • screen fasteners',(.58,.581,.576),.853,.24,.50,.11,.114,.072)
    shader('Pressed rear carrier',(.028,.027,.029),.433,.531,.447,noise=457,grain=.00019)
    shader('Gill • recessed Rosso',(.435,.0046,.0031),0.,.304,.275,.391,.081,.042,noise=1570,grain=.000010)
    shader('mesh', (.045, .046, .048), .51, .394, .342)
    shader('carbon', (.016, .017, .017), .23, .38, .34, .21, .27)
    composite()
    shader('enamel', (.004, .0045, .005), .18, .20, .5, .4)
    shader('anodised', (.067, .067, .066), .78, .29)
    shader('alloy', (.643, .658, .643), .35, .319, .427, .215, .156, noise=1900, grain=.000006)
    shader('cast', (.36, .357, .34), .72, .39, .46, noise=1200)
    shader('chrome', (.742, .749, .753), .978, .174)
    shader('polish', (.732, .74, .73), .895, .202, .5, .11)
    shader('steel', (.305, .308, .32), .9, .31)
    shader('rotor', (.111, .106, .099), .822, .43, noise=3400, grain=.000008)
    shader('titanium', (.28, .225, .155), .87, .3)
    shader('brass', (.58, .328, .086), .82, .26)
    shader('lemon', (1, .574, .004), .095, .3, .48, .35)
    shader('white', (.78, .73, .655), .08, .4)
    shader('fabric', (.31, .0069, .0149), .005, .828, .212, noise=1720, grain=.000234)
    shader('alcantara', (.032, .0305, .032), 0, .807, .155, noise=2350, grain=.00019)
    shader('hide', (.015, .015, .016), 0, .415, .38, noise=1920, grain=.00011)
    shader('dash', (.007, .008, .009), .015, .43, .4)
    shader('lens well', (.057, .056, .054), .061, .529, .371, .035, .263, .158, noise=2890, grain=.000019)
    shader('etched', (.019, .018, .016), .18, .437, .38)
    shader('aluminised', (.72, .73, .718), .923, .092, .46, .29, .087, .079)
    shader('wheel satin', (.65, .66, .65), .818, .219, .48, .19, .125, noise=1972, grain=.000008)
    shader('beam', (.695, .698, .705), .91, .091, .47, .476, .087, .141)
    shader('turn', (.52, .141, .022), .45, .171, .43, .48, .112, .236)
    shader('signal return', (.571, .302, .112), .85, .159, .48, .21, .055, .153)
    shader('tail', (.133, .0012, .002), .42, .221, .47, .43, .083, .057)
    shader('indicator', (.434, .102, .008), .38, .286, .44, .44, .086, .154)
    shader('signal flutes', (.367, .048, .002), .28, .213, .43, .47, .143, .09)
    shader('signal red', (.255, .0021, .0032), .3, .21, .465, .5, .119, .085)
    shader('bulb', (.435, .438, .377), .658, .266, .49, .62, .089, .117)
    shader('reflector', (.84, .817, .745), .95, .23, .42, .12, .1, .09)
    shader('amber', (.318, .048, .003), .1, .32, .3, .33, .15)
    shader('floor', (.062, .067, .074), .035, .271, .228, noise=240, grain=.000021)
    # Dim the far cyclorama, maintaining contact reflections around the car.
    surf = mats['floor'].node_tree
    N = surf.nodes.new
    link = surf.links.new
    dist = N('ShaderNodeVectorMath')
    dist.operation = 'LENGTH'
    dist.location = (-751, 553)
    loc = N('ShaderNodeNewGeometry')
    loc.location = (-996, 578)
    link(loc.outputs['Position'], dist.inputs[0])
    fall = N('ShaderNodeMapRange')
    fall.interpolation_type = 'SMOOTHERSTEP'
    fall.location = (-415, 637)
    link(dist.outputs['Value'], fall.inputs[0])
    fall.inputs['From Min'].default_value = 2.9
    fall.inputs['From Max'].default_value = 16.8
    # Polished apron, with a gradual transition to the matte cyclorama.
    rough = N('ShaderNodeMapRange')
    rough.location = (-387, -148)
    rough.interpolation_type = 'SMOOTHERSTEP'
    for name, value in [('From Min', 1.38), ('From Max', 4.12), ('To Min', .246), ('To Max', .706)]:
        rough.inputs[name].default_value = value
    link(dist.outputs['Value'], rough.inputs['Value'])
    link(rough.outputs[0], surf.nodes['Principled BSDF'].inputs['Roughness'])
    dusk = N('ShaderNodeEmission')
    dusk.location = (114, 445)
    dusk.inputs['Color'].default_value = (.035, .037, .043, 1)
    coat = N('ShaderNodeMixShader')
    coat.location = (423, 312)
    link(fall.outputs[0], coat.inputs[0])
    link(surf.nodes.get('Principled BSDF').outputs[0], coat.inputs[1])
    link(dusk.outputs[0], coat.inputs[2])
    surf.nodes.get('Material Output').location = (758, 146)
    link(coat.outputs[0], surf.nodes.get('Material Output').inputs[0])
    pane('windscreen', (.638, .683, .695), 1.56)
    pane('lexan', (.802, .846, .844), 1.33, .022)
    acrylic = shader('lamp glass', (.945, .956, .948), 0, .044, .5)
    surface = acrylic.node_tree.nodes.get('Principled BSDF')
    surface.inputs['Transmission Weight'].default_value = 1
    surface.inputs['IOR'].default_value = 1.491
    # Transmit direct illuminance through the thin clear cover without
    # relying on path-traced caustics for the small glass optics.
    graph = acrylic.node_tree
    lp = graph.nodes.new('ShaderNodeLightPath')
    lp.location = (-600, 570)
    tr = graph.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (.87, .906, .91, 1)
    tr.location = (-253, 510)
    cover = graph.nodes.new('ShaderNodeMixShader')
    cover.location = (372, 175)
    graph.links.new(lp.outputs['Is Shadow Ray'], cover.inputs[0])
    graph.links.new(surface.outputs[0], cover.inputs[1])
    graph.links.new(tr.outputs[0], cover.inputs[2])
    graph.nodes['Material Output'].location = (645, 170)
    graph.links.new(cover.outputs[0], graph.nodes['Material Output'].inputs[0])
    pane('auxiliary optic', (.956, .966, .959), 1.39, .024)
    pane('indicator optic', (.966, .653, .382), 1.84, .037)
    pane('clear', (.936, .966, .963), .88, .028)
    pane('ruby', (.876, .092, .071), 1.02, .039)
    pane('tangerine', (.958, .699, .271), 1.13, .031)
    # A thick, rounded edge catches highlights and bends the view of the motor.
    lens = shader('lens edge', (.854, .904, .932), .0, .064, .53, .074, .042)
    root = lens.node_tree.nodes.get('Principled BSDF')
    root.inputs['Transmission Weight'].default_value = .959
    root.inputs['IOR'].default_value = 1.50
    for name in ('tail', 'signal red', 'indicator', 'signal flutes'):
        bs = mats[name].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Strength'].default_value *= 1.52
    workshop_finishes()
# Real-scale box mapping, four 2x2 twill repeats in a 40 mm tile.


def composite():
    mat = mats['carbon']
    nt = mat.node_tree
    n = nt.nodes.new
    l = nt.links.new
    bs = nt.nodes.get('Principled BSDF')
    size = 512
    y, x = np.mgrid[0:size, 0:size].astype('f') / size * 16
    # Sample in the bias direction, with a periodic join on all four sides.
    u, v = x + y, y - x
    flip = (np.floor(u) + np.floor(v))%4 < 2
    transverse = np.where(flip, u, v)
    longitudinal = np.where(flip, v, u)
    warp = np.sin(pi * (transverse%1))**.40
    glint = .63 + .32 * np.sin(TAU * (transverse * 5 + .028 * np.sin(pi * longitudinal)))
    strength = (.43 + .55 * warp * glint) * np.where(flip, .7, .95)
    img = bpy.data.images.new('Carbon  /  twill 2x2', width=size, height=size, alpha=False)
    buf = np.ones((size, size, 4), dtype='f')
    buf[:, :, :3] = strength[:, :, None]
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(buf.ravel())
    img.pack()
    coord = n('ShaderNodeTexCoord')
    coord.location = (-1430, 670)
    scale = n('ShaderNodeVectorMath')
    scale.operation = 'SCALE'
    scale.inputs['Scale'].default_value = 16.0
    scale.location = (-1200, 686)
    l(coord.outputs['Object'], scale.inputs[0])
    im = n('ShaderNodeTexImage')
    im.image = img
    im.projection = 'BOX'
    im.projection_blend = .06
    im.location = (-941, 682)
    l(scale.outputs[0], im.inputs['Vector'])
    mix = n('ShaderNodeMixRGB')
    mix.location = (-425, 550)
    mix.inputs[1].default_value = (.0014, .00155, .0017, 1)
    mix.inputs[2].default_value = (.067, .066, .064, 1)
    l(im.outputs['Color'], mix.inputs[0])
    l(mix.outputs[0], bs.inputs['Base Color'])
    bump = n('ShaderNodeBump')
    bump.location = (-255, 290)
    bump.inputs['Strength'].default_value = .34
    bump.inputs['Distance'].default_value = .000095
    l(im.outputs['Color'], bump.inputs['Height'])
    l(bump.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Coat Weight'].default_value = .345
    bs.inputs['Coat Roughness'].default_value = .225
    bs.label = 'Woven carbon fibre  /  sealed epoxy'


def workshop_finishes():
    """Separate finishes for die casting, dull ceramic exhaust, anodised steel and the composite tub."""
    def mottled(name, base, metal, rough, rate, grain, variation):
        m = shader(name, base, metal, rough, .425, noise=rate, grain=grain)
        nt = m.node_tree
        n = nt.nodes.new
        link = nt.links.new
        bs = nt.nodes['Principled BSDF']
        uv = next(node for node in nt.nodes if node.type == 'TEX_COORD')
        fleck = n('ShaderNodeTexNoise')
        fleck.location = (-784, 562)
        fleck.inputs['Scale'].default_value = 97 if name == 'sandcast' else 49
        fleck.inputs['Detail'].default_value = 5.46
        fleck.inputs['Roughness'].default_value = .71
        link(uv.outputs['Object'], fleck.inputs[0])
        ramp = n('ShaderNodeValToRGB')
        ramp.location = (-543, 758)
        a, b = ramp.color_ramp.elements
        a.position = .25
        b.position = .694
        a.color = (1. - variation, 1. - variation * .99, 1. - variation * .94, 1.0)
        b.color = (1., 1., 1., 1.)
        link(fleck.outputs['Fac'], ramp.inputs[0])
        mult = n('ShaderNodeMixRGB')
        mult.blend_type = 'MULTIPLY'
        mult.location = (-218, 462)
        mult.inputs[0].default_value = 1
        link(bs.inputs['Base Color'].links[0].from_socket, mult.inputs[1])
        link(ramp.outputs[0], mult.inputs[2])
        link(mult.outputs[0], bs.inputs['Base Color'])
        roughmap = n('ShaderNodeMapRange')
        roughmap.location = (-244, 849)
        roughmap.inputs['To Min'].default_value = rough - .162
        roughmap.inputs['To Max'].default_value = rough + .183
        link(fleck.outputs['Fac'], roughmap.inputs[0])
        link(roughmap.outputs[0], bs.inputs['Roughness'])
    mottled('sandcast', (.483, .461, .429), .517, .502, 2060, .000109, .283)
    mottled('satin alloy', (.586, .609, .608), .52, .402, 1328, .000067, .29)
    mottled('welded', (.481, .46, .397), .61, .369, 1488, .000103, .39)
    mottled('Inconel', (.304, .199, .143), .555, .605, 2126, .000121, .42)
    mottled('thermal ceramic', (.482, .349, .25), .26, .595, 1237, .000104, .34)
    mottled('pressed tab', (.325, .301, .26), .70, .445, 1927, .000049, .56)
    mottled('carpet', (.027, .024, .025), 0, .94, 1850, .00034, .73)
    mottled('wrinkle black', (.017, .017, .018), .224, .51, 1400, .000141, .42)
    mottled('heater duct', (.016, .015, .016), .038, .63, 2218, .000088, .36)
    shader('coolant hose', (.255, .024, .009), .0, .49, .32, noise=1200, grain=.000103)
    shader('air filter', (.436, .262, .126), .045, .81, .28, noise=2500, grain=.00026)
    shader('relay', (.11, .037, .011), .23, .42, noise=477)
    shader('gaiter', (.046, .045, .044), .06, .33, .36, noise=912, grain=.000051)
    shader('signal yellow', (.614, .066, .002), .027, .365)
    shader('binding', (.166, .002, .003), .02, .78, .19)
    shader('fabric thread', (.405, .0051, .011), .01, .80, .23)
    shader('iron', (.059, .063, .067), .75, .342, .42, noise=900, grain=.000051)
    shader('bright steel', (.39, .36, .315), .67, .34)
    shader('ribbon', (.012, .0123, .0131), .026, .599, .29, noise=2083, grain=.000116)
    shader('wheel leather', (.0118, .0126, .013), .017, .386, .437, noise=2080, grain=.000137)
    for name, amount in [('fabric', .416), ('carpet', .143), ('alcantara', .21), ('ribbon', .102)]:
        p = mats[name].node_tree.nodes['Principled BSDF']
        p.inputs['Sheen Weight'].default_value = amount
        p.inputs['Sheen Roughness'].default_value = .766
        p.inputs['Sheen Tint'].default_value = (.727, .031, .034, 1) if name == 'fabric' else (.18, .186, .193, 1)
    # Kevlar on unpainted inner panels and fabric-backed door liners.
    for name, base, finish, coat in [
        ('aramid', (.076, .031, .008, 1), (.49, .314, .091, 1), .13),
        ('clear carbon', (.002, .0028, .0029, 1), (.101, .100, .088, 1), .39)]:
        m = mats['carbon'].copy()
        m.name = name
        mats[name] = m
        mix = next(node for node in m.node_tree.nodes if node.type == 'MIX_RGB')
        mix.inputs[1].default_value = base
        mix.inputs[2].default_value = finish
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Roughness'].default_value = .44
        p.label = 'Woven composite  /  ' + name
        m.diffuse_color = tuple((v + w) * .5 for v, w in zip(base, finish))
