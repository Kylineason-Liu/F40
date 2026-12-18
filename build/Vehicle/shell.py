"""F40 coachwork. All coordinates in design mm. Station zero is the splitter."""
from forge import *


def outline(data): return pchip(*data)


# D04 side elevation: adjust for the projection of near and far edges.
width = outline([(0, 783), (2, 794), (10, 811), (40, 836), (125, 869), (320, 912), (660, 947), (1050, 958), (1310, 955), (1495, 942), (1660, 899), (1970, 897), (2370, 906), (2690, 930), (3160, 976), (3480, 985), (3700, 982), (3960, 956), (4220, 925), (4320, 904), (4350, 891), (4358, 873)])
aft_belt = outline([(0, 313), (140, 333), (700, 398), (1048, 417), (1470, 435), (2550, 452), (3520, 463), (4260, 470), (4358, 470)])
rocker = outline([(0, 100), (330, 102), (685, 97), (1410, 105), (1580, 111), (2300, 120), (2730, 127), (3090, 108), (3850, 159), (3915, 170), (3977, 177), (4100, 202), (4265, 237), (4358, 248)])
aft_shoulder = outline([(0, 352), (24, 366), (146, 425), (325, 498), (546, 590), (790, 659), (1060, 715), (1290, 744), (1450, 740), (1620, 731), (1840, 735), (2080, 741), (2460, 764), (2850, 792), (3210, 805), (3480, 817), (3690, 826), (3890, 841), (4100, 851), (4358, 839)])
spine = outline([(0, 346), (18, 358), (144, 410), (248, 448), (327, 486), (557, 594), (800, 684), (972, 737), (1150, 788), (1480, 768), (1730, 769), (2220, 783), (2720, 810), (3140, 834), (3680, 845), (3970, 839), (4190, 843), (4336, 850), (4358, 839)])
radius = outline([(0, 15), (120, 26), (460, 42), (850, 44), (1100, 44), (1400, 50), (1690, 43), (2300, 39), (2670, 39), (2970, 63), (3330, 63), (3520, 58), (3750, 58), (3940, 60), (4150, 56), (4358, 37)])
# C² longitudinal splines. The independent variable is the physical
# distance from the leading edge of a section, not the mesh row index.


def fair_knots(*control):
    x, z = np.asarray(control).T
    n = len(x)
    dx = np.diff(x)
    m = np.eye(n)
    a = np.zeros(n)
    for i in range(1, n - 1):
        h, k = dx[i - 1], dx[i]
        m[i, i - 1:i + 2] = (h, 2 * (h + k), k)
        a[i] = 6 * ((z[i + 1] - z[i]) / k - (z[i] - z[i - 1]) / h)
    k = np.linalg.solve(m, a)
    coeff = list(zip(map(float, z), map(float, np.diff(z) / dx - dx * (2 * k[:-1] + k[1:]) / 6), map(float, k / 2), map(float, np.diff(k) / (6 * dx))))
    x = x.tolist()
    def eval_section(u):
        i = min(n - 2, max(0, bisect_right(x, u) - 1))
        t = u - x[i]
        a, b, c, d = coeff[i]
        return a + t * (b + t * (c + t * d))
    return eval_section


def ramp(a, b, t):
    t = clamp((t - a) / (b - a))
    return t * t * t * (10 + t * (-15 + 6 * t))


def leading(y):
    v = y * .001
    return 34 + 155 * v * v + 502 * v**8


def station(s, y):
    if s < 890:
        t = s / 890.
        return s + leading(y) * (1 - t)**3 * (1 + 1.94 * t + 1.65 * t * t)
    v = abs(y) * .001
    return s - 88 * v**6 * max(0, 1 - (4358 - s) / 500)**2 - 9.69 * fade(4020, 4358, s)


centre_curve = fair_knots((0, 347), (296, 492), (580, 619), (755, 689), (926, 751),
                      (1045, 781), (1148, 791), (1321, 780), (1537, 768), (1700, 770))
brow_curve = fair_knots((0, 349), (264, 511), (554, 636.5), (762, 701.5), (965, 745),
                     (1110, 760), (1234, 760), (1405, 744), (1552, 738), (1716, 739))


def belt(s):
    if s >= 900:
        return aft_belt(s)
    # Carry a uniformly rising stripe along the actual side profile. Nominal
    # sections contract near the wheel and used to turn the stripe back down.
    dx = max(0., station(s, width(s) - .78) - 199.21)
    lead = 84.
    rise = dx - lead * .5 if dx >= lead else dx * dx / (2 * lead)
    return lerp(313 + .176 * rise, aft_belt(s), ramp(718, 900, s))


def brow(s, y):
    # The lamp and its lid are cut into a common curved sheet.
    x = station(s, y)
    setback = leading(y)
    run = x - setback
    u = run + (setback - 84) * .81 * (1 - exp(-run / 195.))
    taper = ((y - 535) / 365)**3
    return brow_curve(u) - taper * (12.5 * ramp(110, 760, run) + 2.3 * ramp(0, 415, run))


