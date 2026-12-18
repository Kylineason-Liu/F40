"""Late European left-hand-drive cockpit with a three-spoke wheel and gated five-speed."""
from forge import *
from shell import sectionW, hood
from details import prancing
import inserts,coachwork


def seat(h):
    """Continuous wraparound shell, through-slots, padding, piping and shoulder belt."""
    cy = h * 366
    pts = [(1918, 237, 209, 0, 55), (1939, 291, 221, -3, 33), (1981, 310, 227, -5, 41),
         (2029, 283, 237, -7, 85), (2098, 264, 242, -5, 139), (2173, 254, 243, -13, 169),
         (2234, 274, 242, -46, 163), (2282, 327, 240, -73, 144), (2310, 408, 232, -107, 104),
         (2343, 516, 221, -119, 58), (2385, 615, 241, -145, 20), (2412, 697, 256, -135, 8),
         (2445, 766, 221, -91, 9), (2463, 814, 174, -68, -6), (2484, 877, 149, -43, -2),
         (2509, 921, 134, -30, -2), (2532, 939, 114, -22, -9), (2558, 945, 94, -10, -7)]
    data = [pchip(*enumerate(q)) for q in zip(*pts)]
    def shape(v, t, skin=0):
        x, z, w, ds, dz = [f(t) for f in data]
        a = abs(v)
        # Continuous cushion and bolster profile, with a recessed seam.
        side = fade(.53, 1.03, a)
        roll = side**1.52
        bulge = 7.11 * (1 - v * v) - 4.43 * exp(-((a - .606) / .048)**2) + 4.6 * exp(-((a - .83) / .112)**2)
        folds = .73 * sin(93 * v + t * .33) * exp(-((a - .6) / .26)**2) * exp(-((t - 6.4) / 1.32)**2)
        for j in (2.53, 6.33, 9.71, 11.45):
            folds -= 1.56 * exp(-((t - j) / .082)**2) * fade(.73, .5, a)
        phi = pi * .50 * fade(5.41, 8.15, t)
        d = skin - bulge - folds
        return V((x + ds * roll + d * sin(phi), cy + w * v, z + dz * roll - d * cos(phi)))
    # Build both faces of the contoured racing seat. Tangent coordinates are
    # scaled to millimetres so the trim around the belts stays smooth.
    outside = poly([(-230, 0), (230, 0), (230, 17 * 42), (-230, 17 * 42)], 7.2)
    slots = [rr(k * 103, 12.37 * 42, 84, 34, 8.5, 9) for k in [-1, 1]]
    slots.append(rr(h*174.6,4.039*42,61.,9.12,3.86,9))
    def at(u, w, d=0): return shape(u / 230, w / 42, d)
    patch('Bucket • padded upholstery', outside, slots, at, 'fabric', 8.1, cn=True)
    patch('Bucket • carbon shell', outside, slots, lambda u, w: at(u, w, 34), 'clear carbon', 9, cn=True, flip=True)
    for sl in slots:
        rows('Restraint • through slot', [[at(x, z, d) for x, z in scale2(sl, k)] for k, d in
            [(1.08, .1), (1.017, -1), (1, -1.6), (.946, 1), (.922, 7), (.922, 27), (1, 34), (1.085, 34)]],
            'black', close=True)
        wire('Restraint • lip', [at(x, z, -.55) for x, z in sl], 2.1, 'binding', True)
    # The folded front cushion turns under the thigh roll.
    U = lin(-1, 1, 68)
    T = lin(0, 17, 143)
    for j in (0, 17):
        rows('Bucket • wrapped edge', [[shape(v, j, d) for v in U] for d in (0, 7, 21, 34)], 'fabric')
        wire('Bucket • lip', [shape(v, j, 12.2) for v in U], 12.8, 'fabric', res=3)
    for k in [-1, 1]:
        rows('Bucket • rolled bolster', [[shape(k * a, t, d) for t in T] for a, d in
             [(1, 0), (1.018, 4), (1.025, 11), (1.016, 19), (1.006, 24), (1, 34)]], 'fabric')
        wire('Bolster • outer welt', [shape(k, t, 5) for t in T], 6.5, 'fabric', res=3)
        wire('Bucket • edge binding', [shape(k, t, 21) for t in T], 2.21, 'binding')
        wire('Bucket • cushion seam', [shape(.605 * k, t, -1.24) for t in lin(.4, 11.6, 90)], 1.18, 'binding')
        stitches = [[shape(.625 * k, t + off, -1.49) for off in (0, .038)] for t in lin(.4, 11.4, 114)]
        wire('Bucket • running stitch', stitches, .51, 'fabric thread', res=0)
        # Side closure tapers into a stiff carbon back.
        def back(t, a):
            p = shape(k, t, 33)
            q = shape(k * .997, t, 45)
            mid = fade(0, 4, t) * fade(13, 9, t)
            depth = fade(4, 8, t)
            q += V(((26 + 101 * mid) * depth, -k * 32, -(31 + 104 * mid) * (1 - depth)))
            q.z = max(179, q.z)
            return p.lerp(q, a) + V((0, 3.5 * k * sin(a * pi), 0))
        grid('Bucket • moulded shoulder', lin(0, 15, 122), lin(0, 1, 13), back, 'clear carbon', solid=-4)
        wire('Bucket • carbon rail', [back(t, .991) for t in lin(0, 14.7, 82)], 4.96, 'carbon')
        block('Seat runner', (2121, cy + k * 154, 187), (509, 28, 29), 'anodised', 6)
        for x in (1918, 2319):
            cyl('Seat mount', (x, cy + k * 178, 201), Z, 10, 17, 'steel', 1.5, 6, sm=False)
    for j in (2.53, 6.33, 9.71, 11.45):
        wire('Upholstery • bound joint', [shape(v, j, -1.69) for v in lin(-.604, .604, 71)], 1.03, 'binding')
    block('Buckle stalk', (2158, h * 157, 336), (45, 29, 124), 'black', 7, (V((.959, 0, .284)), Y, V((-.284, 0, .959))))
    block('Buckle • receiver', (2144, h * 164, 384), (52, 33, 49), 'heater duct', 6)
    block('Buckle • release', (2135, h * 167, 408), (31, 26, 9), 'signal yellow', 3)
    block('Buckle • slot', (2157, h * 163, 408), (6.2, 22, 4), 'dark', 1)
    coachwork.harness(h)
    badge('Seat • blind stamp', shape(0, 10.8, -2.35), Y, V((.33, 0, 1)), 'F40', 44, 'binding', depth=.31, italic=.128, font='Arial Black')


