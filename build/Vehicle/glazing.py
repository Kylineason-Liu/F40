"""Wrapped windscreen, crown, side windows, louvred rear Lexan and integrated wing."""
from forge import *
from shell import cap, hood, top, front_base, back_base, sectionW, sideY, edgeZ, edgeY, shoulder, station


def rearY(r):
    if r <= 395:
        return 545 + 175 * r / 395
    return 720 * sqrt(max(0, 1 - ((r - 395) / 888)**2))


def deck(r, y, d=0):
    t = abs(y) / 545
    s = 2770 + r + (32 + 74 * t**3) * fade(395, 0, r)
    w = 720 if r < 395 else max(.01, rearY(r))
    q = min(1, abs(y) / w)
    rise = (279 * (1 - r / 1283) + 9.65 * sin(pi * clamp(r / 1283)) - 1.7 * sin(2*pi * clamp(r/1283))) * (1 - q**12.5)
    # Ease the last few millimetres of the clamshell into the painted deck.
    # The seal edge and the sheet below it share the same normal at the join.
    fade_edge = clamp((w - abs(y)) / 39.)
    base = hood(s, y)
    return station(s, y), y, base + rise * (1 - (1 - fade_edge)**2) + d


roof_bow = (sqrt(1124 - 1078) + sqrt(1124 - deck(0, 0)[2]))**2


def crown(q, v):
    a = abs(q)
    p = V(deck(0, 545 * q))
    s = 1970 + 144 * a**6
    z = 1078 - 10 * a * a - 19 * a**6
    f = v * (1 - v)
    return (lerp(s, p.x, v), q * (lerp(515, 545, v) - 6 * f),
            lerp(z, p.z, v) + f * (roof_bow + (99 - roof_bow) * a**3 - 55 * a**12))


def windshield(q, v):
    h = 1 if q >= 0 else -1
    a = abs(q)
    # Use a nonuniform lower chord so that the rake increases near the A-pillar.
    t = .93 * a + .07 * (math.asin(min(1, a)) / (pi * .5))
    u, y = front_base(t)
    s2, y2, z2 = crown(q, 0)
    # The parked wiper and the glass base sit in a recessed scuttle.
    fall = 1 - a**3.35
    z1 = hood(u, y) - 48 * fall
    u += 107 * fall
    return (lerp(u, s2, v), lerp(y * h, y2, v) + h * a * (15 * v - 11) * sin(pi * v),
            lerp(z1, z2, v) + (5 - 1.7 * a**2) * sin(pi * v))


def side_edge(s):
    # Invert each monotonic roof boundary at a common longitudinal station.
    if s < 2114:
        return windshield(1, (s - 1490) / 624)
    if s <= 2876:
        return crown(1, (s - 2114) / 762)
    r = clamp((s - 2876) / 289) * 395
    for i in range(22):
        r += (s - deck(r, rearY(r))[0]) * .941
        r = min(395, max(0, r))
    return deck(r, rearY(r))


def cheek(s, t, h, d=0):
    _, y, z = side_edge(s)
    w = sectionW(s)
    b = hood(s, w)
    return s, h * (lerp(w, y, t) + (9 * fade(1490,1549,s) * fade(3165,3106,s)) * sin(pi * t) + d), lerp(b, z, t) + d * .45