def shoulder(s):
    if s > 1420:
        return aft_shoulder(s)
    e = width(s) - 11 - radius(s)
    a = brow(s, e)
    if a - radius(s) < 372:
        for _ in range(4):
            a = brow(s, e - 7 * fade(372, 94, a - radius(s)))
    if s <= 916:
        return a
    return lerp(a, aft_shoulder(s), ramp(916, 1420, s))


def recess(s):
    return fade(1501, 1550, s) * fade(2720, 2370, s)


def doorout(s, z):
    # The front fender overhangs the door within the cooling exit.
    return 18 * recess(s) * fade(710, 472, z) * fade(147, 290, z) + 14 * fade(1520, 1580, s) * fade(3030, 2630, s) * fade(170, 228, z)


def sideY(s, z):
    low = fade(172, 99, z) * 29 * fade(1180, 1450, s) * fade(3330, 3140, s)
    under = fade(372, 94, z) * (7 + 17 * fade(3450, 4090, s))
    high = fade(belt(s), shoulder(s) - radius(s), z) * (11 + 17 * fade(1430, 1700, s) * fade(3100, 2670, s))
    flare = 6.282 * fade(2650, 3120, s) * fade(4240, 3912, s)
    tuck = fade(2870, 3475, s) * fade(490, 801, z) * (33 + 11 * fade(3750, 4090, s))
    outer = width(s) + flare - low - under - high - doorout(s, z) - tuck
    if s <= 1492 or s >= 2080:
        return outer
    # The front clamshell overhangs the door. The aft-facing vent opens
    # across the width of the car, with a recessed leading edge to the door.
    depth = ramp(199, 227, z) * ramp(686, 675, z)
    # Relax the whole door into the exit. A short depression at the top
    # creates an unintended return in the reflected strip on the door.
    u = (s - 1501) / 623
    shoulder_line = 890.5 - 0.000435 * (z - 395)**2
    tangent = 865.0 - 9.6 * fade(437, 676, z) - 3.5 * fade(280, 218, z)
    inner = tangent + (shoulder_line - tangent) * (1 - u)**2
    at = 13 * ramp(397, 231, z)
    wrap = ramp(1492.5 + at, 1501 + at, s) * ramp(2080, 1770, s)
    return lerp(outer, inner, wrap * depth)


def edgeY(s): return sideY(s, shoulder(s) - radius(s)) - radius(s)
def edgeZ(s): return shoulder(s) - radius(s)


def side(s, z, h=1, d=0):
    y = sideY(s, z)
    return (station(s, y), h * (y + d), z)


from functools import lru_cache


@lru_cache(maxsize=4096)
def roll_slope(s):
    y = edgeY(s)
    return (hood(s, y + .025) - hood(s, y - .025)) / .05


def corn(s, t, h=1, d=0):
    r = radius(s)
    y = edgeY(s) + (r + d) * cos(t)
    z = edgeZ(s) + (r + d) * sin(t)
    if s < 1420:
        z += (r + d) * roll_slope(s) * cos(t) * sin(t)**2
    return station(s, y), h * y, z



# Compact C2 displacement in the lamp surround, in design millimetres.
# Zero outside this patch, including its first and second derivatives.
# The same field drives the lens, the moving panel and the fixed body.
_LIGHT_NET = (
    (-0.43650, -0.61523, -0.80603, -1.01215, -1.24526, -1.43884, -1.52239, -1.45921, -1.34589, -1.26234, -1.20817, -0.99221, -0.68278, -0.35868, -0.12827),
    (-0.87517, -1.62144, -2.37906, -3.04407, -3.59529, -3.97010, -4.11270, -3.99045, -3.62138, -3.14121, -2.48101, -1.72740, -0.99421, -0.49731, -0.15744),
    (-0.77263, -1.41325, -2.14730, -2.83771, -3.43145, -3.85371, -4.05944, -4.02353, -3.74014, -3.20773, -2.50712, -1.71089, -0.96024, -0.43674, -0.15411),
    (-0.42710, -0.80177, -1.23681, -1.66646, -2.06288, -2.37729, -2.57493, -2.63253, -2.54084, -2.30514, -1.93371, -1.46290, -0.95003, -0.46398, -0.12577),
    (-0.25503, -0.47017, -0.73581, -1.00166, -1.24779, -1.44379, -1.57142, -1.62166, -1.59279, -1.48656, -1.30880, -1.06500, -0.77024, -0.46180, -0.18400),
    (-0.14349, -0.26696, -0.42184, -0.58147, -0.73143, -0.84940, -0.92172, -0.94307, -0.91586, -0.84632, -0.74203, -0.61059, -0.45810, -0.29165, -0.13038),
    (-0.06067, -0.11101, -0.18021, -0.25307, -0.32324, -0.37906, -0.41240, -0.41943, -0.40019, -0.35938, -0.30282, -0.23762, -0.17073, -0.10722, -0.05162),
    (-0.02319, -0.04332, -0.06330, -0.08356, -0.10319, -0.11925, -0.12858, -0.12879, -0.11974, -0.10233, -0.07986, -0.05556, -0.03296, -0.01485, -0.00393),
)