def door(h):
    # Exposed composite door card with a recessed pull cord.
    def panel(s, z, d=0): return s, h * (684 + d + (.026 * (z - 475))), z
    outside = poly([(1532, 230), (2430, 230), (2578, 455), (2578, 731), (1540, 706)], 25)
    hole = poly(curve([(1824, 311), (1824, 534), (1874, 563), (2420, 573), (2470, 531), (2440, 441), (2371, 316), (2326, 303), (1846, 296)], 6, True, .21), 16)
    patch('Carbon • inner door', outside, [hole], panel, 'clear carbon', 16)
    rim('Door pocket • return', hole, panel, [(1, 0), (.97, 8), (.912, 55)], 'clear carbon')
    patch('Door pocket • backing', hole, [], lambda x, y: panel(x, y, 54), 'clear carbon', 22)
    wire('Pull cable', [panel(1834, 512, 7), panel(2062, 452, 12), panel(2427, 406, 5)], 4, 'rubber')
    for i, t in enumerate([384, 577, 663]):
        wire('Door trim', [panel(x, t, -4) for x in lin(1547, 2570, 12)], 4, 'black') if i else None
    cyl('Window • crank hub', panel(1690, 518, -13), Y, 34, 22, 'anodised', 4)
    rod('Window • winder', panel(1690, 518, -36), panel(1732, 428, -37), 13, 'black')
    cyl('Window • knob', panel(1732, 428, -57), Y, 16, 47, 'rubber', 4)
    wire('Window rubber', [(s, h * (sectionW(s) - 6), hood(s, sectionW(s)) - 7) for s in lin(1505, 2673, 50)], 13, 'rubber')
    block('Door • sill', (2030, h * 722, 197), (1176, 219, 62), 'clear carbon', 16)
    for t in [1596, 2020, 2410]:
        cyl('Door rivet', panel(t, 648, -3), Y, 6.3, 7, 'chrome', .75, 18)