def window(h):
    def at(s, t, d=0): return cheek(s, t, h, d)
    S = sorted(set(lin(1490, 3165, 155) + [2114, 2876]))
    def trim(s):
        y, z = side_edge(s)[1:]
        height = max(20, math.hypot(sectionW(s) - y, hood(s, sectionW(s)) - z))
        a = clamp(13 / height)
        b = clamp((19 + 16 * fade(2620, 3068, s) + 84 * fade(3105, 3165, s)) / height)
        bot = min(.34, a)
        high = max(bot, 1 - b)
        return bot, high
    lo = [at(s, trim(s)[0]) for s in S]
    hi = [at(s, trim(s)[1]) for s in S]
    rows('Cabin • cant rail', [[at(s, lerp(trim(s)[1], 1, v)) for s in S] for v in lin(0, 1, 6)], 'red')
    rows('Side glass • rubber sill', [[at(s, trim(s)[0] * v) for s in S] for v in lin(0, 1, 4)], 'rubber')
    rows('Side window • safety glass', [[at(s, lerp(*trim(s), v)) for s in S] for v in lin(0, 1, 18)], 'windscreen', flip=h < 0)
    for pts in [lo, hi]:
        wire('Drip seal', pts, 6.25, 'rubber', res=2)
        wire('Glazing • edge', [(x, y - h * 4, z - 4) for x, y, z in pts], 9, 'black')
    wire('Crown • upper radius', [at(s, 1, -3.0) for s in S], 5.35, 'red', res=2)
    # Slender framed quarterlight with a fixed front pane.
    for name, bot, upper, w in [('Quarterlight rail', 1931, 2110, 12), ('Door jamb', 2624, 2691, 32)]:
        grid(name, lin(.013, .972, 21), lin(-w / 2, w / 2, 5), lambda t, u: at(lerp(bot, upper, t) + u, t, 4), 'black', solid=-6)
        if w > 20:
            wire('Door • frame split', [at(lerp(bot, upper, t) + 5, t, 8) for t in lin(.012, .972, 26)], 2, 'rubber')
            wire('Door • aperture seal', [at(lerp(bot, upper, t) - 18, t, 4.9) for t in lin(.012, .972, 26)], 3, 'rubber')
    # Recessed intake in the back corner behind the door.
    seg = lin(2850, 3139, 62)
    def fillet(s, a):
        l, u = trim(s)
        return at(s, lerp(l, u, a), 2.5)
    rows('Flying buttress • curved duct', [[fillet(s, lerp(1 - .915 * fade(2850, 3122, s), 1, t)) for s in seg] for t in lin(0, 1, 12)], 'black')
    wire('Quarter window • duct lip', [fillet(s, 1 - .915 * fade(2850, 3122, s)) for s in seg], 2.45, 'rubber')


def scuttle(q, f):
    h = 1 if q >= 0 else -1
    a = abs(q)
    s, y = front_base(.93 * a + .07 * math.asin(a) / (.5 * pi))
    start = V(top(s, h * y))
    end = V(windshield(q, 0))
    return start.lerp(end, f) - Z * 13.6 * (1 - a**3.35) * sin(pi * f)


def roofglass():
    A = lin(-1, 1, 156)
    H = lin(0, 1, 67)
    grid('Scuttle • black recess', A, lin(.0, 1, 24), scuttle, 'rubber')
    wire('Scuttle • shut line', [scuttle(q, 0) for q in A], 3.12, 'seam')
    wire('Scuttle • lower channel', [scuttle(q, .81) for q in A], 4.2, 'black')
    for sign in (-1, 1):
        for t in lin(.109, .295, 21):
            wire('Scuttle • grille', [scuttle(t * sign, v) + Z * .63 for v in lin(.25, .76, 7)], 1.98, 'dark')
    grid('Windshield • curved laminate', lin(-.91, .91, 150), H, windshield, 'windscreen')
    for a in [-1, 1]:
        grid('Windscreen • pillar reveal', lin(.907, .942, 6), H, lambda q, t: windshield(q * a, t), 'rubber')
        grid('A-pillar • painted flange', lin(.941, 1, 8), H, lambda q, t: windshield(q * a, t), 'red', solid=-9)
        wire('Glass • black border', [windshield(.928 * a, t) for t in H], 6.1, 'black')
        wire('A-pillar • seam', [windshield(.941 * a, t) for t in H], 2.2, 'rubber')
        window(a)
    for t in [0, 1]:
        b = [windshield(q, t) for q in A]
        wire('Glass • upper and lower seal', b, 7.3, 'rubber')
    grid('Roof • crown', A, H, crown, 'red', flip=True)
    wire('Roof • lip', [crown(q, .004) for q in A], 5.8, 'red')
    for h in [-1, 1]:
        wire('Roof • rear joint', [crown(q * h, .972) for q in lin(0, 1, 62)], 1.74, 'seam')
    # Shaded lower windscreen band over the cowl.
    grid('Windscreen • frit', lin(-.926, .926, 114), lin(.004, .061, 4),
         lambda u, v: V(windshield(u, v)) + V((2, 0, -1.2)), 'rubber')
    # Single wiper parked on the lower left portion of the screen.
    def wp(q, t, h):
        return V(windshield(q, t)) + V((-h * .34, 0, h))
    def blade(q):
        return .168+.034*q-.079*q*q
    cyl('Wiper • boss', wp(.424, .036, 9), Z - X * .46, 16.2, 18.9, 'black', 3)
    arm=[(.424,.036),(.395,.061),(.31,.087),(.121,.119),(-.061,.139),(-.176,.151),(-.259,.157)]
    wire('Wiper • arm', [wp(q, t, 18.9) for q,t in arm], 5.7, 'anodised')
    wire('Wiper • return', [wp(q, t-.016, 18.4) for q,t in arm[1:]], 2.33, 'iron')
    cyl('Wiper • pivot',wp(-.259,.155,19.4),Z-X*.42,8.7,6.1,'rubber',1.78)
    wire('Bosch • blade', [wp(q, blade(q), 5.37) for q in lin(-.802,.236,60)],4.82,'rubber')
    wire('Bosch • backing strip', [wp(q,blade(q),10.54) for q in lin(-.8,.234,60)],2.54,'iron')
    for q in [-.481, -.043]:
        wire('Wiper • flex', [wp(q + u, blade(q+u), 10.68 + 10.36 * (1 - (u / .216)**2)) for u in lin(-.216, .216, 28)], 2.94, 'black')
        for u in [-.216,.216]:
            cyl('Wiper • hook',wp(q+u,blade(q+u),10.4),X,3.92,9.,'anodised',1.14,16)


