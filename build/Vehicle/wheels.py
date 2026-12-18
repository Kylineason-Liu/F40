"""Speedline-style split rims. Different track, dish, tyre section and offset on each axle."""
from forge import *
import forge


def compound():
    # Continuous editable displacement texture on a cylindrical UV unwrap.
    h, w = 2048, 640
    a, b = np.mgrid[:h, :w].astype('f')
    x = (b + .5) / w * 2 - 1
    y = (a + .5) / h * 64
    def slot(d, w, falloff=.006):
        return np.clip((w - abs(d)) / falloff + .5, 0, 1)
    lanes = sum(slot(x - f, .024) for f in [-.60, -.19, .19, .60])
    ax = abs(x)
    taper = np.clip((ax - .65) * 3.4, 0, 1)
    cuts = np.abs((y + .43 * np.sign(x) + .84 * ax - .95 * ax * ax + .16)%1 - .5)
    lanes += slot(cuts, .043 + taper * .04, .024) * np.clip((ax - .18) * 37, 0, 1)
    lanes += slot((y + .8 * x + .30)%1 - .5, .035, .02) * np.clip((.19 - ax) * 40, 0, 1)
    lanes += slot((2 * y + 1.8 * x + .6)%1 - .5, .026, .035) * np.clip((ax - .603) * 22, 0, 1) * .52
    v = 1 - np.clip(lanes, 0, 1) * np.clip((1 - ax) * 8, 0, 1)
    buf = np.ones((h, w, 4), 'f')
    buf[:, :, :3] = v[:, :, None]
    im = bpy.data.images.new('P Zero • tread and shoulder grooves', width=w, height=h, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(buf.ravel())
    im.pack()
    t = mats['tyre'].node_tree
    bs = t.nodes['Principled BSDF']
    N = t.nodes.new
    L = t.links.new
    tx = N('ShaderNodeTexImage')
    tx.location = (-1150, 520)
    tx.image = im
    bump = N('ShaderNodeBump')
    bump.location = (-365, 600)
    bump.inputs['Strength'].default_value = .85
    bump.inputs['Distance'].default_value = .00215
    L(tx.outputs[0], bump.inputs['Height'])
    L(bs.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    L(bump.outputs['Normal'], bs.inputs['Normal'])
    mix = N('ShaderNodeMixRGB')
    mix.location = (-305, 385)
    mix.inputs[1].default_value = (.0003, .0003, .0003, 1)
    L(tx.outputs[0], mix.inputs[0])
    L(bs.inputs['Base Color'].links[0].from_socket, mix.inputs[2])
    L(mix.outputs[0], bs.inputs['Base Color'])


def tyre(p, h, a, R, name):
    half = [(0, R), (.24, R - .1), (.58, R - .6), (.75, R - 1.6), (.837, R - 3.7), (.873, R - 6), (.904, R - 10), (.937, R - 16), (.959, R - 24), (.982, R - 34), (1, R - 48), (.996, 253), (.978, 245), (.942, 239), (.94, 224), (.85, 214)]
    profile = [(-x * a, r) for x, r in reversed(half[1:])] + [(x * a, r) for x, r in half]
    angles = lin(0, TAU, 192)[:-1]
    verts = []
    faces = []
    uv = []
    inds = []
    for v, r in profile:
        for t in angles:
            z = p.z + r * sin(t)
            if z < 12:
                z = 0 if z < -4 else (z + 4)**2 / 16 if z < 4 else z
            verts.append((p.x + r * cos(t), p.y + h * v, z))
    N = len(angles)
    for i in range(len(profile)):
        for j in range(N):
            u = i * N
            v = (i + 1)%len(profile) * N
            f = [u + j, u + (j + 1)%N, v + (j + 1)%N, v + j]
            tex = [(.5 + .5 * profile[k%len(profile)][0] / a, t / N) for k, t in [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]]
            if h < 0:
                f.reverse()
                tex.reverse()
            faces.append(f)
            inds.append(0 if 6 <= i < 24 else 1)
            uv.extend(tex)
    ob = mesh('P Zero • ' + ('335/35 ZR17' if a > 140 else '245/40 ZR17'), verts, faces, ['tyre', 'sidewall'], indices=inds, src=name)
    l = ob.data.uv_layers.new()
    l.data.foreach_set('uv', [v for q in uv for v in q])


def make():
    compound()
    for rear in [False, True]:
        for h in (1, -1):
            wheel(rear, h)
    set_root()


def wheel(rear, h):
    source = ('Cylinder.002' if h > 0 else 'Cylinder.003') if rear else ('Cylinder.001' if h > 0 else 'Cylinder.011')
    wheelx = round(2273 - 1000 * original[source].location.x)
    p = V((wheelx, (803 if rear else 797) * h, 325 if rear else 306))
    ax = Y * h
    R = 333 if rear else 314
    a = 167.5 if rear else 122.5
    tag = ('Rear' if rear else 'Front') + (' · L' if h > 0 else ' · R')
    set_root()
    group('04 · Running gear   /   ' + tag)
    hub = obj('Axle   /   ' + tag)
    hub.location = position(p)
    hub.empty_display_size = .075
    parent(hub)
    set_root(hub)
    tyre(p, h, a, R, source)
    rim = a * .941
    dish = rim - (70 if rear else 26)
    def circle(label, z, r, t, m, n=112): return ring(label, p + ax * z, ax, r, t, m, n, 8)
    for r, d, t in [(R - 42, .995, 1.12), (R - 45, .998, .6), (249, .993, .8), (246, .978, .76), (244, .967, 1.38)]:
        circle('Mould mark', a * d, r, t, 'raised')
    for text, angle, ht, gap in [('PIRELLI', -71 if rear else 94, 24, 15.4), ('P ZERO', 114 if rear else -66, 22.1, 15), ('335/35 ZR17' if rear else '245/40 ZR17', 162, 10.5, 7.8), ('RADIAL', 9, 10, 7.9)]:
        radius = 277 if rear else 260
        for j, ch in enumerate(text):
            if ch == ' ':
                continue
            al = radians(angle) + ((len(text) - 1) * .5 - j) * gap / radius
            rad = Z * sin(al) + X * h * cos(al)
            tangent = X * h * sin(al) - Z * cos(al)
            badge('Moulded lettering', p + rad * radius + ax * (a - .22), tangent, rad, ch, ht, 'raised', depth=.754, italic=.123, font='Arial Black' if ht > 20 else 'Arial Bold')
    # Split rim with rolled outer lip, turned recess and bolt land.
    turn('Speedline • outer hoop', p, ax, [(-rim, 205), (-rim, 232), (-rim + 6, 235), (-rim + 10, 231), (rim - 5, 226), (rim, 235), (rim + 2, 235.5), (rim + 4, 232), (rim + 4, 227), (rim + 2, 221), (rim - 3, 217), (dish + 10, 212), (dish + 7, 209), (dish + 6, 181), (dish + 3, 175), (dish - 4, 174), (dish - 9, 180), (dish - 10, 202), (-rim, 203)], 'wheel satin', 144, True)
    circle('Diamond-cut bead', rim + 3, 231.2, 2.23, 'polish')
    circle('Barrel step', dish + 6, 211, 1.9, 'chrome')
    circle('Inner seam', dish + 6, 185, 1.5, 'anodised')
    circle('Centre casting seam', dish + 8, 181, 3.8, 'alloy')
    circle('Barrel ridge', dish + 7, 205, .85, 'chrome')
    # One-piece brake rotor with countersunk drill pattern.
    plane = dish - 43
    cyl('Ventilated rotor', p + ax * plane, ax, 163, 26, 'rotor', 2, 144)
    # Heat-treated annulus and ventilation gap, visible between the spokes.
    circle('Floating disc • slot',plane,162.3,1.42,'iron')
    circle('Floating disc • lip',plane+10,162.1,.84,'steel')
    for rad in (116, 134, 155, 160):
        circle('Rotor score', plane + 13, rad, .25, 'steel')
    cyl('Rotor hat', p + ax * (plane + 17), ax, 88, 22, 'anodised', 2, 72)
    vs = []
    fs = []
    for j in range(28):
        for k in range(4):
            al = TAU * j / 28 + .036 * k
            rad = 107 + 15 * k
            ctr = p + V((rad * cos(al), h * (plane + 13.3), rad * sin(al)))
            fs.append(tuple(range(len(vs), len(vs) + 9)))
            vs.extend([ctr + V((4.4 * cos(t), 0, 4.4 * sin(t))) for t in lin(0, TAU, 9)[:-1]])
    mesh('Cross-drilled rotor • 112 ports', vs, fs, 'dark', sm=False)
    q = p + ax * (plane + 4) + X * (143 if not rear else -143) + Z * 8
    block('Brembo • caliper', q, (76, 57, 145), 'anodised', 20)
    badge('Brembo script', q + ax * 30, -Z, X * h, 'brembo', 21, 'white', depth=.35)
    # One continuous machined disc. Five through-windows, a genuine
    # recess in each spoke and a round bowl around the central nut.
    def radial(t, r, z): return p + V((cos(t) * r, h * z, sin(t) * r))
    phase = radians(((95.3 if rear else 190.5) if h > 0 else (117.5 if rear else 235.0)))
    def plane(x, z, d=0):
        return p + X * x + Z * z + ax * (dish + 12.5 + d)
    def rotate(loop, ang):
        return [(u * cos(ang) - v * sin(ang), u * sin(ang) + v * cos(ang)) for u, v in loop]
    gap = curve([(97, 0), (100, -9), (151, -58), (155, -59), (159, -55), (165, -38),
           (169, -17), (170, 0), (169, 17), (165, 38), (159, 55), (155, 59), (151, 58), (100, 9)], 7, True, .35)
    bed = poly(curve([(76, -45), (81, -46), (151, -26.5), (159, -23), (162, -16), (163, 0),
              (162, 16), (159, 23), (151, 26.5), (81, 46), (76, 45)], 5, True, .115), 5)
    pockets = [rotate(bed, phase + TAU * j / 5) for j in range(5)]
    windows = [rotate(gap, phase + TAU * (j + .5) / 5) for j in range(5)]
    ext = oval(0, 0, 181.72, 181.72, 180)
    centre = oval(0, 0, 69.7, 69.7, 120)
    patch('Speedline • face', ext, [centre] + windows + pockets, plane, 'alloy', 6, cn=True, flip=h < 0)
    patch('Speedline • back', ext, [centre] + windows, lambda x, z: plane(x, z, -31), 'cast', 10, cn=True, flip=h > 0)
    forge.rim('Speedline • rim land', ext, plane, [(1, 0), (1.006, -.23), (1.01, -1.6), (1.011, -3.55), (.984, -12), (.979, -28), (1, -31)], 'alloy')
    for loop in windows:
        forge.rim('Speedline • window', loop, plane, [(1, 0), (.986, -.13), (.969, -.84), (.96, -1.91), (.956, -4),
             (.946, -22), (.946, -28), (.972, -30), (1, -31)], 'alloy')
    for j, loop in enumerate(pockets):
        r = phase + TAU * j / 5
        u = X * cos(r) + Z * sin(r)
        v = -X * sin(r) + Z * cos(r)
        q = p + u * 116 + ax * (dish + 10.12)
        floor = scale2(loop, .792)
        rows('Speedline • pocket bevel', [[plane(x, z, dp) for x, z in scale2(loop, k)] for k, dp in
            [(1, 0), (.988, -.096), (.969, -.42), (.89, -1.88), (.826, -2.56), (.792, -2.66)]], 'alloy', close=True)
        patch('Speedline • pocket', floor, [], lambda x, z: plane(x, z, -2.66), 'alloy', 7, cn=True, flip=h < 0)
        if j == (4 if h > 0 and rear else 0):
            # Orient the enamel tangentially, following the casting.
            u, v = (v, -u) if ((not rear and h > 0) or (rear and h < 0)) else (-v, u)
            block('Wheel maker label', q, (51.5, 19.1, 1.1), 'lemon', .48, (u, v, ax))
            badge('Wheel logotype', q + ax * .73, u, v * h, 'Ferrari', 15.39, 'black', depth=.22, font='Times New Roman Bold')
            wire('Wheel • plaque border', [q + ax * .75 + u * a + v * b for a, b in rr(0, 0, 48, 16.14, 1.5)], .47, 'black', True, 0)
            rod('Wheel • type bar', q + ax * .94 - u * 19 + v * 5.42 * h, q + ax * .94 + u * 17.8 + v * 5.42 * h, .46, 'black', 10)
    turn('Speedline • hub bowl', p, ax, [(dish - 19, 69.7), (dish + 12.5, 69.7), (dish + 12.5, 69.3), (dish + 12, 68),
         (dish + 10, 66), (dish + .5, 57), (dish - 1, 54), (dish - 1, 43), (dish + 2, 41), (dish + 2, 36),
         (dish - 22, 33)], 'alloy', 144, True)
    circle('Polished shoulder', dish + .4, 53, .83, 'wheel satin')
    for j in range(24):
        q = radial(TAU * (j + .5) / 24, 196, dish + 7)
        ring('Rim washer', q, ax, 6, 1.34, 'wheel satin', 24, 6)
        turn('Split rim bolt', q, ax, [(0, 5.6), (2.8, 5.52), (3.91, 5.11), (4.38, 4), (4.48, 2.3)], 'polish', 20)
        cyl('Bolt centre', q + ax * 4.56, ax, 2.31, .54, 'steel', 0, 6, sm=False)
    q = radial(phase - .008, 212, dish + 6)
    cyl('Valve', q + ax * 10, ax, 4, 25, 'black', .6, 12)
    cyl('Valve cap', q + ax * 21, ax, 5, 10, 'chrome', .8, 16)
    q = p + ax * dish
    cyl('Centrelock flange', q + ax * 4, ax, 44, 11, 'steel', 1, 64)
    turn('Centrelock • hexagon', q, ax, [(7, 39), (11, 42), (31, 42), (36, 38), (36, 31), (32, 30), (6, 30)], 'polish', 6, True, sm=False, phase=pi / 6)
    turn('Hollow axle', q, ax, [(22, 32), (46, 32), (49, 30), (49, 25), (45, 24), (29, 24)], 'iron', 72, True)
    for j in range(5):
        circle('Lock threads', 36 + j * 1.28, 32.3, .67, 'iron')
    cyl('Centrelock bore', q + ax * 30, ax, 24.5, 1, 'dark')
    circle('Centrelock flange • rolled lip', 47, 27, 1.865, 'iron')
    for code in (pi * .5, pi * 1.5):
        wire('Witness mark', [radial(a, 29.5, dish + 48.96) for a in lin(code - .125, code + .125, 12)], 1.126, 'green')
    theta = radians((2. if rear else -144.) if h > 0 else (101. if rear else 54.))
    U = X * cos(theta) + Z * sin(theta)
    W = Z * cos(theta) - X * sin(theta)
    rod('Lock pin', q + ax * 43 - W * 32, q + ax * 43 + W * 32, 2.2, 'polish', 12)
    wire('R-clip', [q + ax * 44 + x * U + z * W for x, z in curve([(-10, 30), (-8, 44), (-6, 53), (3, 58), (12, 55), (16, 48), (12, 36), (10, 30)], 5)], 1.9, 'iron')
    set_root()