def _cardinal(t):
    # Four nonzero basis values of a uniform cubic B-spline.
    j = int(t)
    r = t - j
    values = ((1. - r)**3, 4. - 6.*r*r + 3.*r**3, 1. + 3.*r + 3.*r*r - 3.*r**3, r**3)
    return tuple((j-3+i, c/6.) for i,c in enumerate(values))


def lamp_section(s, y):
    if s <= 17. or s >= 1095. or y <= 502.:
        return 0.
    # Keep the field inside the top panel. The outside roll is unchanged.
    limit = 755. + 39. * (1. - exp(-s/16.)) + 93. * (1. - exp(-s/248.))
    if y >= limit:
        return 0.
    v = (y - 502.) / (limit - 502.)
    u_values = _cardinal((s - 17.) / 98.)
    v_values = _cardinal(18. * v * (.625 + .375 * v**3))
    return sum(w * sum(z * _LIGHT_NET[i][j] for j,z in v_values if 0 <= j < 15)
               for i,w in u_values if 0 <= i < 8)


def foredeck(s, v):
    center = centre_curve(station(s, v) - leading(v))
    if v < 477:
        return center
    outside = brow(s, v)
    return lerp(center, outside, ramp(477, 546, v)) + lamp_section(s, v)


def hood(s, y):
    v = abs(y)
    if s <= 916:
        return foredeck(s, v)
    e = edgeY(s)
    b = spine(s)
    mid = lerp(b, aft_shoulder(s), smooth(v / e)) + sin(pi * clamp(v / e))**2 * 5
    if s >= 1420:
        return mid
    return lerp(foredeck(s, v), mid, ramp(916, 1420, s))


def top(s, y, d=0): return (station(s, y), y, hood(s, y) + d)
def cap(s, y, h=1, d=0): return top(s, y * h, d)


def sectionW(s):
    if s < 1490:
        return 715 - 18 * ((1490 - s) / 400)**2
    return 715 - 7 * fade(1490, 2080, s) + 12 * fade(2150, 3165, s)


def screenBase(v):
    return 1076 + 414 * (1 - sqrt(max(.000001, 1 - (v / 715)**2)))


def front_base(u):
    # Rounded, wrapped corners at the lower windshield.
    return 1076 + 414 * (1 - cos(u * pi * .5)), 715 * sin(u * pi * .5)


def back_base(t):
    return 3165 + 888 * sin(pi * .5 * t), 720 * cos(pi * .5 * t)


def cabin():
    return [front_base(t) for t in lin(0, 1, 144)] + [(s, sectionW(s)) for s in lin(1490, 3165, 150)[1:-1]] + [back_base(t) for t in lin(0, 1, 242)]


def nacapath(s, y, l, w, flipped=False):
    a = -1 if flipped else 1
    return poly([(s + a * l * t, y + w * v) for t, v in curve([(0, -.036), (.24, -.093), (.5, -.207), (.79, -.435), (.94, -.493), (.993, -.478), (1, -.417), (1, .417), (.99, .478), (.94, .493), (.79, .435), (.50, .207), (.24, .093), (0, .036)], 5, True, .29)], 7)