def gauge(c, r, values, needle, large=False, icon=''):
    # The graduations, hands and numerals are separate pieces.
    c = V(c)
    cyl('Gauge • case', c, X, r + 4, 25, 'dash', 2.55, 48)
    cyl('Dial • face', c + 12 * X, X, r, 3, 'black', 0, 64)
    ring('Dial • bezel', c + 16 * X, X, r, 3, 'steel' if large else 'anodised', 64, 7)
    ring('Dial • seal', c + 18 * X, X, r - 2, 1.35, 'black', 56, 8)
    def at(a, l, d=15): return c + V((d, -r * l * cos(a), r * l * sin(a)))
    n = (len(values) - 1) * 5
    ticks = []
    redline = []
    for j in range(n + 1):
        a = radians(207 - 234 * j / n)
        bank = redline if large and values[-1] == 100 and j >= 39 else ticks
        bank.append([at(a, .92), at(a, .797 if j%5 == 0 else .861)])
        if j%5 == 0:
            val = values[j // 5]
            badge('Instrument • scale', at(a, .682, 15.4), -Y, Z, str(val), r * (.157 if large else .216), 'white', depth=.092)
    wire('Graduations', ticks, .59 if large else .45, 'white', res=0)
    if redline:
        wire('Tachometer • redline', redline, .7, 'signal red', res=0)
    wire('Pointer', [at(radians(needle), -.1, 16.9), at(radians(needle), .86, 16.9)], 1.06, 'white')
    if icon:
        badge('Scale • key', c + X * 15.4 - Z * r * .39, -Y, Z, icon, 5.24, 'white', depth=.18)
    cyl('Gauge centre', c + 17 * X, X, 4.5, 3, 'black', .6, 20)
    if large:
        # Odometer drums, warning lenses and the small enamel motif.
        if values[-1] > 100:
            for z, w, digits in [(13, 41, '0 2 7 4 1 6'), (-15, 31, '0 1 8 7')]:
                q = c + Z * z + X * 15
                block('Dial • counter window', q, (1.2, w, 8), 'dash', .4)
                if z < 0:
                    block('Dial • tenths', q - Y * 11 + .53 * X, (.66, 7.5, 7.7), 'signal red', .2)
                badge('Totalizer', q + X * .94, -Y, Z, digits, 8, 'white', depth=.12)
        for i in [-1, 0, 1]:
            p = c + Y * 16 * i + X * 15.32 - Z * 38
            cyl('Gauge • warning', p, X, 3.5, 1, 'red return' if i == 0 else 'mesh', .43, 24)
        badge('Dial • scale key', at(-pi / 2, .398, 15.3), -Y, Z, 'VEGLIA' if values[-1] > 100 else 'x100', 5.8, 'white', depth=.18)
        badge('Gauge legend', at(-pi / 2, .496, 15.3), -Y, Z, 'km/h' if values[-1] > 100 else 'GIRO', 4, 'white', depth=.15)
        prancing('Instrument emblem', lambda y, z, d: c + V((15.28 + .243 * d, -y, z + 26)), .165, inkmat='white')
    cyl('Dial • mineral glass', c + 20 * X, X, r - 1, 1, 'clear', 0, 48)


def dash():
    inserts.setup()
    block('Dash • flocked shelf', (1458, 0, 578), (419, 1340, 178), 'alcantara', 26)
    for h in (-1, 1):
        wire('Dashboard • perimeter binding', [(1675, h * v, 638) for v in lin(12, 660, 42)], 1.5, 'hide')
    block('Facia', (1661, 0, 564), (27, 1330, 145), 'alcantara', 11)
    # Leather instrument binnacle.
    arc = curve([(-234, 0), (-221, 61), (-164, 123), (-102, 139), (104, 139), (170, 123), (218, 65), (235, 0)], 7)
    rows('Instrument • coaming', [[(x, 363 + y * t, 655 + v * t) for y, v in arc] for x, t in [(1409, .65), (1530, .97), (1638, 1), (1699, 1)]], 'alcantara', solid=-22, bevel=4)
    prism('Instrument • backplate', [(1617, 363 + y, 651 + v) for y, v in arc], X * 19, 'dash', 3)
    for dy, r, z, marks, a in [(68, 59, 722, list(range(0, 361, 40)), 202), (-68, 59, 722, list(range(0, 101, 10)), 202), (-166, 29, 696, ['0', '0.5', '1', '1.5'], 188), (166, 29, 696, [60, 90, 120], 84)]:
        gauge((1638, 363 + dy, z), r, marks, a, r > 50, ('' if r > 50 else ('bar' if dy < 0 else 'TEMP')))
    for mark, z in [('OIL', 764), ('TEMP', 693)]:
        q = V((1644, 363, z))
        cyl('Dash • warning bezel', q, X, 9, 17, 'anodised', .8, 24)
        cyl('Dash • warning light', q + 9 * X, X, 7, 3, 'red return', 1.01, 24)
        badge('Warning legend', q + 11 * X, -Y, Z, mark, 4.36, 'white', depth=.15)
    for dy in (-23, 23):
        cyl('Gauge • trip reset', (1654, 363 + dy, 679), X, 5, 36, 'rubber', 1, 28)
        ring('Trip • index', (1671, 363 + dy, 679), X, 3, 1, 'mesh', 24)
    for j, (dial, icon, angle) in enumerate([([60, 100, 140], 'TEMP', 93), ([0, 5, 10], 'OIL', 84), (['0', '1/2', '1'], 'FUEL', 73)]):
        inserts.auxiliary((1677, 100 - j * 78, 615), dial, angle, icon)
    block('Glove box • gasket', (1678, -412, 587), (15, 412, 143), 'rubber', 6)
    block('Glove box', (1687, -412, 587), (12, 399, 135), 'alcantara', 5)
    for dy in (-590, -230):
        for dz in [530, 643]:
            cyl('Dash screw', (1694, dy, dz), X, 4.76, 3, 'Dash • cap head', .88, 28)
            cyl('Dash screw • socket', (1695.47, dy, dz), X, 2.36, .31, 'Duct • cavity', .06, 6, sm=False)
    for dy in [-396, 0]:
        cyl('Dash vent', (1453, dy, 672), Z, 56, 9, 'black', 3)
        ring('Dash vent lip', (1453, dy, 677), Z, 49, 4, 'rubber')
        for x in range(-33, 34, 11):
            a = sqrt(45**2 - x**2)
            rod('Air register', (1453 + x, dy - a, 677), (1453 + x, dy + a, 677), 2.3, 'mesh', 10)
    inserts.hvac()
    for j in range(6):
        block('Rocker switch', (1678, 415 + j * 41, 543), (30, 38, 40), 'black', 3)
        block('Switch index', (1694, 415 + j * 41, 553), (2, 15, 5), 'white', .6)


def steering():
    center = V((1856, 367, 639))
    axis = V((1, 0, .415)).normalized()
    v = V((-.415, 0, 1)).normalized()
    def at(x, z, t=0): return center - Y * x + v * z + axis * t
    cyl('Steering • column', center - axis * 158, axis, 64, 280, 'rubber', 6)
    ring('Momo • wheel', center, axis, 163, 16.63, 'wheel leather', 112, 18)
    ring('Wheel • inner seam', center - axis * 3, axis, 147, 1.01, 'black')
    for a in [radians(9), radians(171), -pi / 2]:
        outline = [at(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), -5 + 7 * (x - 25) / 140) for x, y in [(25, -38), (69, -22), (136, -14), (162, -17), (162, 17), (136, 14), (69, 22), (25, 38)]]
        prism('Momo • spoke', outline, axis * 6, 'anodised', 2.13)
        ray = -Y * cos(a) + v * sin(a)
        tangent = Y * sin(a) + v * cos(a)
        rows('Momo • palm grip', [[center + ray * radius + tangent * y + axis * (z + 1.2) for y, z in rr(0, 0, w, d, rad)]
             for radius, w, d, rad in [(110, 39, 12, 5), (113, 41, 14, 6), (125, 41, 17, 7), (136, 44, 22, 9), (148, 49, 26, 11), (161, 52, 28, 13)]],
             'wheel leather', close=True, cap=True, recalc=True)
        wire('Momo • leather joint', [center + ray * 112 + tangent * y + axis * (z + 1.25) for y, z in rr(0, 0, 41, 14, 6)], .76, 'rubber', True)
    cyl('Steering boss', center + axis * 5, axis, 51, 18, 'anodised', 3)
    cyl('Horn surround', center + axis * 13, axis, 31, 8, 'black', 3)
    cyl('Horn • yellow emblem', center + axis * 18, axis, 24, 6, 'lemon', 2)
    prancing('Horn', lambda x, z, d: at(x, z, 22 + d), .68)
    ring('Horn • gloss rim', center + axis * 20, axis, 25.35, 1.76, 'enamel')
    turn('Horn • clear cover', center, axis, [(20, 23.9), (22.7, 23.6), (24, 21.2), (25.29, 15), (26, 6)], 'clear', 56)
    for a in lin(pi / 6, 2 * pi + pi / 6, 7)[:-1]:
        c = at(37.95 * cos(a), 37.95 * sin(a), 14)
        cyl('Boss • countersunk bolt', c, axis, 5.07, 3, 'iron', .47, 24)
        ring('Boss • bolt rim', c + axis * 1.5, axis, 4.92, .35, 'steel', 24, 5)
        cyl('Boss • bolt socket', c + axis * 1.63, axis, 2.54, .4, 'dark', 0, 6, sm=False)
    for k in [-1, 1]:
        p = at(185 * k, 34, -93)
        rod('Column stalk', at(0, 0, -136), p, 6, 'black')
        cyl('Column switch', p, Y, 12, 55, 'rubber', 3)


