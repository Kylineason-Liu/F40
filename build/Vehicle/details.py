"""Optical assemblies, rear-view mirrors, enamel badges, flush fittings and fasteners."""
from forge import *
from shell import cap, side, station, hood, edgeY, edgeZ, sideY, corn
from ends import rear


def headlights(h):
    import fixed_optics as fo
    fo.build(h, False)
    fo.build(h, True)
    c = V(side(618, 471, h))
    ax = Y * h
    cyl('Repeater • mounting pad', c + ax * 1.7, ax, 14.3, 5, 'black', 1)
    cyl('Repeater • ferrule', c + ax * 4.5, ax, 12.8, 3, 'chrome', 1)
    ball('Repeater • amber dome', c + ax * 9, (11.9, 8.1, 12), 'indicator')
    ring('Repeater • flute', c + ax * 13, ax, 9.2, 1.5, 'amber', 36)
    cyl('Repeater • fixing', c + ax * 17, ax, 2.6, 1.65, 'polish', .48, 16)


def mirror(h):
    # A continuous cast shell and stalk. A 4 x 4 opening in the lower
    # inboard shoulder of the housing turns directly into the neck.
    dx=43. if h>0 else 7.
    f0,f1 = corn(1641,.653,h,6),corn(1641-dx,.653,h,6)
    dy,dz=(f1[1]-f0[1])*h,f1[2]-f0[2]
    def foot(t, scale, d):
        return corn(1641 - dx + 29.8 * scale * cos(t), .653 + .37 * scale * sin(t), h, d)
    H = lin(0, TAU, 64)[:-1]
    rows('Mirror • plinth', [[foot(t, k, d) for t in H]
         for k, d in [(1, -1.2), (1, .9), (.978, 3.4), (.941, 5.1), (.914, 5.8)]],
         'rubber', close=True, cap=True, recalc=True)

    outline = [(-86, 1), (-86, -21), (-82, -37), (-69, -42), (-33, -42),
             (11, -41), (49, -38), (72, -36), (84, -29), (86, -17),
             (85, 1), (83, 19), (76, 32), (64, 39), (48, 44),
             (17, 45), (-23, 43), (-55, 40), (-73, 35), (-81, 25)]
    # The two sightlines differ for a left-hand-drive car. Mirror set
    # angles and reach are inferred from the two visible case outlines.
    def mp(y, z, t, a, b):
        side = 1 if h > 0 else 0
        x=1691+(.604+.021*side)*t+(.325-.044*side)*a*y+.049*z*b
        w=944.4+20.2*side+(.965+.045*side)*a*y+.174*t
        alt=782.8+1.036*b*z+.026*a*y
        # Affine case section, with a narrow shoulder for the stalk.
        # The glass seat is cut with the same mapping as the case.
        k=(.74 if h>0 else .39)
        Xs=x-dx + k*.033*(x-1660) - 10.5*fade(855,989,w)
        Ys=w+k*((w-1030)*.042-(6 if h<0 else 0))
        Zs=alt+k*((alt-782)*.05-2.)
        return fit(Xs,Ys,Zs)
    def fit(s,y,z):
        if h>0:return (s,y,z)
        # Different glass rake on the far side. Apply a single monotonic
        # correction to the housing, the reflective pane and the seal.
        u=fade(850,914,y)
        t=fade(730,760,z)
        dy=-12.8*fade(851,976,y)+u*(s-1600)*.033
        ds=(y-872)*.039*fade(852,883,y)+(z-760)*.043*u+u*(-20.24+.005*(s-1600))
        dz=(-.075-t*.037*(y-965))*fade(728,757,z)
        return s+ds,-(y+dy),z+dz
    sec = [(-135, .126, .121), (-132, .351, .338), (-123, .591, .567), (-108, .747, .745),
         (-96, .85, .85), (-78, .937, .937), (-54, .981, .984), (-34, 1, 1),
         (-15, 1, 1), (-6, .982, .981), (-1, .959, .946), (1, .927, .911),
         (1, .885, .882), (-.7, .875, .878), (-4, .872, .87), (-11, .857, .851)]
    n = len(outline)
    vs = [mp(y, z, *u) for u in sec for y, z in outline]
    faces = [tuple(reversed(range(n)))]
    for i in range(len(sec) - 1):
        for j in range(n):
            if 4 <= i < 8 and j < 4:
                continue
            a = i * n + j
            b = i * n + (j + 1)%n
            faces.append((a, b, b + n, a + n))
    prev = [i * n for i in range(4, 8)] + [8 * n + j for j in range(4)] + [i * n + 4 for i in range(8, 4, -1)] + [4 * n + j for j in range(4, 0, -1)]
    angles = [.75 * pi - j * TAU / 16 for j in range(16)]
    def joint(s, w, z, rx, rz, theta):
        row=[]
        for a in angles:
            x=s + .88*rx*cos(a) + .067 * rz*sin(a)
            u=sin(a)
            q0=corn(x,.653,h,9.)
            q1=corn(x-dx,.653,h,9.)
            dw=(q1[1]-q0[1])*h
            row.append((x-dx, h*(w+dw- .94*rz*u*sin(theta)),z+q1[2]-q0[2]+.94*rz*u*cos(theta)))
        return row
    sections = [joint(1627 + 3 * h, 871 + 7 * h, 736, 21, 18, .92), joint(1630 + 2 * h, 867 + 4 * h, 730, 21, 16, .92),
              joint(1635, 863, 725, 23, 15.5, .87)]
    sections.extend([[foot(t, scale, d) for t in angles] for scale, d in [(.889, 12), (.939, 8), (.964, 6.1), (.956, 4.32)]])
    for row in sections:
        q = list(range(len(vs), len(vs) + 16))
        vs.extend(row)
        faces.extend((prev[j], prev[(j + 1)%16], q[(j + 1)%16], q[j]) for j in range(16))
        prev = q
    faces.append(tuple(prev))
    used = sorted({v for f in faces for v in f})
    remap = {v: j for j, v in enumerate(used)}
    housing = mesh('Mirror • shell', [vs[i] for i in used], [tuple(remap[j] for j in f) for f in faces],
                 'red', recalc=True)
    sub = housing.modifiers.new('Cast shoulder fillet', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    # The reflector has its own black return and a shallow convex figure.
    smoothed = [tuple((V(outline[i - 1]) + V(p) * 4 + V(outline[(i + 1)%n])) / 6) for i, p in enumerate(outline)]
    path = curve(smoothed, 5, True, .46)
    wire('Mirror • seal', [mp(u, v, -4, .84, .844) for u, v in path], 3.04, 'black', True, res=2)
    patch('Mirror • glass', path, [], lambda y, z: mp(y, z, -4.4 - .00046 * y * y - .00036 * z * z, .843, .849), 'mirror metal', step=3.5, cn=True)
    wire('Mirror • return lip', [mp(u, v, -8, .856, .862) for u, v in path], 2.44, 'rubber', True, res=1)


def prancing(label, f, scale=1, inkmat='black'):
    # A small enamel silhouette built from separate contours and fine strokes.
    def pt(x, z, d=0): return f(x * scale, z * scale, d)
    def ink(points):
        poly3 = [pt(a, b, 1.06) for a, b in points]
        mesh(label + ' • enamel', poly3, [tuple(range(len(poly3)))], inkmat, sm=False)
    ink([(-16, 21), (-10, 25), (-8, 30), (-7, 27), (-4, 31), (-4, 28), (1, 27), (6, 19), (5, 11), (9, 5), (16, 0), (17, -5), (14, -9), (8, -7), (1, -5), (-5, 1), (-7, 8), (-4, 14), (-4, 20), (-10, 18), (-15, 17)])
    ink([(-5, 8), (-15, 14), (-20, 13), (-23, 4), (-22, -1), (-19, -4), (-19, 1), (-20, 3), (-18, 10), (-9, 3), (-2, 1)])
    ink([(-5, 6), (-16, 10), (-17, 6), (-11, -2), (-8, -2), (-9, 1), (-13, 4), (-5, 1)])
    ink([(11, -1), (17, -3), (13, -11), (7, -13), (6, -20), (0, -26), (-4, -25), (-1, -22), (3, -19), (2, -10), (8, -8)])
    ink([(6, -3), (8, -10), (2, -13), (-3, -12), (-10, -15), (-14, -13), (-11, -11), (-8, -12), (-3, -9), (2, -8), (1, 0)])
    for off in [-1, 1, 3]:
        wire(label + ' • tail', [pt(x + off, z, 1.12) for x, z in curve([(12, -3), (20, 3), (20, 15), (17, 22), (19, 25)], 5)], .88 * scale, inkmat)
    for k in range(7):
        wire(label + ' • mane', [pt(x, z, 1.18) for x, z in [(1 + min(k, 4), 26 - 2.25 * k), (5 + min(k, 5), 24 - 2.32 * k)]], .67 * scale, inkmat)
    ball(label + ' • eye', pt(-8, 23, 1.28), (.78 * scale,) * 3, 'white', n=10)


def arms(h):
    def pt(u, v, d=0):
        s = 1414 + h * u
        z = 658 + v
        if z > edgeZ(s):
            from shell import radius
            r = radius(s)
            y = edgeY(s) + sqrt(max(0, r * r - (z - edgeZ(s))**2))
            return station(s, y), h * (y + 2 + d), z
        return side(s, z, h, 2 + d)
    path = curve([(0, 46), (26, 43), (41, 39), (38, 1), (28, -20), (0, -47), (-28, -20), (-38, 1), (-41, 39), (-26, 43)], 6, True)
    patch('Scuderia Ferrari • enamel', path, [], pt, 'lemon', 4, cn=True)
    wire('Cloisonné • surround', [pt(u, v, .48) for u, v in path], 1.81, 'black', True)
    wire('Cloisonné • rim', [pt(u * 1.026, v * 1.026, .14) for u, v in path], .85, 'chrome', True)
    for k, mat in enumerate(('green', 'white', 'red')):
        wire('Tricolore', [pt(u, 39 - abs(u) * .16 - k * 2.67, 1.58) for u in lin(-38, 38, 20)], 1.46, mat)
    prancing('Shield', pt, .94)
    for a, letter in [(-8, 'S'), (9, 'F')]:
        badge('Shield • letters', pt(a, -24, 1.59), h * X, Z, letter, 12.7, 'black', depth=.43, italic=.20, font='Times New Roman Bold')
    p = V(side(1439, 497, h, 2))
    ax = h * Y
    block('Fender latch', p, (24, 7, 113), 'black', 3, (X, Y, V((-.064, 0, 1))))
    cyl('Fender latch • cam', p - 7 * Z + 5 * ax, ax, 9, 5, 'titanium', 1.5, 24)
    block('Fender latch • slot', p - 7 * Z + 8 * ax, (2, 1, 10), 'dark', .35)
    p = V(rear(873 * h, 519, -7.8))
    block('Rear clamshell • catch', p, (13, 24, 114), 'rubber', 2.54, (V((1, .275 * h, 0)), V((-.275 * h, 1, 0)), Z))
    cyl('Rear clamshell • cam', p + 6.8 * X, V((1, .275 * h, 0)), 8.6, 3, 'polish', .8)
    # Stamped Pininfarina plate and door release on the shoulder.
    def pf(a, b, d=0): return side(3052 + a, 496 + b, h, 2.1 + d)
    patch('Coachbuilder • plaque', rr(0, 0, 137, 24, 2), [], pf, 'alloy', 6, cn=True)
    badge('Pininfarina', pf(0, 0, 4.2), X * h, Z, 'pininfarina', 20, 'black', depth=.45, italic=.32, font='Times New Roman Bold')
    qp = V(cap(2456, 785, h, 2.15))
    ax = V((-.076, .126 * h, 1)).normalized()
    # Recessed flush pull with a separate thumb recess.
    fore=V((1,0,.076)).normalized();sideways=ax.cross(fore).normalized()
    block('Release • recess', qp, (101, 35, 4), 'shade', 2.6, (fore, sideways, ax))
    wire('Release • turned rim',[qp+fore*a+sideways*b+ax*.8 for a,b in rr(0,0,102,36,5.2)],1.39,'red',True,2)
    block('Release • lever', qp + ax * 2.1 - fore * 12, (74.4, 30, 3), 'red', 1.19, (fore, sideways, ax))
    cyl('Door lock', qp + ax * 4 + 5 * fore, ax, 9.2, 3.7, 'polish', .6, 24)
    block('Door lock slot', qp + ax * 6 + 5 * fore, (2, 12, 1), 'black', .25)
    loop = oval(2999, 800, 76, 74, 96)
    patch('Tank • flush filler', loop, [], lambda s, y: cap(s, y, h, 1.35), 'red', 6, flip=h > 0, cn=True)
    wire('Filler • gap', [cap(s, y, h, 1.2) for s, y in loop], 2.35, 'seam', True)
    cyl('Tank • key', cap(3060, 800, h, 2.3), Z, 6.5, 3, 'black', .8, 20)


def front_badge():
    def loc(u, v, d=0): return cap(81 + v, u, 1, 1.5 + d)
    for k, col in enumerate(('chrome', 'black', 'lemon')):
        patch('Bonnet badge • ' + col, rr(0, 0, 35 - 2 * k, 50 - 2 * k, 2), [], lambda u, v: loc(u, v, .6 * k), col, 4, cn=True)
    for k, mat in enumerate(('green', 'white', 'red')):
        wire('Bonnet • flag', [loc(u, 19 - 2 * k, 2) for u in (-14, 14)], .99, mat)
    prancing('Bonnet', lambda u, v, d: loc(u, v, 1.52 + d), .48)
    badge('Crest • lettering', loc(0, -17, 2.7), Y, V((1, 0, .616)), 'Ferrari', 6, 'black', depth=.18, font='Times New Roman Bold')


def make():
    from materials import shader
    import fixed_optics
    fixed_optics.finishes()
    shader('green', (.007, .157, .028), .1, .27)
    group('05 · Lighting   /   Carello optics')
    for h in [-1, 1]:
        headlights(h)
    group('06 · Hardware   /   enamel and mirrors')
    front_badge()
    for h in [-1, 1]:
        mirror(h)
        arms(h)