def scooped(tag, path, fn, depth, tfun, offset=0):
    # Conforming recess with rolled edges, tapering throat and an open return.
    def at(a, b, t):
        # Keep the gradient of the curved throat right to its trimmed edge.
        d = max(0., tfun(a, b))
        reach=.75+depth*(d**1.95)
        if tag=='Door • upper inlet':
            # Rising gradient through the last 100 mm of the floor.
            v=max(0.,(min(d,.995)-.865)/.122)
            reach+=23.8*v**3.2
        if tag=='Door • brake duct':
            v=max(0.,(min(d,1.)-.805)/.177)
            reach+=10.4*v**2.85
        return fn(a, b, offset - reach * t)
    a = [at(*p, 0) for p in path]
    b = [at(*p, 1) for p in path]
    if tag.startswith('Door') or tag.startswith('Intercooler'):
        # Round the first and last few millimetres of the channel. Opposite
        # edges approach the mouth at the same rate on both body sides.
        arr=np.asarray(path)
        grad=np.roll(arr,-1,axis=0)-np.roll(arr,1,axis=0)
        inner=grad[:,::-1]*[1.,-1.]
        inner/=np.maximum(np.linalg.norm(inner,axis=1)[:,None],1.e-6)
        if np.mean(np.sum((arr-arr.mean(0))*inner,axis=1))>0:inner*=-1
        # At return corners bound the bead by the local osculating
        # circle. Smooth the direction and taper over adjacent stations,
        # keeping equal vertices on the two neighbouring panel boundaries.
        ds=np.roll(arr,-1,axis=0)-arr
        dist=np.maximum(.0001,np.linalg.norm(ds,axis=1))
        tangent=ds/dist[:,None]
        bend=np.linalg.norm(tangent-np.roll(tangent,1,axis=0),axis=1)
        rad=np.minimum(dist,np.roll(dist,1))/np.maximum(bend,.00001)
        smoothing=np.clip(.145*rad,.021,1.0)
        for offset_i in (1,2,3,4,5):
            for k in (-offset_i,offset_i):
                smoothing=np.minimum(smoothing,np.roll(smoothing,k)+.125*offset_i)
        inner=inner*smoothing[:,None]
        def band(t):
            section=[]
            for (x,z),(rx,rz) in zip(arr,inner):
                d=clamp(tfun(x,z))
                bow=ramp(.15,.65,d)*(1.15*sin(pi*t)+.605*sin(2*pi*t))
                section.append(at(x+rx*bow,z+rz*bow,t))
            return section
        rows(tag + ' • side walls',[a]+[band(t) for t in (.009,.03,.086,.22,.49,.73,.88,.969)]+[b],'red return',close=True)
    else:
        rows(tag + ' • side walls', [a, b], 'red return', close=True)
    # Cut the ramp short of the outer edge so the last section genuinely
    # opens into the collector when viewed square-on as well as obliquely.
    limit = {'Door • upper inlet': .987, 'Door • brake duct': .981,
           'Bonnet NACA': .934, 'Intercooler NACA': .977}[tag]
    def split(before):
        u = []
        for p, q in zip(path, path[1:] + path[:1]):
            d = tfun(*p) - limit
            e = tfun(*q) - limit
            if (d <= 0) == before:
                u.append(p)
            if d * e < 0:
                u.append(tuple(lerp(v, w, d / (d - e)) for v, w in zip(p, q)))
        return u
    # Both sides of the throat have to follow the concavity of the body.
    # A single edge across a long cut leaves a straight chord on a curved floor.
    def lip_points(before):
        seq = split(before)
        result = []
        for v, w in zip(seq, seq[1:] + seq[:1]):
            if abs(tfun(*v) - limit) < 1e-6 and abs(tfun(*w) - limit) < 1e-6:
                result.extend(poly([v, w], 5, False)[:-1])
            else:
                result.append(v)
        return result
    run = lip_points(True)
    exit_loop = lip_points(False)
    patch(tag + ' • inclined floor', run, [], lambda x, y: at(x, y, 1), 'red', step=5.6 if tag.startswith('Door') else 8, cn=True)
    field = scale2(exit_loop, (.91, .925))
    rows(tag + ' • inner turn', [[at(*p, 1) for p in exit_loop], [at(*p, 1.058) for p in exit_loop],
        [at(*p, 1.176 if tag.startswith('Door') else 1.24) for p in field]], 'shade', close=True)
    patch(tag + ' • collector', field, [], lambda x, y: at(x, y, 1.176 if tag.startswith('Door') else 1.24), 'dark', step=6, cn=True)
    if tag == 'Door • brake duct':
        wire(tag + ' • return bead', [at(*p, 1.015) for p in exit_loop], 1.27, 'red return', True)
    wire(tag + ' • edge', a, 1.06, 'red', True)
    # The first portion of a door return is painted. The dark collector
    # starts well below the lip, with a deeper return on the upper ram inlet.
    if tag.startswith('Door'):
        for z0,z1,mat in ([(.016,.182,'red'),(.182,.575,'red return'),(.575,.99,'shade')]
                           if 'upper' in tag else [(.015,.118,'red'),(.118,.371,'red return'),(.371,.99,'shade')]):
            arr=np.asarray(path)
            indices=np.flatnonzero([tfun(x,y)>=limit-.003 for x,y in path])
            # All door outlines start upstream, making this a single arc.
            assert len(indices)>1 and np.max(np.diff(indices))==1
            pts=arr[indices]
            def face(x,y,t):
                d=1.44+1.67*sin(pi*min(t,.9))
                return at(x-d*clamp(tfun(x,y)),y,t)
            rows(tag+' • throat',[[face(x,y,t) for x,y in pts] for t in lin(z0,z1,7)],mat)
        return
    for cutoff, material in [(max(.915, limit - .021), 'red return'), (max(.956, limit + .002), 'dark')]:
        lines = []
        line = []
        for j in range(len(path)):
            p = path[j]
            if tfun(*p) >= cutoff:
                line.append(p)
            elif line:
                lines.append(line)
                line = []
        if line:
            lines.append(line)
        for line in lines:
            if len(line) > 1:
                def throat(p, t):
                    u, v = p
                    m = 1.8 if material == 'dark' else .7
                    return at(u - m * clamp(tfun(u, v)), v, t)
                strip(tag + ' • throat', [throat(p, .034 if material == 'dark' else .01) for p in line], [throat(p, .995) for p in line], material)


def lampoutline():
    import headlamp_doors as doors
    # Keep the lens nose and side radii. Only the edge facing the pop-up
    # door follows its new leading curve, leaving a continuous painted bar.
    raw = curve([(15, 554), (16, 724), (24, 755), (44, 779), (98, 798), (188, 817),
                 (237, 825), (306, 554), (301, 542), (244, 541), (36, 541)], 5, True, .17)
    def back(v):
        b = (v - 541) / 289
        x, _ = doors.plan(0., doors.W * b)
        return (doors.station_at(x - lerp(39.7, 34.6, b) - 1.65 * b * (1.-b) * (2.*b - 1.) * 4., v), v)
    def turn(p, corner, q):
        return [tuple(a * (1-t)**2 + 2 * t * (1-t) * b + t*t*c
                      for a,b,c in zip(p,corner,q)) for t in lin(0.,1.,9)[:-1]]
    path = raw[:26]
    edge = back(830.)
    start = (edge[0]-8.3, 828.1)
    path.extend(turn(start, edge, back(824.2)))
    path.extend(back(y) for y in lin(824.2, 548., 58)[:-1])
    path.extend(turn(back(548.), back(541.), (299., 541.)))
    return poly(path + [(299.,541.)] + raw[45:], 8)