def engine_cover():
    # Symmetric rear cutout and the same ellipse stations as the body.
    leading = [(0.,y) for y in lin(-545.,545.,156)]
    upper = [(r,rearY(r)) for r in lin(0.,395.,132)[1:-1]]
    upper += [(s-2770.,y) for s,y in (back_base(t) for t in lin(0.,1.,242))]
    ext = leading + upper + [(r,-y) for r,y in reversed(upper[:-1])]
    def boundary(r):
        return min(rearY(r) - 20, 656)
    half = curve([(83, 0), (84, 250), (92, 369), (105, 433), (158, 489), (331, 561), (578, 601), (726, 608), (925, 545), (1044, 466), (1161, 357), (1232, 224), (1271, 0)], 6, False, .41)
    half = [(r, min(y, boundary(r))) for r, y in half]
    glass = poly(half + [(r, -y) for r, y in reversed(half[1:-1])], 10)
    slits = []
    for i, r in enumerate([250, 399, 547, 696, 845]):
        for h in [-1, 1]:
            w = [343, 349, 354, 360, 365][i]
            slits.append(poly(rr(r, h * (62 + w / 2), 92, w, 15, 7), 10))
    slits.append(poly(rr(1000, 0, 89, 437, 16, 7), 10))
    # Shared curvature samples near the return. The boundary and the
    # black seal are left intact, including the 11 openings in the Lexan.
    rings = []
    for angle in lin(0, pi * .5, 469):
        for inset in (*np.arange(.51,44.,1.54), *np.arange(46.,84.,3.6), *np.arange(86.,170.,6.9)):
            for h in ((1,) if angle >= pi / 2 - 1e-6 else (-1,1)):
                rings.append((395+(888-inset)*sin(angle),h*(720-inset)*cos(angle)))
    rings += [(r,h*y) for r in np.arange(32.,395.,3.34) for y in np.arange(555.,720.,2.65)
              for h in (-1,1) if y < rearY(r)]
    rings += [(r,h*y) for r in np.arange(317.,400.,1.15) for y in np.arange(668.,720.,1.16)
              for h in (-1,1) if y < rearY(r)]
    patch('Clamshell • engine surround', ext, [glass], deck, 'red', 6.5, cn=True, flip=True, extra=rings)
    patch('Lexan • ventilated engine hatch', glass, slits, deck, 'lexan', 10, cn=True, flip=True, extra=rings)
    wire('Lexan • seal', [deck(*p) for p in glass], 5.35, 'black', True)
    wire('Lexan • inner gasket', [deck(*p, -5) for p in glass], 6.5, 'rubber', True)
    for slit in slits:
        a, b = np.mean(slit, axis=0)
        def lip(s, y, t):
            roll = fade(a - 33, a + 29, s)
            return deck(s - 43 * t * roll, y, (10.6 * t + 3.65 * sin(t * pi)) * roll)
        rows('Lexan • louvre', [[lip(*p, t) for p in slit] for t in lin(0, 1, 10)], 'lexan', close=True)
        wire('Lexan • edge', [lip(*p, 1) for p in slit], 1.89, 'lens edge', True, res=2)
        wire('Lexan • bottom edge', [deck(*p, -1.7) for p in slit], 1.48, 'lens edge', True, res=2)
    for h in [-1, 1]:
        wire('Hatch • parting line', [deck(r, rearY(r) - 2)[:1] + (h * (rearY(r) - 2), deck(r, rearY(r) - 2)[2] + 1) for r in lin(0, 390, 60)], 1.7, 'seam')
        q = deck(23, h * 377, 3)
        block('Engine lid • hinge', q, (103, 15, 8), 'anodised', 3, (V((1, 0, -.17)), Y, V((.17, 0, 1))))


