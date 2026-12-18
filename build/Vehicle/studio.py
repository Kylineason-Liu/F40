from forge import *
import forge
from mathutils import Vector, Matrix
from math import radians


def diffusion_cards(group):
    """Graded studio silks. Camera invisible, aligned in the glossy light paths."""
    def card(name, loc, aim, w, h, level, angle=0, colour=(.902, .951, 1), style=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N = nt.nodes.new
        L = nt.links.new
        cr = N('ShaderNodeTexCoord')
        cr.location = (-1030, 230)
        xy = N('ShaderNodeSeparateXYZ')
        xy.location = (-840, 245)
        L(cr.outputs['Generated'], xy.inputs[0])
        ramps = []
        for j, control in enumerate([[(0, 0), (.122, 1), (.872, 1), (1, 0)], [(0, 0), (.09, .46), (.385, 1), (.714, .603), (1, 0)] if not style else [(0, 0), (.12, .13), (.48, .44), (.925, 1), (1, 0)]]):
            n = N('ShaderNodeValToRGB')
            n.location = (-623, 342 - 307 * j)
            r = n.color_ramp
            r.interpolation = 'EASE'
            for k, (u, c) in enumerate(control):
                el = r.elements[k] if k == 0 or k == len(control) - 1 else r.elements.new(u)
                el.position = u
                el.color = (c, c, c, 1)
            L(xy.outputs[j], n.inputs[0])
            ramps.append(n.outputs[0])
        s = N('ShaderNodeMath')
        s.operation = 'MULTIPLY'
        s.location = (-258, 195)
        for j, socket in enumerate(ramps):
            L(socket, s.inputs[j])
        mask = N('ShaderNodeMixShader')
        mask.location = (82, 200)
        bg = N('ShaderNodeBsdfTransparent')
        bg.location = (-118, 20)
        e = N('ShaderNodeEmission')
        e.location = (-117, -95)
        e.inputs[0].default_value = (*colour, 1)
        e.inputs[1].default_value = level
        for j, src in enumerate([s.outputs[0], bg.outputs[0], e.outputs[0]]):
            L(src, mask.inputs[j])
        out = N('ShaderNodeOutputMaterial')
        out.location = (347, 158)
        L(mask.outputs[0], out.inputs[0])
        data = bpy.data.meshes.new(name)
        data.from_pydata([(i * w / 2, j * h / 2, 0) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], [], [(0, 1, 2, 3)])
        data.materials.append(m)
        o = bpy.data.objects.new(name, data)
        group.objects.link(o)
        o.location = loc
        o.rotation_euler = ((Vector(aim) - Vector(loc)).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(radians(angle), 3, 'Z')).to_euler()
        o.display_type = 'WIRE'
        o.visible_camera = False
        o.visible_shadow = False
        o.visible_diffuse = False
        o.visible_transmission = False
        o.visible_volume_scatter = False
        o.visible_glossy = True
    card('Silk • upper rear', (-3.8, .12, 3.05), (0, 0, .57), 8.2, 2.75, 2.16, 4, style=1)
    card('Silk • forward', (3.92, .34, 2.03), (-1.04, 0, .56), 5.81, 1.87, 1.23, -5, style=1)
    card('Silk • skyline', (.1, 0, 3.65), (.06, 0, 0), 6.39, 5.03, 1.17, 4)
    for k in (-1, 1):
        card('Silk • shoulders', (-.63, k * 4.86, 1.37), (0, 0, 0), 8.16, 1.3, 1.58, 8 * k, style=1)
        card('Silk • low', (0, k * 4.02, -.03), (0, 0, 0), 7.75, .613, 1.125, -3 * k)


def studio():
    g = group('90 · Studio   /   lighting')
    forge.root = None
    world = bpy.data.worlds.new('Torino   /   studio')
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.265, .275, .30, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .64
    def area(name, at, look, sz, power, col=(1, .982, .96), angle=0):
        data = bpy.data.lights.new(name, 'AREA')
        data.shape = 'RECTANGLE'
        data.size = sz[0]
        data.size_y = sz[1]
        data.energy = power
        data.color = col
        ob = obj(name, data)
        ob.location = V(at)
        ob.rotation_euler = ((V(look) - ob.location).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(radians(angle), 3, 'Z')).to_euler()
        return ob
    def panel(ob, level, blur=.225):
        # Graduated diffusion on the face of each softbox. Feathered edges
        # keep a broad reflected strip from blowing out a curved panel.
        l = ob.data
        l.use_nodes = True
        nt = l.node_tree
        N = nt.nodes.new
        L = nt.links.new
        em = next(k for k in nt.nodes if k.type == 'EMISSION')
        uv = N('ShaderNodeTexCoord')
        uv.location = (-1240, 200)
        xy = N('ShaderNodeSeparateXYZ')
        xy.location = (-1020, 240)
        L(uv.outputs['UV'], xy.inputs[0])
        def feather(index, radius, y):
            ramp = N('ShaderNodeValToRGB')
            ramp.location = (-785, y)
            cr = ramp.color_ramp
            cr.interpolation = 'EASE'
            cr.elements[0].color = (0, 0, 0, 1)
            cr.elements[1].color = (0, 0, 0, 1)
            for u in (radius, 1 - radius):
                cr.elements.new(u).color = (1, 1, 1, 1)
            L(xy.outputs[index], ramp.inputs[0])
            return ramp.outputs[0]
        xyout = N('ShaderNodeMath')
        xyout.location = (-448, 180)
        xyout.operation = 'MULTIPLY'
        L(feather(0, .145, 370), xyout.inputs[0])
        L(feather(1, blur, 80), xyout.inputs[1])
        lightpath = N('ShaderNodeLightPath')
        lightpath.location = (-690, -320)
        vals = N('ShaderNodeMath')
        vals.operation = 'MULTIPLY_ADD'
        vals.location = (-398, -175)
        vals.inputs[1].default_value = level - 1
        vals.inputs[2].default_value = 1
        L(lightpath.outputs['Is Glossy Ray'], vals.inputs[0])
        out = N('ShaderNodeMath')
        out.operation = 'MULTIPLY'
        out.location = (-142, 200)
        L(xyout.outputs[0], out.inputs[0])
        L(vals.outputs[0], out.inputs[1])
        L(out.outputs[0], em.inputs[0])
        em.inputs[1].default_value = 1.
    panel(area('01   /   Ceiling silk', (.6, 1.8, 5.7), (0, 0, 0), (7.9, 3.7), 1040, angle=80), .39, .38)
    panel(area('02   /   Driver contour', (-1.9, 4.1, 3.2), (0, 0, .1), (5.61, .48), 142, angle=10), .71)
    panel(area('03   /   Passenger contour', (2.99, -4.7, 3.7), (.3, 0, .1), (4.93, .376), 182, (.936, .969, 1), -7), .68)
    panel(area('04   /   Frontal diffusion', (5.4, -.9, 2.58), (0, 0, .2), (4.9, 2.4), 445), .44)
    panel(area('05   /   Rear diffusion', (-5.2, .1, 2.38), (-.4, 0, .1), (4.7, 2.46), 538, (.968, .98, 1)), .32)
    panel(area('06   /   Nose kicker', (4.4, 3.5, 1.74), (.5, 0, -.2), (.56, 2.95), 54), .82)
    panel(area('07   /   Rear kicker', (-4.9, 3.2, .98), (-1., 0, -.3), (.53, 2.3), 117), .74)
    panel(area('08   /   Background', (0, -4.4, 4.4), (0, -5, -.47), (6.8, 3.7), 122, (.86, .925, 1)), .21)
    panel(area('09   /   Near wheel return', (-1, 5.7, .15), (0, 0, -.19), (5.99, 1.15), 188), .48)
    panel(area('10   /   Far wheel return', (1, -5.5, .42), (0, 0, -.22), (5.95, 1.14), 180), .48)
    panel(area('11   /   Roof ribbon', (-.68, -.28, 5.82), (0, 0, .23), (5.5, .27), 120, angle=45), .87)
    panel(area('12   /   High left strip', (-3.4, 1.46, 4.9), (.5, 0, .1), (4.76, .215), 115, angle=117), .93)
    panel(area('13   /   High right strip', (-3.4, -1.46, 4.9), (.5, 0, .1), (4.76, .215), 97, angle=49), .93)
    panel(area('14   /   Low bounce', (-3.35, -.54, -.348), (-1.83, 0, -.276), (2.32, .229), 22), .6)
    panel(area('15   /   Front bounce', (3.84, .37, -.27), (1.71, 0, -.17), (2.15, .27), 10.5), .65)
    # Long side book lights: low intensity but broad specular return
    # along the curved side glazing, extending into the rear canopy.
    for h in (-1,1):
        panel(area('Side window scrim',(.39,h*4.43,3.228),(.12,h*.812,.339),(5.32,1.51),102,(.916,.953,1.),4*h),.72)
    panel(area('Rear glass • catch',(-5.74,-1.82,1.347),(-1.83,0,.198),(2.94,.298),65,(1,.982,.964),8),.8)
    # Small interior bounce sources compensate for light lost through laminated glazing.
    for tag, pos, aim, size, power in [
        ('Rear return', (-3.74, 0, -.098), (-1.77, 0, -.17), (3.3, .83), 65),
        ('Front return', (4.17, 0, -.19), (1.36, 0, -.08), (3.3, .83), 43),
        ('Cabin bouncer', (-.032, .273, .436), (.66, .312, .06), (.51, .193), 17.0),
        ('Sill fill', (-.020, -.506, .325), (.481, .48, .018), (.276, .14), 12.2),
        ('Cockpit fill', (.26, .02, .498), (-.164, .27, .092), (.46, .21), 7.2),
        ('Cluster fill', (.062, -.23, .33), (.586, .273, .137), (.218, .114), 19.7),
        ('Footwell fill', (.357, .02, -.023), (.681, .182, -.188), (.264, .158), 3.3),
        ('Dash return', (.269, .386, .151), (.595, .343, .207), (.179, .091), 1.53),
        ('Bay fill', (-.912, .01, .45), (-1.249, .044, .222), (.625, .144), 3.9)]:
        lamp = area(tag, pos, aim, size, power)
        lamp.visible_glossy = False
    # Broad silver cards devoted to the four wheels, softly graduated
    # for the machining marks around the barrel and centre-lock hardware.
    for h in (-1, 1):
        spot = area('Wheel softbox', (.13, h * 3.75, .538), (.09, h * .91, -.154),
                    (4.48, 1.11), 156, (.977, .993, 1.), -3.2 * h)
        panel(spot, .96, .392)
    # A narrow floor bounce reveals the three vanes under each tail lamp.
    for i in (-1, 1):
        fill = area('Valance return', (-2.63, .726 * i, -.418), (-1.93, .708 * i, -.256), (.373, .064), .99)
        fill.visible_glossy = False
    floor = [(.1, 0), (4100, 0), (5600, 0)]
    floor += [(49300 + 3300 * sin(t), 3300 - 3300 * cos(t)) for t in lin(0, pi / 2, 64)]
    floor += [(52600, 26000)]
    rows('Infinity cove', [[(2273 + r * cos(a), r * sin(a), z) for a in lin(0, TAU, 168)[:-1]] for r, z in floor], 'floor', close=True, flip=True)
    cyl('Central pad', (2273, 0, -2), Z, 1, 3, 'floor', 0, 168)
    group('91 · Cameras   /   studies')
    for name, (az, el, lens, span, aim) in poses.items():
        a, b = radians(az), radians(el)
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.sensor_width = 36
        data.dof.use_dof = False
        data.clip_start = .01
        data.clip_end = 250
        ob = obj(name, data)
        vec = V((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
        ctr = position(aim)
        ob.location = ctr + vec * (span * lens / 36)
        ob.rotation_euler = (-vec).to_track_quat('-Z', 'Y').to_euler()
        cameras[name] = ob
    import front_studies
    front_studies.install(scene, cameras, next(c for c in scene.collection.children if c.name.startswith('91')))
    # Plan views are genuine orthographic projections. Avoid a pole flip
    # in to_track_quat at 90 degrees by specifying the transverse axis.
    for key, span in [('LidPair', 2.10), ('LidPlan', 1.135)]:
        camera = cameras[key]
        camera.rotation_euler = (0, 0, radians(90))
        camera.location = position(poses[key][-1]) + V((0, 0, 5.0))
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = span
    for key, angle in [('LidPort', -.191), ('LidStarboard', 9.08), ('LidRake', -.436), ('LidAbove', .674)]:
        cameras[key].rotation_euler.rotate_axis('Z', radians(angle))
    # Perspective studies estimated by fitting both visible rim ellipses.
    for key, (az, el, d, lens, sx, sy) in {
        'Profile': (86.73, -.51, 17.46, 120.5, .0044, -.0015),
        'Low': (53.59, -1.052, 24.46, 171.2, .00566, .00208),
        'SideRear': (-133.81, -.836, 33.30, 240, -.02835, .01841)
    }.items():
        c = cameras[key]
        a, b = radians(az), radians(el)
        vec = V((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
        c.location = position((2179, 0, 537)) + vec * d
        if c.location.z < -.45:
            raise ValueError("Study camera below the floor: " + key)
        c.rotation_euler = (-vec).to_track_quat('-Z', 'Y').to_euler()
        c.data.lens = lens
        c.data.shift_x = sx
        c.data.shift_y = sy
    # Roof is registered to the overhead photograph. Plan is the level view.
    cameras['Roof'].rotation_euler.rotate_axis('Z', radians(.714))
    cameras['Roof'].data.shift_y = -.00259
    cameras['Front'].rotation_euler.rotate_axis('Z', radians(.117))
    cameras['Profile'].rotation_euler.rotate_axis('Z', radians(.085))
    cameras['Low'].rotation_euler.rotate_axis('Z', radians(-.24))
    cameras['SideRear'].rotation_euler.rotate_axis('Z', radians(.148))
    for name, eye, look, lens in [
            ('Instruments', (2425, -297, 902), (1697, 217, 585), 21),
            ('Interior', (2358, 44, 901), (1592, 55, 546), 16),
            ('Gauges', (1988, 365, 666), (1657, 363, 716), 25.3),
            ('Momo', (2240, -4, 782), (1736, 327, 580), 24),
            ('Shift', (2061, -243, 806), (1853, 70, 398), 28),
            ('DriversSeat', (2382, 310, 851), (1673, 188, 560), 20),
            ('Plenum', (4036, -167, 1480), (3320, 0, 746), 34),
            ('Bay', (4040, 124, 1260), (3277, 0, 686), 29)]:
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.clip_start = .008
        data.clip_end = 250
        ob = obj(name, data)
        ob.location = position(eye)
        ob.rotation_euler = (position(look) - ob.location).to_track_quat('-Z', 'Y').to_euler()
        cameras[name] = ob
    scene.camera = cameras['Poster']
    # A low level of real street reflections under the neutral strip lights.
    envpath = D.parents[1] / 'assets' / 'Lighting' / 'urban_street_01_2k.hdr'
    if envpath.exists():
        nt = world.node_tree
        L = nt.links.new
        tx = nt.nodes.new('ShaderNodeTexEnvironment')
        tx.image = bpy.data.images.load(str(envpath))
        tx.image.pack()
        tx.image.filepath = '//Lighting/urban_street_01_2k.hdr'
        cr = nt.nodes.new('ShaderNodeTexCoord')
        cr.location = (-1230, 40)
        rot = nt.nodes.new('ShaderNodeMapping')
        rot.location = (-993, 50)
        rot.inputs['Rotation'].default_value.z = 5.70
        tx.location = (-710, 50)
        L(cr.outputs['Generated'], rot.inputs[0])
        L(rot.outputs[0], tx.inputs[0])
        L(tx.outputs[0], nt.nodes['Background'].inputs[0])
        nt.nodes['Background'].inputs[1].default_value = .49
    # Where an interior viewpoint sees sky beyond the cyc, continue the
    # backdrop tone. World reflections and soft illumination remain intact.
    nt = world.node_tree
    L = nt.links.new
    bg = nt.nodes.get('Background')
    out = nt.nodes.get('World Output')
    m = nt.nodes.new('ShaderNodeMixShader')
    m.location = (443, 139)
    env = nt.nodes.new('ShaderNodeBackground')
    env.location = (138, -140)
    env.inputs[0].default_value = (.035, .037, .043, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    lp.location = (136, 482)
    L(lp.outputs['Is Camera Ray'], m.inputs[0])
    L(bg.outputs[0], m.inputs[1])
    L(env.outputs[0], m.inputs[2])
    out.location = (695, 131)
    L(m.outputs[0], out.inputs[0])
    for lamp in g.objects:
        if lamp.type == 'LIGHT':
            lamp.data.energy *= .88 if lamp.name[0].isdigit() else .81
    # Two silk layers let the strip define the car's curvature without
    # blowing out the bonnet and the shallow rear glazing at grazing angles.
    reflect = {'01': .57, '04': .175, '05': .32, '09': .82, '10': .82, '11': .59, '12': .366, '13': .34}
    for lamp in list(g.objects):
        if lamp.type == 'LIGHT' and lamp.name[:2] in reflect:
            k = reflect[lamp.name[:2]]
            bounce = lamp.copy()
            bounce.data = lamp.data.copy()
            bounce.name = lamp.name + ' · indirect fill'
            bounce.visible_glossy = False
            bounce.data.energy *= 1 - k
            lamp.data.energy *= k
            g.objects.link(bounce)
    diffusion_cards(g)
    for ob in g.objects:
        if ob.type != 'LIGHT':
            continue
        if ob.name.startswith(('Cockpit', 'Sill', 'Cluster', 'Dash return', 'Cabin bouncer')):
            ob.data.energy *= .68
        if ob.name[:2] in ('01', '05', '12', '13'):
            ob.data.energy *= .89 if 'indirect fill' in ob.name else .674
        if ob.name[:2] == '14':
            ob.data.energy *= .63
        if ob.name[:2] == '15':
            ob.data.energy *= .48
        if ob.name[:2] in ('09', '10'):
            ob.data.energy *= 1.418
        if ob.name[:2] in ('13', '12', '11'):
            ob.data.energy *= .785
        if ob.name[:2] in ('08', '14', '15'):
            ob.data.energy *= .476
        if ob.name.startswith(('Footwell', 'Cluster', 'Cabin', 'Dash ')):
            ob.data.energy *= 1.312
    if os.getenv('LIGHTS') == 'day':
        for ob in g.objects:
            if ob.type == 'LIGHT' and ob.name[0].isdigit():
                ob.hide_render = True
        world.node_tree.nodes['Background'].inputs[0].default_value = (.665, .751, .89, 1)
        world.node_tree.nodes['Background'].inputs[1].default_value = 1.4
        fill = bpy.data.lights.new('Daylight', 'SUN')
        fill.energy = 2.4
        fill.angle = .22
        fill.color = (1, .93, .825)
        o = bpy.data.objects.new('Daylight', fill)
        g.objects.link(o)
        o.rotation_euler = (radians(32), radians(-27), radians(25))
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1500
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = os.getenv('VIEW', 'Khronos PBR Neutral')
    scene.view_settings.exposure = float(os.getenv('EV', '-1.11'))
    c = scene.cycles
    c.max_bounces = 7
    c.glossy_bounces = 4
    c.diffuse_bounces = 2
    c.transparent_max_bounces = 16
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 5
    c.use_denoising = True
    c.samples = 80
    c.adaptive_threshold = .017
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = '//Views/Render.png'
    for area in bpy.data.screens['Layout'].areas:
        if area.type == 'VIEW_3D':
            sp = area.spaces.active
            sp.clip_start = .005
            sp.clip_end = 400
            sp.overlay.show_overlays = False
            sp.shading.color_type = 'MATERIAL'
            sp.shading.show_cavity = True
            sp.region_3d.view_distance = 5
            sp.region_3d.view_perspective = 'CAMERA'
            sp.region_3d.view_camera_zoom = 9


cameras = {}
focus = (2180, 0, 510)
poses = {'Hero': (43, 11, 61, 5.42, (1960, 0, 535)), 'Tail': (140, 9, 65, 5.47, (2370, 0, 542)),
       'Profile': (89.22, -.192, 152, 5.12, (2174, 0, 527)), 'ProfileWide': (86.344, -.23381, 76.7, 5.38, (2179, 0, 537)), 'Driver': (90, .025, 199, 5.12, focus), 'Passenger': (-90, .025, 199, 5.12, focus),
       'HeadOn': (0, 0, 220, 3.14, (2179, 0, 540)),
       'Front': (-.058, -1.278, 207.5, 3.16, (2179, 0, 568)), 'Rear': (180, -.64, 234, 3.14, (2179, 0, 526)),
       'Roof': (90, 89.998, 190, 5.33, focus), 'High': (-45, 31, 64, 5.88, (2010, 0, 545)),
       'Quarter': (-137, 24, 67, 5.83, (2380, 0, 495)), 'Low': (54.55, -.37, 163, 5.16, (2186, 0, 539)),
       'SideRear': (-134.3, -.704, 159, 5.05, (2360, 0, 546)), 'Nose': (36, 23, 84, 2.52, (535, 65, 465)),
       'NoseSide': (80.1, .17, 124, 1.583, (711, 784, 386)),
       'Mirror': (-136.8, .635, 96, .554, (1626, -883, 746)),
       'MirrorReturn': (-149, 9.6, 98, .63, (1647, -842, 723)),
       'NoseProfile': (82.6, 1.1, 122, 2.13, (989, 872, 547)),
       'Flank': (-129.6, 1.1, 82, 2.53, (1763, -839, 438)),
       'MirrorLead': (39, 11.4, 94, .627, (1659, 849, 733)),
       'Wing': (-119, 11, 85, 1.08, (4060, -806, 870)),
       'Axle': (-121, 7, 83, 1.56, (3465, -873, 426)),
       'Glass': (19, 23, 84, 1.32, (331, 522, 487)),
       'Bumper': (-165, 6, 84, 2.59, (4226, 0, 556)),
       'Coachwork': (118, 7, 92, 2.3, (1760, 876, 562)),
       'Poster': (48, 8.5, 73, 5.13, (2054, 0, 524)),
       'WheelFront': (89.99, 2.1, 97, 1.197, (1048, 874, 358)), 'WheelRear': (103, 3, 97, 1.298, (3485, 924, 399)),
       'Rim': (72, 6, 85, 1.066, (1048, 855, 353)), 'Vent': (116, 8, 86, 1.86, (2740, 790, 555)),
       'Hatch': (128, 35.4, 85, 2.06, (3739, 115, 888)),
       'Signal': (-158, 7.22, 81, .862, (4282, -633, 642)),
       'Duct': (77, 5.5, 88, 1.42, (2570, 865, 480)),
       'Apron': (172, -2.05, 80, 2.75, (4181, 0, 357)), 'Brake': (30, 1.4, 86, 1.64, (91, 580, 286)),
       'Fender': (-146, 8, 82, 1.27, (1514, -801, 494)),
       'Motor': (154, 60, 71, 2.57, (3360, 0, 844)), 'Cockpit': (-104, 16, 35, 1.67, (1844, 230, 650))}
# Additional low and oblique views for the surface inspection.
poses.update({
 'Bow': (39, 22, 86, 2.31, (517, 116, 504)), 'Line': (87, .1, 152, 1.762, (787, 752, 532)),
 'Far': (-51, 5.3, 113, 2.18, (761, -175, 521)), 'Beam': (-20, 36, 80, 2.323, (609, -80, 518)),
 'Side': (64, 11.3, 104, 1.715, (716, 635, 533)), 'In': (3, 12, 96, 2.14, (573, 20, 547)),
 'Arch': (-86, 12, 136, 1.97, (858, -730, 537)), 'Track': (91, -2, 122, 1.785, (818, 738, 558)),
 'Crown': (93, 68, 83, 3.24, (788, 0, 479)), 'RearLine': (-123, 20, 72, 2.371, (3593, -543, 735)),
 'DoorPanel': (93, 19, 102, 2.727, (2276, 810, 475)), 'QuarterLine': (-99, 13, 122, 1.912, (3733, -720, 699)),
 'Plan': (90, 89.998, 190, 5.33, focus),
 'Aero': (-154, 17, 113, .836, (4140, -723, 1011)),
 'LidPair': (0, 89.999, 115, 2.1, (506, 0, 510)),
 'LidPlan': (0, 89.999, 115, 1.135, (393, 685, 510)),
 'LidAbove': (.221, 69.531, 38.1055, 2.10, (360, 0, 513)),
 'LidPort': (-17.68, 20.907, 98.445, 1.07, (340, 680, 510)),
 'LidStarboard': (2.61, 22.022, 109.767, 1.07, (340, -680, 510)),
 'LidRake': (47.426, 9.1, 160.18, 2.015, (360, 0, 513)),
 'LidFold': (19, 57, 109, .817, (518, 685, 575)),
 'Lamp': (17, 16, 112, .972, (354, 663, 480)),
 'Cab': (27, 18, 81, 2.038, (1755, 322, 818))})


def link_bounce(base):
    """Keep the grazing sources off the floor, including their near-plane edges."""
    wheel_surfaces = bpy.data.collections.new('Light links   /   Speedline')
    for c in base.collection.children:
        if c.name.startswith('04'):
            wheel_surfaces.children.link(c)
    for ob in base.objects:
        if ob.type == 'LIGHT' and ob.name.startswith('Wheel softbox'):
            ob.light_linking.receiver_collection = wheel_surfaces
    receivers = bpy.data.collections.new('Light links   /   F40 body and fittings')
    for coll in list(bpy.data.collections):
        if coll.name.startswith(('0', 'S1', 'S2', 'S3', 'S4', '99')):
            receivers.children.link(coll)
    for ob in base.objects:
        if ob.type == 'LIGHT' and ob.name.startswith(('09 ', '10 ', '14 ', '15 ', 'Rear return', 'Front return', 'Valance return')):
            ob.light_linking.receiver_collection = receivers


def render():
    p = bpy.context.preferences.addons['cycles'].preferences
    if os.getenv('DEVICE') != 'CPU':
        try:
            p.compute_device_type = 'METAL'
            p.refresh_devices()
            if any(d.type == 'METAL' for d in p.devices):
                for d in p.devices:
                    d.use = d.type == 'METAL'
                scene.cycles.device = 'GPU'
        except Exception as exc:
            print(exc)
    print('Cycles', scene.cycles.device, flush=True)
    folder = D / os.getenv('OUT', '../../output/Views')
    folder.mkdir(exist_ok=True, parents=True)
    w = int(os.getenv('W', 800))
    scene.render.resolution_x = w
    scene.render.resolution_y = round(w * .625)
    scene.cycles.samples = int(os.getenv('SPP', 6))
    for key in os.getenv('VIEWS', '').split():
        scene.camera = cameras[key]
        scene.render.filepath = str(folder / (key + '.png'))
        bpy.ops.render.render(write_still=True)