def ductrear(h):
    # Inner lip right beside the engine glass.
    return nacapath(3158, 791, 580, 193)


def top_skin(h):
    boundary = poly([(0, 0), (0, edgeY(0))], 10, False)[:-1]
    S = sorted(set(lin(0, 4358, 440) + lin(4310, 4358, 31) + lin(0, 31, 20) + [1, 2, 4, 7, 10, 15, 20, 26, 34, 50, 4322, 4340, 4350, 4356]))
    boundary += [(s, edgeY(s)) for s in S]
    boundary += [(4358., v) for v in lin(edgeY(4358), 0., 152)[1:]]
    boundary += [(s, 0.) for s in lin(4358., 4314., 31)[1:]]
    boundary += [(s, 0.) for s in lin(4314., 4053., 38)[1:-1]]
    boundary += cabin()[::-1]
    boundary += poly([(1076, 0), (0, 0)], 10, False)[1:-1]
    import headlamp_doors as doors
    lamp = lampoutline()
    recess_lip = doors.cut()
    naca = nacapath(590, 273, 220, 109)
    tail = ductrear(h)
    # Air exits beneath the aerofoil, three transverse slots per side.
    slots = []
    for s, xmin, xmax in [(4005, 423, 674), (4120, 250, 686), (4247, 39, 692)]:
        slit = rr(s, (xmin + xmax) / 2, 53, xmax - xmin, 6, 5)
        slots.append(poly([(r - 27 * (y / 678.)**2, y) for r, y in slit], 9))
    holes = [lamp, recess_lip, naca, tail] + slots
    fn = lambda x, y, d=0: cap(x, y, h, d)
    # Resolve the two longitudinal shoulders in a regular metric band.
    # Coarse, tilted triangles can turn the interpolated ridge back and
    # forth even though every one of their vertices lies on the surface.
    extra = [(u, v) for u in np.arange(1.84, 1359., 4.32)
             for v in np.arange(464.34, 555., 2.24)]
    extra += [(u, v) for u in np.arange(1019.48, 1326., 5.12)
              for v in np.arange(6.35, 465., 6.32)]
    extra += [(s, edgeY(s) - a) for s in range(12, 863, 7) for a in (3, 7, 11, 16, 21, 26, 31, 36, 44, 55)]
    # Narrow final roll at the back edge below the wing.
    extra += [(x, v) for x in np.arange(4325.5, 4358., 1.6)
              for v in np.arange(2.3, 832., 4.24)]
    patch('Bonnet • composite shell ' + str(h), boundary, holes, fn, 'red', 13, flip=h > 0, cn=True, extra=extra, src='Cube' if h == 1 else None)
    scooped('Bonnet NACA', naca, fn, 34.8, lambda s, y: (s - 590) / 220)
    scooped('Intercooler NACA', tail, fn, 87, lambda s, y: (s - 3158) / 580)
    for slot in slots:
        rim('Deck slot • rolled lip', slot, fn, [(1, 0), ((.986, .996), -.6), ((.945, .99), -2.1), ((.899, .984), -5.7)], 'red')
        rim('Deck slot • inner flange', slot, fn, [((.899, .984), -5.7), ((.89, .978), -9.8), ((.882, .972), -18)], 'red return')
        wire('Deck slot • edge', [fn(s, y, -.41) for s, y in slot], 1.36, 'red', True)
    fixed_cover(h)
    doors.make(h)
    # Use derivatives at both boundaries. Averaging the adjacent faces
    # would otherwise leave two long, false creases under a strip light.
    angles = lin(0, pi * .5, 22)
    def rolled_normal(s, a):
        ds = V(corn(s + .12, a, h)) - V(corn(s - .12, a, h))
        da = V(corn(s, a + .003, h)) - V(corn(s, a - .003, h))
        return da.cross(ds) * h
    normals = [rolled_normal(s, a) for a in angles for s in S]
    grid('Upper flank • rolled edge', S, angles, lambda s, a: corn(s, a, h), 'red', flip=h < 0, normals=normals)
    return S


def wheelgap(i):
    centre, depth, dz, topRad, topH = [(1048, 361, 310, 351, 339), (3498, 385, 331, 377, 371)][i]
    a = centre - depth
    b = centre + depth + 23 * (1 - i)
    arr = [(a, rocker(a)), (a, 213), (a + 3, 268), (centre - topRad, dz)]
    arr += [(centre - topRad * cos(t) + (9 + 10 * (-cos(t))) * sin(t)**2 * (1 - i) + 21 * fade(1.7, pi, t) * (1 - i), dz + topH * sin(t)) for t in lin(0, pi, 112)[1:]]
    arr += [(b - 3, 265), (b, 216), (b, rocker(b))]
    return poly(arr, 7, False)