def tunnel():
    coachwork.floor_console()
    coachwork.feet()


def make():
    group('07 · Cockpit   /   tub and buckets')
    block('Toe board', (1268, 0, 421), (100, 1280, 524), 'carbon', 23)
    block('Bulkhead', (2635, 0, 444), (99, 1380, 532), 'alcantara', 20)
    block('Rear shelf', (2728, 0, 696), (271, 1362, 51), 'alcantara', 13)
    prism('Cabin rear • glass', [(2686, y, z) for y, z in [(-532, 721), (532, 721), (461, 1022), (-461, 1022)]], (4, 0, 0), 'windscreen')
    block('Cabin • dashboard lining', (1280, 0, 666), (414, 1114, 61), 'alcantara', 19)
    for h in [-1, 1]:
        seat(h)
        door(h)
        prism('B-pillar', [(2621, h * y, z) for y, z in [(609, 709), (656, 709), (518, 1023), (467, 1023)]], X * 78, 'alcantara', 12)
        rod('Rollbar', (2590, h * 562, 705), (2641, h * 458, 1010), 27, 'rubber')
        rod('B-pillar brace', (2645, h * 597, 685), (2650, h * 238, 997), 23, 'black')
    rod('Rollover hoop', (2636, -486, 1010), (2636, 486, 1010), 28, 'rubber')
    from glazing import windshield
    pivot = V(windshield(0, .893)) + V((4, 0, -9))
    cyl('Interior mirror • pad', pivot, V((.37, 0, -1)), 21, 12, 'rubber', 2.8)
    rod('Interior mirror foot', pivot, (1969, 0, 955), 8.52, 'black')
    block('Interior mirror', (1978, 0, 947), (34, 219, 67), 'black', 14)
    block('Interior mirror • glass', (1995, 0, 947), (3, 205, 54), 'mirror metal', 1.4)
    group('07b · Cockpit   /   instruments')
    dash()
    steering()
    tunnel()
    controls()
    trim()