def emboss(x, z):
    """Recessed F40 emblem in the right endplate. The groove is part of the surface."""
    letters = [[(0, 0), (153, 0), (153, 7), (22, 7), (22, 27), (33, 27), (33, 22), (41, 22), (41, 45),
              (33, 45), (33, 36), (22, 36), (22, 62), (30, 62), (30, 71), (1, 71), (1, 63), (8, 63), (8, 8), (0, 8)],
             [(43, 45), (68, 11), (81, 11), (81, 44), (93, 44), (93, 53), (81, 53), (81, 62), (90, 62), (90, 71),
              (60, 71), (60, 62), (69, 62), (69, 53), (43, 53)],
             [(54, 44), (69, 44), (69, 24)],
             rr(121.5, 41, 57, 60, 16, 7), rr(121.5, 41, 36, 43, 10, 7)]
    dist = np.full(x.shape, 1000.)
    inside = np.zeros(x.shape, dtype=bool)
    for path in letters:
        for (u, v), (m, n) in zip(path, path[1:] + path[:1]):
            a = m - u
            b = n - v
            t = np.clip(((x - u) * a + (z - v) * b) / (a * a + b * b + 1e-12), 0, 1)
            dist = np.minimum(dist, (x - u - a * t)**2 + (z - v - b * t)**2)
            if abs(b) > .00001:
                inside ^= ((z > v) != (z > n))&(x < u + (z - v) * a / b)
    return np.clip(.5 + (inside * 2. - 1.) * np.sqrt(dist) * .56, 0, 1) * 1.85


def pitch(s):
    return 10.6 + .069 * min(322, 4328 - s)