def sideholes():
    inlet = curve([(1814, 658), (2200, 679), (2520, 712), (2718, 742), (2765, 743), (2795, 726), (2802, 689), (2795, 612), (2784, 581), (2765, 573), (2700, 576), (2490, 599), (2050, 644)], 6, True, .24)
    inlet = poly(inlet, 11)
    low = poly(curve([(2516, 331), (2660, 350), (2770, 368), (2878, 402), (2954, 414), (2968, 409), (2952, 263), (2945, 260), (2877, 270), (2785, 299), (2673, 317)], 7, True, .23), 10)
    gills = [poly([(s + .056 * (z - 525), z) for s, z in rr(4064 + i * 64, 631, 42, 213, 9)], 9) for i in range(4)]
    return inlet, low, gills


def flank(h, S):
    A = wheelgap(0)
    B = wheelgap(1)
    shape = lambda s, z, d=0: side(s, z, h, d)
    upper, lower, vents = sideholes()
    bottom = poly([(0, rocker(0)), A[0]], 9, False)[:-1] + A + [(s, rocker(s)) for s in lin(A[-1][0], B[0][0], 178)[1:-1]] + B + [(s, rocker(s)) for s in lin(B[-1][0], 4358, 52)[1:]]
    # Use the same edge stations on the bumper skins, especially near
    # their tight turn into the side. Keep the long, flat sill lightweight.
    start = [(s,rocker(s)) for s in lin(0.,30.,40)[:-1]]
    end = [(s,rocker(s)) for s in lin(4310.,4358.,54)[1:]]
    bottom = start + [p for p in bottom if 30 <= p[0] <= 4310] + end
    path = bottom + [(4358.,z) for z in lin(rocker(4358),edgeZ(4358),246)[1:-1]]
    path += [(s, edgeZ(s)) for s in reversed(S)]
    path += [(0.,z) for z in lin(edgeZ(0),rocker(0),153)[1:-1]]
    # A curved, rear-facing wheelhouse opening. The return follows the
    # radius at the foot of the door, then tapers below the mirror.
    def vent_x(s, z): return s + 13 * ramp(397, 231, z)
    def vent_pt(s, z): return (vent_x(s, z), z)
    yz = [(1491, z) for z in lin(642, 245, 84)]
    yz += [(1491.5, 236), (1492.5, 230), (1493.4, 226), (1494.1, 223), (1495, 222),
           (1496.5, 222), (1498, 222), (1499.3, 223.3), (1500, 225), (1501, 228), (1501.65, 234)]
    yz += [(1501.65, z) for z in lin(240, 642, 86)]
    yz += [(1501.42, 654), (1501.1, 662), (1500.8, 668), (1500.3, 671.7),
           (1499.7, 673.3), (1499, 674.1), (1498, 674.1), (1497, 673.8), (1496, 673.2),
           (1495, 671.2), (1494.3, 668.2), (1493.7, 663.3), (1493, 656.9), (1491.6, 649.5)]
    yz = poly(yz, 1.25)
    outlet = [vent_pt(s, z) for s, z in yz]
    # The return curls across nearly 70 mm of width in only 11 mm of
    # height. Keep its isolines level right across the bevel. At both ends,
    # use a regular grid of small triangles instead of isolated anchors.
    def band(x0,x1,dx,z0,z1,dz):
        return [(x,z) for x in np.arange(x0,x1,dx) for z in np.arange(z0,z1,dz)]
    support = band(1477.8, 1749., 1.75, 672., 687., .25)
    support += band(1478., 1786., 2.25, 192., 237., .78)
    support += band(1490.4, 1503., .4, 656., 686., .38)
    support += band(1502., 1517., .45, 198., 231., .55)
    support += band(1476., 1535., 3., 643., 672., 2.)
    support += band(1746., 2040., 4.8, 669., 688., .74)
    support += band(1780., 2084., 3.68, 191.6, 233., 1.12)
    # Carry the sill radius to the rear wheel opening. Use tight stations
    # where the front and rear corners turn towards the two bumper skins.
    support += band(1350., 3142., 6.8, 104.3, 234., 3.58)
    support += band(0.27, 6.2, .51, 100.75, 338., 1.44)
    support += band(6.4, 23., 1.32, 100.75, 356., 2.36)
    support += band(23.4, 64., 3.65, 102.23, 386., 5.7)
    support += band(4318.3, 4346., 1.47, 236.3, 818., 4.45)
    support += band(4346.25, 4358., .75, 245., 810., 2.15)
    patch('Flank • flares and door', path, [upper, lower, outlet] + vents,
          shape, 'red', 11, flip=h < 0, cn=True, extra=support)
    for rimpath in [A, B]:
        face = [shape(s, z) for s, z in rimpath]
        wire('Arch lip', face, 3.2, 'red', res=2)
        rows('Arch return', [face, [shape(s, z, -10) for s, z in rimpath], [shape(s, z, -25) for s, z in rimpath]], 'red return')
        strip('Wheel house', [shape(s, z, -19) for s, z in rimpath], [(s, h * 550, z) for s, z in rimpath], 'tread')
        vs = [(s, h * 550, z) for s, z in rimpath]
        mesh('Wheel house • inboard wall', vs, [tuple(range(len(vs)))], 'dark')
    # Sill returns.
    for a, b in [(0, A[0][0]), (A[-1][0], B[0][0]), (B[-1][0], 4358)]:
        R = lin(a, b, max(40, int((b - a) / 8)))
        strip('Rocker return', [shape(s, rocker(s)) for s in R], [(station(s, 565), h * 565, rocker(s) + 6) for s in R], 'red return')
        wire('Sill roll', [shape(s, rocker(s) + 3, -2) for s in R], 4, 'red')
    scooped('Door • upper inlet', upper, shape, 137, lambda s, z: (s - 1814) / 982)
    scooped('Door • brake duct', lower, shape, 107, lambda s, z: (s - 2516) / 451)
    for i, v in enumerate(vents):
        # The rear cheek vents face aft. Each rolled opening has an
        # inclined red blade, an open trailing channel and a separate well.
        mid = 4064 + i * 64
        def air(x, z, d=0):
            return shape(mid + x + .056 * (z - 525), z, -d)
        def channel(s, z, t):
            x = s - mid - .056 * (z - 525)
            return air(x * (1 - .071 * min(1, t)), 631 + (z - 631) * (1 - .013 * min(1, t)), 3.3 * t)
        rows('Quarter gills • rolled mouth', [[channel(s, z, t) for s, z in v]
             for t in (0, .18, .56, 1, 2.5)], 'red return', close=True)
        rows('Quarter gills • inlet', [[channel(s, z, t) for s, z in v]
             for t in (2.5, 8, 15)], 'dark', close=True)
        wire('Gills • rolled edge', [shape(s, z, -.55) for s, z in v], 1.52, 'red', True)
        patch('Gills • collector', v, [], lambda s, z: channel(s, z, 15), 'dark', 5)
        grid('Gills • sloping vanes', lin(532, 730, 50), lin(0, 1, 20),
             lambda z, t: air(19.25 - t * 34.1, z, 2.43 + t * (28 + 2.7 * (1 - t))),
             'Gill • recessed Rosso', solid=1.3)
        wire('Gills • radius', [air(19.25, z, 2.54) for z in lin(532, 730, 41)], 1.31, 'red')
    # Body side break is interrupted at each wheel opening.
    def crossing(path):
        pts = []
        for (s1, z1), (s2, z2) in zip(path, path[1:]):
            x = z1 - belt(s1)
            y = z2 - belt(s2)
            if x * y < 0:
                pts.append(lerp(s1, s2, -x / (y - x)))
        return pts
    fa, fb = crossing(A)
    ra, rb = crossing(B)
    for a, b in [(0, fa + .6), (fb - .6, 1491), (1502, ra), (rb, 4358)]:
        R = lin(a, b, math.ceil((b - a) / 6))
        rows('Rub strip • flank', [[shape(s, belt(s) + z, d) for s in R] for z, d in [(-8, -1), (-8, 1), (-6, 3), (6, 3), (8, 1), (8, -1)]], 'rubber')
    # Door and clamshell splits
    # Draw the door gap along both rolled surfaces, without a straight
    # tube cutting across the short return behind the mirror.
    start = [(1502.,z) for z in lin(edgeZ(1502), 675.1, 44)]
    start += [(1501.43,674.5),(1500.6,673.67),(1499.75,673.02)]
    bottom_seam = curve([(1515.9,238),(1517.1,231.1),(1520.8,225.8),
                        (1528,221.9),(1538,219.2),(1554,217.65),
                        (1576,217.07),(1630,216.3),(1740,216),
                        (2030,217),(2260,218.4),(2348,219.1),
                        (2389,222.8),(2428,231.6),(2465,246),
                        (2497,271),(2532,310),(2565,358),
                        (2588,414),(2611,474),(2626,523),(2629,578)], 9, False, .445)
    for path in [start,bottom_seam,[(2622,728),(2622,edgeZ(2622))],
                 [(3175,edgeZ(3175)),(3215,671),(3264,618)]]:
        wire('Panel gap • door', [shape(s,z,1.1) for s,z in poly(path,3.5,False)],2.18,'seam',res=2)
    for s in (1502, 2622, 3175):
        wire('Upper shut line', [corn(s, a, h, 1) for a in lin(0, pi * .5, 18)] + [cap(s, y, h, 1) for y in lin(edgeY(s), sectionW(s), 18)[1:]], 1.78, 'seam')
    # Wrap the door split down both walls of its intake.
    inner = poly([(2629, 584), (2624, 642), (2622, 729)], 5, False)
    crease = [shape(s, z, 1. - (.65 + 137 * clamp((s - 1814) / 982)**1.95)) for s, z in inner]
    for index, (s, z) in enumerate([inner[0], inner[-1]]):
        path = [shape(s, z, 1.2 - (.65 + 137 * clamp((s - 1814) / 982)**1.95) * t) for t in lin(0, 1, 19)]
        crease = path[:-1] + crease if not index else crease + path[-2::-1]
    wire('Door • inside duct', crease, 2.09, 'seam')
    wire('Rocker • crease', [shape(s,226,1 - 4.55 * ramp(1570,1517,s))
         for s in lin(1517,3035,274)],2.14,'red return',res=2)
    # Use a returned rim and a dark channel that recedes toward the wheel.
    # The vanes sit inside the opening and never bridge across the door.
    mouth = [V(shape(s, z)) for s, z in outlet]
    def lip(q, depth, fy, fz):
        x, y, z = q
        return (x - depth, h * (911 + fy * (abs(y) - 911)), 450 + fz * (z - 450))
    rim_steps = [(0, 1, 1), (.7, .972, .995), (2.6, .954, .991)]
    rows('Front wing • rolled outlet', [[lip(q, *v) for q in mouth] for v in rim_steps],
         'red return', close=True)
    inside = [rim_steps[-1], (6, .937, .989), (20, .902, .986), (35, .867, .984)]
    rows('Front wing • exit well', [[lip(q, *v) for q in mouth] for v in inside],
         'dark', close=True)
    patch('Front wing • shadow', [(h * y, z) for x, y, z in [lip(p, *inside[-1]) for p in mouth]],
          [], lambda y, z: (1454.9, h * y, z), 'dark', 5.8)
    wire('Front wing • lip', [lip(q, .75, .99, .998) for q in mouth], 1.22, 'red', True)
    # A pressed leading radius catches a narrow light across each blade.
    for z in range(244, 666, 24):
        def vane(u, v):
            x, off = u
            y0 = sideY(vent_x(1502, z), z) + 6
            y1 = sideY(vent_x(1490, z), z) - 6
            return (vent_x(1488.1, z) - x + 7.4 * (1 - v), h * lerp(y0, y1, v), z + off + 1.1 * v)
        profile = [(14, 6), (2, -1.8), (.6, -1.3), (0, -.58), (0, .45),
                   (.7, 1.47), (2, 2.1), (14, 9.6)]
        rows('Front wing • vane', [[vane(u, v) for u in profile] for v in lin(0, 1, 9)],
             'louvre satin', close=True, cap=True, recalc=True)