def controls():
    # Key, enamel fob, centre cut-off and red pull tab.
    p = V((1674, 201, 543))
    cyl('Ignition • surround', p + X * 8, X, 23, 24, 'rubber', 2.6)
    cyl('Ignition • lock', p + X * 20, X, 14.36, 8, 'polish', 1.2)
    block('Ignition • slot', p + X * 24, (2.5, 4, 16), 'dark', .7)
    for a in lin(.1, 3.75, 5):
        q = p + X * 20.5 + Y * 18 * cos(a) + Z * 18 * sin(a)
        cyl('Ignition • detent', q, X, 1.45, 2, 'white', 0, 8)
    block('Key • blade', p + X * 33, (27, 3.2, 10), 'steel', 1.3)
    block('Key • grip', p + X * 47 - Z * 6, (23, 10, 23), 'rubber', 3.6)
    ring('Key • split ring', p + X * 55 - Z * 29, X + .28 * Y, 19, 1.7, 'chrome', 48)
    ring('Key • eye', p + X * 55 - Z * 51, Y, 7, 1.3, 'polish', 24)
    fob = p + X * 55 - Z * 76
    outline = curve([(-20, 16), (0, 21), (20, 16), (16, -5), (0, -21), (-16, -5)], 6, True)
    prism('Key • fob', [fob + V((0, -u, v)) for u, v in outline], X * 5, 'lemon', 1.39)
    wire('Key • leather surround', [fob + V((3, -u, v)) for u, v in outline], 2.39, 'hide', True)
    prancing('Key', lambda u, v, d: fob + V((5 + d, -u, v + 2)), .47)
    # Round E plaque, wire ring and fabric pull tab, as on the reference car.
    p = V((1681, 104, 524))
    cyl('Pull • badge', p, X, 23, 9, 'white', 1)
    ring('Pull • edge', p + X * 4, X, 21, 1.66, 'red')
    badge('Emergency cut-off', p + X * 5, -Y, Z, 'E', 28.7, 'HVAC • silk scarlet', depth=.32, font='Arial Black')
    badge('Emergency mark',p+X*4.62-Z*13.52,-Y,Z,'FIRE SYSTEMS',3.48,'black',depth=.07,font='Arial Bold')
    badge('Emergency mark',p+X*4.62+Z*12.98,-Y,Z,'Lifeline',4.27,'black',depth=.07,font='Arial Bold',italic=.211)
    block('Pull • boss', p + X * 12 - Z * 32, (36, 26, 19), 'anodised', 3)
    cyl('Pull • pin', p + X * 31 - Z * 32, X, 7, 25, 'steel', 1)
    block('Pull • handle', p + X * 44 - Z * 32, (11, 51, 11), 'red', 3)
    ring('Pull • loop', p + X * 49 - Z * 48, X, 14, 2.5, 'polish', 48)
    ring('Pull • wire', p + X * 49 - Z * 66, Y, 8, 1.82, 'chrome', 36)
    handle = p + X * 48 - Z * 135
    block('Pull • ribbon', handle, (4, 24, 139), 'fabric', 1.46)
    block('Pull • stripe', handle + 2 * X + Z * 51, (1, 14, 20), 'blue', .49)
    badge('Pull tab • stencil', handle + X * 2.31 - Z * 13, Z, Y, 'REMOVE BEFORE RACE', 9.5, 'white', depth=.18)
    for h in (-1, 1):
        # Heel mats with shallow ribbing and stitched borders.
        carpet = rr(1644, h * 374, 513, 395, 18)
        prism('Carpet • heel pad', [(x, y, 169) for x, y in carpet], Z * 9, 'carpet', 3.32)
        wire('Carpet • piping', [(x, y, 177) for x, y in carpet], 2.9, 'mesh', True)
        wire('Carpet • ribbing', [[(x, h * 374 + y, 178.1) for y in (-153, 153)]
                for x in range(1420, 1576, 6)], 1.28, 'rubber', res=0)
        prancing('Carpet', lambda u, v, d: (1722 - v, h * 374 - u, 178.8 + d), 1.92, inkmat='fabric')
    for k in (-1, 1):
        # Leather join and grip stitching on the steering rim.
        c = V((1856, 367, 639))
        v = V((-.415, 0, 1)).normalized()
        axis = V((1, 0, .415)).normalized()
        def mark(t): return c + v * 149 * sin(t) + Y * 149 * cos(t) * k + 7 * axis
        wire('Momo • thread', [[mark(t), mark(t + .027)] for t in lin(-1.46, 1.46, 61)], .47, 'anodised', res=0)