def wing():
    leading = pchip((0, 3841), (.113, 3940), (.226, 4000), (.403, 4038), (.756, 4082), (.906, 4096), (.976, 4106), (1, 4119))
    outer = pchip((760, 941), (818, 906), (842, 895), (865, 885), (900, 866.7),
                    (950, 842), (1000, 818.4), (1050, 793.7), (1075, 775.7), (1090, 754), (1099, 734), (1104, 721))
    for h in (-1, 1):
        def shape(t, v):
            a = leading(t)
            b = 4356 - 7 * t - 1.8 * t**4
            s = lerp(a, b, v)
            yb = sideY(s, edgeZ(s)) - 4
            zz = lerp(shoulder(s) - 63 + 31 * fade(4141, 4275, s), 1095.7 + 5.45 * v + 2.95 * sin(v * pi), t)
            offset = (3 * (1 - v) + 66 * v**5) * fade(1061, 826, zz) + (4 - 3 * v) * fade(1050, 1097, zz)
            # Keep the near leading face broad. Taper independently of the rear view.
            flare= (10.8*(1-v)**2 - 3.4*fade(.15,.53,v)) * fade(.14,.335,t) * (1-.63*fade(.88,1.,t))
            y = lerp(yb, outer(zz) - offset + flare, fade(.02, .265, t))
            return (station(s, y), h * y, zz - pitch(s) * fade(840, 1090, zz))
        # One watertight quad shell. The u/v caps follow each curved
        # profile, instead of triangulating across a non-planar outline.
        def at(t, u, v):
            s, y, z = shape(t, u)
            return (s - 16 * v, y - h * v * (lerp(42, 21, t) + 11.0*fade(.34,.09,t)), z)
        samples = lin(0, 1, 408 if h < 0 else 71)
        layers = (lin(0, .195, 17)[:-1] + lin(.195, .651, 186)[:-1] +
                lin(.651, .914, 25)[:-1] + lin(.914, 1, 14)) if h < 0 else lin(0, 1, 89)
        arc = [0., .004, .014, .031, .056, .087, .124, .167, .21, .313, .50]
        cross = arc + [1 - v for v in arc[-2::-1]]
        n, m, k = len(samples), len(layers), len(cross)
        vs = []
        fs = []
        index = {}
        def corner(v):
            a = max(0, 1 - min(v, 1 - v) / .21)
            return 1 - sqrt(max(0, 1 - a * a))
        def surface(i, j, l):
            key = (i, j, l)
            if key not in index:
                v = cross[l]
                f = corner(v)
                u = samples[i] * (1 - .050 * f) + .025 * f
                t = layers[j] * (1 - .0155 * f)
                index[key] = len(vs)
                vs.append(at(t, u, v))
            return index[key]
        def face(ni, nj, fn):
            grid = [[fn(i, j) for i in range(ni)] for j in range(nj)]
            for j in range(nj - 1):
                lo, hi = grid[j:j + 2]
                fs.extend((lo[i], lo[i + 1], hi[i + 1], hi[i]) for i in range(ni - 1))
            return grid
        skin = face(n, m, lambda i, j: surface(i, j, 0))
        face(n, m, lambda i, j: surface(i, j, k - 1))
        for j in (0, m - 1):
            face(n, k, lambda i, l: surface(i, j, l))
        for i in (0, n - 1):
            face(m, k, lambda j, l: surface(i, j, l))
        vertices = np.array(vs)
        if h == -1:
            target = np.array(skin)
            pts = vertices[target]
            q = (pts[:, :, 2] > 890)&(pts[:, :, 2] < 968)&(pts[:, :, 0] > 4054)&(pts[:, :, 0] < 4237)
            ids = target[q]
            xx = 4224 - vertices[ids, 0]
            zz = 964 - vertices[ids, 2]
            vertices[ids, 1] += emboss(xx - .11 * zz, zz)
        mesh('Wing • endplate' + (' • F40' if h < 0 else ''), vertices.tolist(), fs,
             'red', recalc=True)
        for j in range(3):
            t = .963
            v = .24 + j * .269
            p = V(shape(t, v))
            ds = V(shape(t + .002, v)) - V(shape(t - .002, v))
            du = V(shape(t, v + .003)) - V(shape(t, v - .003))
            axis = ds.cross(du).normalized() * h
            cyl('Wing • fastener', p - axis * .21, axis, 5.21, 1.72, 'red return', .34, 28)
            ring('Wing • screw cup', p + axis * .47, axis, 3.71, .84, 'iron', 28, 6)
            cyl('Wing • screw', p + axis * .38, axis, 3.28, 1.45, 'anodised', .26, 18)
            cyl('Wing • keyway', p + axis * 1.163, axis, 1.74, .241, 'black', 0, 6, sm=False)
    # The blade closes against the sloping inner faces at every point of
    # the rolled profile. A constant-span extrusion would be short below
    # the crown and would protrude at the end of the trailing edge.
    profile = curve([(.044, 11), (.083, 4.1), (.271, 2.3), (.79, 1.9), (.936, 2.1),
                   (.965, 5.2), (.947, 15), (.856, 26), (.573, 33.4), (.283, 31.85),
                   (.109, 24.7), (.053, 17.5)], 6, True, .39)
    def root(u, d):
        z = at(1, u, 1)[2] - d
        t = 1 - d / 277
        for i in range(5):
            t += ((z - at(t, u, 1)[2]) / 265)
        s, y, _ = at(t, u, 1)
        return s, y + 3.9, z, u
    edge = [root(a, b) for a, b in profile]
    def foil(x, y, z, u, t):
        w = abs(t)
        return (lerp(4094 + 235 * u, x, w**4),
                t * (669 + (y - 669) * w**3), z + 1.5 * (1 - t * t))
    rows('Ala • transverse blade', [[foil(*q, t) for q in edge] for t in lin(-1, 1, 96)],
         'red', close=True, cap=True, recalc=True)


def make():
    group('03 · Greenhouse   /   glazing and pillars')
    roofglass()
    engine_cover()
    group('03b · Aero   /   rear wing')
    wing()