def make():
    group('01 · Body   /   coachwork')
    for h in (1, -1):
        S = top_skin(h)
        flank(h, S)
    block('Cabin • floor', (2284, 0, 142), (1675, 1550, 51), 'dark', 11)

def fixed_cover(h):
    """Unchanged perspex contour. Heater tracks run between seals, not
    between equally spaced longitudinal stations of the curved body."""
    fn = lambda x,y,d=0: cap(x,y,h,d)
    lamp=lampoutline()
    # Turn the floor of each bucket back above the brake inlet.
    # The brake duct, light box and glazing occupy distinct volumes.
    def well(u, v, d):
        p = fn(u, v, d)
        return p[0] + 34 * fade(150, 228, u) * fade(-4, -56, d), p[1], max(318, lerp(p[2], clamp((p[2] - 282) / 131) * 30 + 318, fade(-73, -126, d)))
    rim('Optical housing • depth', lamp, well, [(1, -.12), (.988, -4), (.982, -18), (.968, -45), (.945, -126)], 'lens well')
    patch('Optical housing • lining', scale2(lamp, .945), [], lambda s, y: well(s, y, -126), 'lens well', 7)
    wire('Optical • bead', [well(s, y, -124) for s, y in scale2(lamp, .95)], 2.52, 'rubber', True)
    def perspex(s, y):
        bulge = max(0, 1 - ((s - 147) / 151)**2) * max(0, 1 - ((y - 681) / 149)**2)
        return fn(s, y, 1.26 + 2.53 * bulge)
    patch('Optical housing • glass', lamp, [], perspex, 'lamp glass', 5, cn=True, flip=h > 0, solid=2.86)
    wire('Optical seal', [fn(s, y, 1.0) for s, y in lamp], 3.9, 'rubber', True)
    # Clip each fine conductor at the seal. The lengthwise datum is a
    # physical station, so the lines have a common direction across the
    # glass even at the fast turn into the outside corner of the nose.
    from headlamp_doors import station_at
    def rule(y,b):
        return b+.233*(y-541)+.000168*(y-688.)**2
    for b in (139,178,217,256,295):
        ys=[]
        for (u,y),(v,t) in zip(lamp,lamp[1:]+lamp[:1]):
            delta=station(u,y)-rule(y,b)
            other=station(v,t)-rule(t,b)
            if (delta>0)!=(other>0):
                ys.append(lerp(y,t,delta/(delta-other)))
        if len(ys)!=2:
            raise ValueError('Heater track missed the lens boundary')
        pts=[]
        for y in lin(min(ys)+1.91,max(ys)-1.91,78):
            u=station_at(rule(y,b),y)
            x,t,z=perspex(u,y)
            pts.append((x,t,z-3.89))
        wire('Defroster trace',pts,.281,'etched',res=2)