def trim():
    for h in (-1, 1):
        shape = [(1300, 594, 168), (1511, 616, 168), (1784, 633, 168), (1780, 645, 309),
               (1590, 641, 377), (1571, 642, 480), (1300, 624, 495)]
        prism('Toe board • side', [(x, y * h, z) for x, y, z in shape], Y * h * 27, 'clear carbon', 6)
        wire('Toe board • bond line', [(x, y * h, z) for x, y, z in [(1320, 614, 355), (1560, 626, 344),
              (1616, 628, 286), (1781, 633, 245)]], 2.88, 'green')
        block('Floor • anti-scuff strip', (1786, 584 * h, 179), (518, 19, 6), 'carbon', 2.5)
        block('Sill • binding', (2038, 646 * h, 233), (1152, 47, 22), 'clear carbon', 8)
    for i,t in enumerate(('', 'fog','washer','heater','beams','')):
        c = V((1695, 415 + i * 41, 543))
        block('Switch • bezel', c - X * 3, (8, 37, 45), 'anodised', 1.72)
        block('Switch • lever', c + 2.6 * X, (7, 28, 34), 'dash', 2.13, (X, Y, Z - X * .10))
        if t:
            def mark(points,closed=False):
                pts=[c+V((6.36-.1*(v+5.),-u,5.+v))for u,v in points]
                wire('Switch • silk screen',pts,.497,'Dial warm white',closed)
            if t in ('fog','beams'):
                mark([(0.,4.6),(4.,4.1),(6.,2.1),(6.4,-.68),(4.2,-3.75),(.1,-4.6)],True)
                for z in [-2.8,.0,2.8]:mark([(-1.6,z),(-6.3,z-(.0 if t=='beams' else 1.4))])
                if t=='fog':mark([(-4.2,-5.3),(-3.3,-1.),(-4.4,1.3),(-3.21,4.68)])
            if t=='washer':
                mark([(-7.1,3.4),(-3,4.4),(2,4.6),(7.1,3.4),(4.6,-2.5),(-4.6,-2.5)],True)
                mark([(1.,-3.9),(-3.1,2.5)])
                mark([(-5.2,-1.1),(-.2,3.3)])
            if t=='heater':
                mark([(-6.4,-3.),(6.4,-3.),(5.53,3.12),(-5.53,3.12)],True)
                for u in (-3.4,.0,3.4):
                    mark([(u+.41*cos(t),t)for t in lin(-4.8,4.,11)])
    cyl('Hazard switch', (1692, 352, 548), X, 15, 19, 'black', 3.75)
    cyl('Hazard • red lens', (1702,352,548),X,11.4,3.,'ruby',1.26,42)
    wire('Hazard triangle', [(1703.64, 352 + u, 548 + v) for u, v in [(0, 8), (7, -5), (-7, -5)]], .901, 'white', True)
    ring('Vent • rim', (1453, -396, 676), Z, 51, 3, 'heater duct')
    # Perimeter seal and black sun band as seen from inside.
    from glazing import windshield
    grid('Glass • shaded top edge', lin(-.916, .916, 86), lin(.964, .998, 4),
         lambda q, t: V(windshield(q, t)) + V((1.23, 0, -2.97)), 'black')
    wire('Windscreen • header welt', [V(windshield(q, .989)) + V((4, 0, -9))
            for q in lin(-.915, .915, 99)], 6.1, 'rubber')
