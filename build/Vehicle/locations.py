"""Two optional daylight checks of exactly the same body and materials.
Each inspection scene uses an upright, world-aligned projection for its surroundings.
The car and local light interact with a real diffuse ground plane.
"""
from forge import bpy, V, D, TAU, cos, sin, pi, radians, position, np


def irradiance(image):
    w, h = image.size
    pixels = np.empty(w * h * 4, 'f')
    image.pixels.foreach_get(pixels)
    luma = pixels.reshape((h, w, 4))[h // 2:, :, :3].mean(axis=2)
    angle = pi * (np.arange(h // 2) + .5) / h
    return float((luma * np.cos(angle)[:, None] * np.sin(angle)[:, None]).mean() * pi)


def environment(name, im, turn, lum):
    world = bpy.data.worlds.new(name)
    world.use_nodes = True
    nt = world.node_tree
    n = nt.nodes.new
    link = nt.links.new
    coord = n('ShaderNodeTexCoord')
    coord.location = (-964, 250)
    mapping = n('ShaderNodeMapping')
    mapping.location = (-746, 250)
    mapping.inputs['Rotation'].default_value.z = turn
    tx = n('ShaderNodeTexEnvironment')
    tx.image = im
    tx.location = (-471, 250)
    bg = nt.nodes['Background']
    bg.location = (-76, 250)
    nt.nodes['World Output'].location = (211, 250)
    link(coord.outputs['Generated'], mapping.inputs['Vector'])
    link(mapping.outputs[0], tx.inputs['Vector'])
    link(tx.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1 / lum
    return world


def ground(coll, key, im, turn, lum, radius):
    mat = bpy.data.materials.new(key + '  /  ground')
    mat.use_nodes = True
    mat.diffuse_color = (.113, .116, .12, 1)
    nt = mat.node_tree
    n = nt.nodes.new
    link = nt.links.new
    bs = nt.nodes['Principled BSDF']
    bs.location = (132, 412)
    bs.inputs['Specular IOR Level'].default_value = .186
    bs.inputs['Roughness'].default_value = .775
    def vector(op, src, b, x, y):
        node = n('ShaderNodeVectorMath')
        node.operation = op
        node.location = (x, y)
        link(src, node.inputs[0])
        if op == 'SCALE':
            node.inputs['Scale'].default_value = b
        elif op == 'SUBTRACT':
            node.inputs[1].default_value = b
        return node.outputs['Value'] if op == 'LENGTH' else node.outputs[0]
    g = n('ShaderNodeNewGeometry')
    g.location = (-1426, 460)
    pt = g.outputs['Position']
    r = vector('LENGTH', pt, 0, -1150, 850)
    p = vector('SUBTRACT', pt, (0, 0, 2.19 if key == 'Sun' else 1.14), -1160, 385)
    mm = n('ShaderNodeMapping')
    mm.location = (-913, 386)
    mm.inputs['Rotation'].default_value.z = turn
    link(p, mm.inputs[0])
    tx = n('ShaderNodeTexEnvironment')
    tx.location = (-643, 384)
    tx.image = im
    link(mm.outputs[0], tx.inputs[0])
    base = vector('SCALE', tx.outputs[0], .92 / lum, -279, 405)
    # Add world-space aggregate at the tyre contact patch. It provides
    # small-scale structure where a long-lens panorama has little detail.
    micro = n('ShaderNodeTexNoise')
    micro.location = (-1170, -9)
    micro.inputs['Scale'].default_value = 234
    micro.inputs['Detail'].default_value = 3.5
    micro.inputs['Roughness'].default_value = .698
    link(pt, micro.inputs[0])
    pores = n('ShaderNodeBump')
    pores.location = (-607, -112)
    pores.inputs['Distance'].default_value = .00092
    pores.inputs['Strength'].default_value = .54
    link(micro.outputs[0], pores.inputs['Height'])
    link(pores.outputs[0], bs.inputs['Normal'])
    contrast = n('ShaderNodeMapRange')
    contrast.location = (-852, 98)
    contrast.inputs['To Min'].default_value = .43 if key == 'Sun' else .785
    contrast.inputs['To Max'].default_value = 1.57 if key == 'Sun' else 1.215
    link(micro.outputs[0], contrast.inputs['Value'])
    grain = n('ShaderNodeVectorMath')
    grain.operation = 'SCALE'
    grain.location = (-71, 263)
    link(base, grain.inputs[0])
    link(contrast.outputs[0], grain.inputs['Scale'])
    link(grain.outputs[0], bs.inputs['Base Color'])
    # Contact shadows are computed by Cycles. At a distance switch back
    # to the measured incoming radiance, keeping a continuous horizon.
    ramp = n('ShaderNodeMapRange')
    ramp.location = (-613, 886)
    ramp.interpolation_type = 'SMOOTHERSTEP'
    link(r, ramp.inputs[0])
    ramp.inputs['From Min'].default_value = 4.26
    ramp.inputs['From Max'].default_value = 11.9
    em = n('ShaderNodeEmission')
    em.location = (142, 675)
    em.inputs[1].default_value = 1 / lum
    link(tx.outputs[0], em.inputs[0])
    mx = n('ShaderNodeMixShader')
    mx.location = (561, 608)
    link(ramp.outputs[0], mx.inputs[0])
    link(bs.outputs[0], mx.inputs[1])
    link(em.outputs[0], mx.inputs[2])
    nt.nodes['Material Output'].location = (812, 601)
    link(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    taps = 256
    def ring(a, z): return [(a * cos(TAU * j / taps), a * sin(TAU * j / taps), z) for j in range(taps)]
    me = bpy.data.meshes.new(key + '  /  apron')
    me.from_pydata(ring(radius + .12, -.47), [], [tuple(range(taps))])
    me.materials.append(mat)
    ob = bpy.data.objects.new(me.name, me)
    coll.objects.link(ob)
    wall = bpy.data.meshes.new(key + '  /  horizon')
    wall.from_pydata(ring(radius, -.49) + ring(radius, 42), [], [(i, (i + 1)%taps, (i + 1)%taps + taps, i + taps) for i in range(taps)])
    wall.materials.append(mat)
    horizon = bpy.data.objects.new(wall.name, wall)
    coll.objects.link(horizon)
    horizon.visible_diffuse = False
    horizon.visible_glossy = False
    horizon.visible_transmission = False
    horizon.visible_shadow = False
    for piece in (ob, horizon):
        piece.hide_select = True
        piece.display_type = 'WIRE'
    return mat


def site(base, name, key, src, turn, ev, radius, poses):
    scene = base.copy()
    scene.name = name
    scene.use_fake_user = True
    for coll in list(scene.collection.children):
        if coll.name[:2] in ('90', '91', '99'):
            scene.collection.children.unlink(coll)
    coll = bpy.data.collections.new(key + '  /  light and location')
    scene.collection.children.link(coll)
    path = D.parents[1] / 'assets' / 'Lighting' / src
    im = bpy.data.images.load(str(path))
    im.pack()
    im.filepath = '//Lighting/' + src
    lum = irradiance(im)
    scene.world = environment(name, im, turn, lum)
    scene.view_settings.exposure = ev
    scene.cycles.samples = 80
    scene.cycles.adaptive_threshold = .016
    scene.render.filepath = '//Views/' + key + '.png'
    ground(coll, key, im, turn, lum, radius)
    for ob in base.objects:
        if ob.type == 'LIGHT' and ob.name.startswith(('Cabin', 'Cockpit', 'Sill', 'Cluster', 'Dash ', 'Footwell', 'Bay ')):
            o = ob.copy()
            o.data = ob.data.copy()
            o.data.energy *= .18
            o.name = key + ' · ' + ob.name
            coll.objects.link(o)
    for i, (tag, az, el, lens, span, aim, fstop) in enumerate(poses):
        data = bpy.data.cameras.new(tag)
        data.lens = lens
        data.sensor_width = 36
        data.clip_start = .01
        data.clip_end = 250
        v = V((cos(radians(az)) * cos(radians(el)), sin(radians(az)) * cos(radians(el)), sin(radians(el))))
        cam = bpy.data.objects.new(tag, data)
        coll.objects.link(cam)
        dist = span * lens / 36
        cam.location = position(aim) + dist * v
        cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
        data.dof.use_dof = True
        data.dof.focus_distance = dist - .56
        data.dof.aperture_fstop = fstop
        data.dof.aperture_blades = 9
        if i == 0:
            scene.camera = cam
    return scene


def make(base):
    road = site(base, '03   /   Strada', 'Sun', 'tree_lined_driveway_4k.hdr', 4.56, .386, 21.6, [
        ('Strada', 54, 3.23, 77, 5.36, (2106, 0, 531), 3.95),
        ('Bend', 145, 8.51, 72, 5.62, (2420, 0, 506), 3.21),
        ('Daylight', 48, 8.5, 73, 5.13, (2054, 0, 524), 5.61),
        ('Horizon', 62, .58, 76, 5.39, (2152, 0, 572), 3.1)])
    dusk = site(base, '04   /   Sera', 'Dusk', 'suburban_parking_area_4k.hdr', 4.81, .215, 16.8, [
        ('Sera', 48, 8.5, 73, 5.13, (2054, 0, 524), 4.31),
        ('Piazza', 57, 2.31, 73, 5.53, (2145, 0, 509), 3.69),
        ('Evening', 151, 6.6, 74, 5.15, (2390, 0, 530), 4.24),
        ('BlueHour', -48, 4.22, 77, 5.39, (2062, 0, 534), 3.55)])
    return road, dusk
