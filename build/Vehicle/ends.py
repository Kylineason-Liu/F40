"""Trimmed bumper skins with inset screens, air inlets, signal lenses and exhaust collectors."""
from forge import *
from shell import top, cap, sideY, side, edgeZ, edgeY, corn, hood, rocker, width, belt, station, outline
import intake
import carello

def front(y, z, d=0):
    return station(0, y) + intake.face_offset(y, z) * fade(hood(0, y), hood(0, y) - 12, z) + d, y, z


def rear(y, z, d=0):
    return station(4358, y) - fade(500, 247, z) * 12 * fade(855, 730, abs(y)) - d, y, z


def lower(y):
    return 248 + 84 * fade(127, 194, abs(y)) * fade(650, 575, abs(y)) - 6 * fade(112, 138, abs(y)) * fade(179, 143, abs(y))


def end_outline(s):
    fn = lower if s else lambda y: 100
    z = rocker(s)
    w = sideY(s, z)
    l = edgeY(s)
    path = [(y, fn(y)) for y in lin(-w, w, 216 if s else 1264)[:-1]]
    def tip():
        return [(sideY(s, t), t) for t in lin(z, edgeZ(s), 246 if s else 153)[:-1]] + [corn(s, a)[1:] for a in lin(0, pi * .5, 22)[:-1]]
    path += tip() + [(y, hood(s, y)) for y in lin(l, -l, 196)] + [(-y, v) for y, v in reversed(tip())]
    return path[:-1]


def rub(s, fn):
    z = belt(s)
    y = sideY(s, z)
    if s==0:
        def at(t,k,d):
            zz=z+k
            w=sideY(0,zz)
            a=abs(t)
            q=fade(.957,1,a)
            return fn(t*w,zz,d*(1-q))[0],t*(w-d*q),zz
        rows('Bumper • perimeter insert',[[at(t,k,d) for t in lin(-1,1,352)]
              for k,d in [(-8,1),(-8,-1),(-6,-3),(6,-3),(8,-1),(8,1)]],'rubber')
        return
    rows('Bumper • perimeter insert', [[fn(t, z + k, d) for t in lin(-y - 1, y + 1, 181)] for k, d in [(-8, 1), (-8, -1), (-6, -3), (6, -3), (8, -1), (8, 1)]], 'rubber')
    wire('Bumper • rolled corner', [fn(v, hood(s, v) - 2, .6) for v in lin(-edgeY(s), edgeY(s), 163)], 2.9, 'red')


def diamond(name, fn, y, z, w, h, step, r):
    ln = []
    for k in [-1, 1]:
        for a in np.arange(-w / 2 - h * .8, w * .5 + h * .8, step):
            start = max(-w * .5, a - h * .8)
            end = min(w * .5, a + h * .8)
            if end > start + .5:
                ln.append([fn(y + t, z + k * (t - a) / 1.6) for t in lin(start, end, max(1, round((end - start) / 50)))])
    return wire(name, ln, r, 'Black nickel • rear expanded mesh', res=1)


def symmetrical(half):
    return half + [(-x, z) for x, z in reversed(half[1:-1])]


def nose():
    main = symmetrical([(0, 290), (372, 290), (446, 290), (473, 284), (482, 267), (472, 220), (436, 182), (382, 165), (308, 161), (0, 161)])
    main = poly(curve(main, 6, True, .37), 10)
    hole = intake.side_ring(0)[0]
    ports = [main, hole, [(-u, z) for u, z in hole]]
    # Follow the lip under the central opening into both brake ducts.
    support = [(y,z) for y in np.arange(-781.,782.,6.72)
               for z in (*np.arange(111.25,165.,2.48),*np.arange(330.5,350.,2.18))]
    support += [(h*y,z) for y in np.arange(674.55,781.,2.5)
                for z in np.arange(109.64,345.,4.84) for h in (-1,1)]
    support += [(y,z) for y in np.arange(-770.,771.,3.73)
                for z in (146.4,148.2,149.9,151.6,153.,154.4,156.1,158.2)]
    support += [(h*y,z) for y in np.arange(475.3,675.,3.27)
                for z in np.arange(110.86,331.,3.68) for h in (-1,1)]
    # In front coordinates (y,z) the unflipped triangulation faces the
    # camera. The skirt and all three radiused mouths share outward normals.
    # Tight roll above the carbon splitter. Small cells in both directions
    # prevent long Delaunay diagonals from cutting through the highlight.
    support += [(y,z) for y in np.arange(-777.,777.1,1.4)
                for z in (100.56,101.12,101.73,102.35,103.04,103.78,104.58,
                          105.45,106.41,107.52,108.88,110.61,112.53,114.73)]
    patch('Nose • moulding', end_outline(0), ports, front, 'red',9,cn=True,flip=False,extra=support)
    rub(0, front)
    intake.install(main, front)
    for h in (1, -1):
        ctr = V(front(347 * h, 238, 86))
        cyl('Auxiliary • bucket', ctr, -X, 27, 22, 'black', 3)
        ring('Auxiliary • retaining rim', ctr - 12 * X, X, 27, 1.8, 'Intake • throat')
        cyl('Auxiliary • reflector', ctr - 13 * X, X, 25, 3, 'black', 1)
        ball('Auxiliary • ribbed lens', ctr - 14 * X, (5, 24, 24), 'Intake • throat')
        cyl('Auxiliary • bulb', ctr - 18 * X, X, 6, 3, 'Intake • expanded mesh', 1)
    # Thin black splitter turns back underneath the corners.
    edge = sideY(0, 100)
    path = [(station(0, u) - 29.5 * fade(edge, 650, abs(u)), u, 93) for u in lin(-edge, edge, 164)]
    tips = [.5, 1, 2, 4, 8, 14, 24, 39, 56, 77, 104, 138, 165, 214, 280, 350, 460, 590, 685]
    for s in tips:
        y = sideY(s, rocker(s)) - 3 * fade(0, 30, s)
        path.append((station(s, y), y, 93 + 3 * fade(0, 81, s)))
    path.extend([(685, 560, 96), (685, -560, 96)])
    path.extend([(x, -y, z) for x, y, z in reversed(path[165:-2])])
    prism('Splitter • carbon', path, (0, 0, 8), 'carbon', 1.92)
    wire('Splitter • edge', [(x, y, z + 2) for x, y, z in path[:165]], 4.5, 'black')
    cyl('Tow eye cover', front(-375, 114, -1), -X, 7, 4, 'rubber', 1)


def back():
    carello.lens_finishes()
    grille = poly(curve(symmetrical([(0, 783), (629, 781), (781, 780), (831, 761), (850, 716), (862, 554), (847, 512), (779, 510), (0, 510)]), 7, True, .34), 10)
    outlet = poly(rr(0, 319, 302, 109, 50), 8)
    patch('Coda • rear fascia', end_outline(4358), [grille, outlet], rear, 'red', 8, cn=True)
    rub(4358, rear)
    rows('Grille • rolled valance', [[rear(u, v, d) for u, v in scale2(grille, k, (0, 656))] for k, d in [(1, 0), ((.998, .984), .4), ((.995, .96), 2), ((.992, .94), 4), ((.99, .926), 9), ((.988, .916), 15)]], 'red', close=True)
    rows('Grille • gasket', [[rear(u, v, d) for u, v in scale2(grille, k, (0, 656))] for k, d in [((.99, .927), 9), ((.984, .89), 13), ((.98, .87), 31)]], 'rubber', close=True)
    diamond('Engine grille • expanded metal', lambda u, v: rear(u, v, 24), 0, 650, 1678, 269, 15.48, 1.116)
    # Perforated clamshell. Leave the upper part open so daylight reaches
    # the transverse frame at the back of the V8 as it does in the photograph.
    opening=rr(0,708.5,486.,126.,18.7,12)
    patch('Grille • cavity', grille, [opening], lambda u, v: rear(u, v, 188), 'dark', 18)
    # Folded dark returns inside the recess. The lower skin stops the
    # painted inner wheel housing showing through the expanded mesh
    # at a grazing angle. The framed upper aperture is left open.
    rows('Grille • shadow lining',
         [[rear(u, v, depth) for u,v in scale2(grille, scale, (0,656))]
          for depth,scale in [(30.9,(.979,.869)),(33.,(.979,.872)),
                              (38.,(.977,.875)),(61.,(.967,.876)),
                              (171.,(.959,.906)),(186.,(.957,.914)),
                              (188.,(.957,.914))]],
         'dark',close=True,solid=-1.19)
    # Central pressed heat shield. Coordinates behind the grille are inferred
    # from its straight and quarter views. The hot side remains in shadow.
    for h in (-1,1):
        pts=[(4223,h*242,656),(4224,h*200,695),(4225,h*182,746),(4221,h*174,772)]
        wire('Screen • arched bracket',curve(pts,7),10.43,'Satin • rear heat shield',res=2)
        wire('Screen • support',curve([(4217,264*h,763),(4213,h*175,752),(4214,h*148,718),(4218,h*142,689)],8),9.71,'Nickel • screen fasteners',res=2)
        block('Screen • brace pad',(4233,152*h,706),(19,44,29),'anodised',3)
        cyl('Screen • carrier pin',(4244,152*h,706),X,6.79,5,'Nickel • screen fasteners',.68,20)
        cyl('Screen • pin socket',(4247,152*h,706),X,3.17,2,'black',.29,6)
        block('Screen • heat blanket seam',(4233,230*h,751),(23.,41.,30.),'Satin • rear heat shield',5.)
    # Broad bands catch only the sky or the edge of a studio softbox.
    for offset in (0.,1.):
        tube_height=742+offset*21.4
        rod('Screen • cap tube',(4167+offset*24,-219,tube_height),(4167+offset*24,219,tube_height),9.66,'Nickel • screen fasteners',28)
    block('Screen • heat shield flange',(4221,0,724),(39.,209.,8.),'Satin • rear heat shield',2.3)
    # Recess the bright inner band to keep a narrow reflected edge on the tube.
    block('Screen • recessed header',(4198.,0.,721.),(17.2,338.,83.),'Pressed rear carrier',10.)
    for j in range(-12,13):
        block('Screen • crimp seam',(4208.,j*12.6,709.),(6.,1.44,50.),'iron',.64)
    for h in (-1,1):
        cyl('Screen • ferrule',(4252,h*123,724),X,8.62,4.9,'Nickel • screen fasteners',1.,16)
        rod('Screen • pressing',(4230.,h*163,745.),(4232.,h*207,769.),7.84,'Nickel • screen fasteners')
    wire('Screen • clutch line',curve([(4226,-64,678),(4256,-41,691),(4258.,-8,711),(4261.,24,697),(4262.,48,685),(4261.,91,686)],9),4.7,'steel',res=2)
    wire('Screen • binder',curve([(4212,121,737),(4241,112,705),(4244,101,686),(4251,64,660)],8),5.7,'Satin • rear heat shield',res=1)
    for h in [-1, 1]:
        # Visible through the perforated panel, separate from the light buckets.
        rod('Rear support', (4244, 391 * h, 542), (4251, 445 * h, 759), 16, 'anodised')
        rod('Frame • behind screen', (4248, 186 * h, 739), (4248, 416 * h, 568), 10, 'iron')
    block('Screen • crossbrace', (4251, 0, 624), (31, 954, 34), 'Pressed rear carrier', 6)
    block('Screen • service panel', (4281, 0, 616), (29, 548, 122), 'Pressed rear carrier', 8)
    # Rolled shoulder of the Euro mounting plate. The forward side is
    # a shallow press, as seen through the woven screen in oblique views.
    profiles=[(4295,567,135,27),(4302,565,135,26),(4307,558,132,25),
              (4310,547,124,22),(4311,537,109,22),(4311.32,478,92,20)]
    rows('Screen • number plate mount',[[(s,y,z) for y,z in rr(0.,612.5,w,h,r,9)]for s,w,h,r in profiles],
         'Black nickel • grille backplates',close=True,cap=True,recalc=True)
    
    for y in [-127,127]:
        v=V(rear(y,788,1.1))
        block('Rear seal • latch',v,(12,104,6),'rubber',1.6)
        for off in [-41,41]:
            cyl('Rear seal • pin',v+Y*off+X*6,X,1.95,1.39,'steel',.29,14)
    for z in [563,662]:
        block('Screen • mount rebate',(4311.6,0,z),(2.8,442,3.2),'black',.65)
    for y in (-203,203):
        block('Screen • mount brace',(4304,y,637),(8,9,109),'iron',1.9)
    q=rr(0,613.,568,136.,29.,8)
    wire('Screen • raised edge',[(4297.4,y,z) for y,z in q],2.63,'iron',True)
    for h in (-1,1):
        block('Screen • side shielding',(4239,350*h,657),(49.,134.,207.),'Pressed rear carrier',19.)
        rod('Screen • return strut',(4270,272*h,661),(4217,232*h,763),8.3,'Pressed rear carrier')
    for y in [-187, 187]:
        for z in [587, 646]:
            cyl('Plate mount rivet', (4312, y, z), X, 5.2, 4, 'steel', .8, 16)
    # Exposed fasteners on the Euro tail screen.
    for u in (-716, -465, -195, 195, 465, 716):
        for z in (528, 772):
            q = V(rear(u, z, 17))
            cyl('Screen • button', q, X, 3.6, 7, 'anodised', .8, 18)
            cyl('Screen • slot', q + 4 * X, X, 1.63, 1, 'black', .22, 6, sm=False)
    for t in (543, 769):
        rod('Grille • cross strap', (4259, -355, t), (4259, 355, t), 7, 'steel')
    wire('Engine grille • inner lip', [rear(y, z, 13) for y, z in scale2(grille, (.982, .89), (0, 656))], 3.7, 'mesh', True)
    for h in [-1, 1]:
        carello.paired_support(h,rear)
        for amber in (False, True):
            y = h * (731 if amber else 549)
            q = V(rear(y, 653.4, 18))
            # Visible nested Fresnel rings and separate reflector lens.
            turn('Carello • surround', q, X, [(-64, 81), (-11, 89), (11, 88), (16, 85), (19, 78), (17, 75), (9, 71), (7, 4)], 'black', 96)
            ring('Carello • gasket', q + X * 17, X, 76, 4, 'rubber')
            cyl('Signal reflector', q + X * 13, X, 72, 8, 'indicator' if amber else 'tail', 2)
            for j in range(12):
                ring('Fresnel prism', q + X * (17.5 - .23 * j), X, 30 + j * 3.54, 1.45, 'indicator' if amber else 'tail', 80, 5)
            cyl('Signal centre', q + X * 18.3, X, 30.4, 6, 'bulb' if amber else 'tail', 1)
            ring('Signal index', q + X * 20, X, 31, 1.76, 'amber' if amber else 'red return')
            ring('Carello • retaining rim', q + X * 20, X, 72.6, 1.17, 'iron', 96)
            ring('Carello • bevel', q + X * 24.5, X, 68.4, .87, 'amber' if amber else 'signal red', 96)
            carello.round_optic(q,amber)
            turn('Indicator • orange' if amber else 'Stop • red', q, X,
                 [(16, 72), (20, 71), (23, 67), (26, 55), (27, 38), (27.8, 33), (26, 31), (19, 31), (17, 44)],
                 'tangerine' if amber else 'ruby', 96, True)
        carello.fog(h,rear)
    # Continuously moulded undertray. Each channel turns down through the
    # valance and meets the floor, without a separate projecting fin.
    end_z = outline([(0, 185), (112, 185), (139, 181), (167, 151), (196, 146), (250, 147),
                  (267, 177), (339, 188), (422, 194), (526, 194), (562, 186), (604, 164), (650, 172), (864, 173)])
    def sculpt(y, t):
        u = abs(y)
        v = clamp(t / 402)
        start = lower(y)
        depth = lerp(399, 191, fade(568, 663, u))
        return (rear(y, start)[0] - v * depth, y, lerp(start, end_z(u), v**.649) - 2.53 * sin(pi * v))
    steps = [0, 1, 2, 4, 8, 13, 19, 29, 46] + lin(67, 402, 27)
    bound = sideY(4358, 254)
    for h in (-1, 1):
        for a, b, finish in [(0, 633, 'red'), (633, bound, 'air guide')]:
            rows('Diffuser • radiused returns', [[sculpt(h * y, q) for y in lin(a, b, max(30, round((b - a) / 3)))] for q in steps], finish, flip=h > 0, solid=2.8)
        for j,q in enumerate((42,112,187)):
            # Three pairs of tapered slots roll into the channel, one per side.
            def vane(y,t):
                a=clamp((y-648)/195)
                end=.32+.68*fade(0,.063,a)*fade(1.,.94,a)
                off=39*(t-.5)*end
                return V(sculpt(h*y,q+off))+V((1.,0.,-3.27-3.53*end*sin(pi*t)))
            grid('Diffuser • side cooling vane',lin(648,843,72),lin(0,1,8),
                 vane,'tread',solid=.82)
            wire('Diffuser • intake lip',[vane(y,0.) for y in lin(648.,843.,54)],.93,'iron',res=1)
        wire('Diffuser • lateral joint', [sculpt(633 * h, q) for q in steps], 2.1, 'rubber')
        strip('Undertray • outer fence', [sculpt(bound * h, q) for q in steps],
              [(sculpt(bound * h, q)[0], bound * h, 258) for q in steps], 'red return')
    B = lin(-637, 637, 111)
    strip('Diffuser • inner shelf', [(3840, y, 145) for y in B], [sculpt(y, 402) for y in B], 'carbon')
    rim('Exhaust • surround', outlet, rear, [(1, 0), (.987, -1), (.963, 2), (.952, 8), (.936, 33)], 'anodised')
    wire('ANSA • surround',[rear(y,z,-1.56) for y,z in outlet],2.29,'ANSA • brushed bronze',True,res=2)
    patch('Exhaust • cavity', outlet, [], lambda y, z: rear(y, z, 63), 'dark', 18)
    for i in (-1, 0, 1):
        ctr = V((4346, 82 * i, 320))
        lens = [(0, 1), (-4, 1), (-128, .95), (-128, .89), (-4, .936), (0, .941)]
        path = rr(0, 0, 94, 54, 26.71, 11) if i else oval(0, 0, 26.8, 26.8, 64)
        rows('ANSA • oval pipe' if i else 'Wastegate • round pipe', [[ctr + V((a, y * b, z * b)) for y, z in path] for a, b in lens], 'iron', close=True, cycle=True)
        wire('ANSA • rim', [ctr + V((0, y, z)) for y, z in path], 1.73, 'ANSA • brushed bronze', True, res=2)
        wire('ANSA • turned edge', [ctr + V((-2.45, y*1.014, z*1.014)) for y,z in path], 1.10, 'iron', True, res=2)
        prism('Exhaust • bore', [ctr + V((-46, y * .93, z * .93)) for y, z in path], X * 3, 'dark')
    tail_badge()


def tail_badge():
    # Raised individual cast letters. One continuous top bar from F to i.
    def shape(x, pts):
        prism('Ferrari • cast badge', [(4348.42, 101 - (x + u) * 1.14, 795 + v) for u, v in pts], X * 3.7, 'polish', .38)
    shape(0, [(0, 0), (16, 0), (16, 3), (12, 3), (12, 14), (20, 14), (20, 11), (24, 11), (24, 21), (20, 21), (20, 18), (12, 18), (12, 27), (177, 27), (177, 31), (0, 31), (0, 28), (4, 28), (4, 3), (0, 3)])
    shape(30, [(2, 0), (20, 0), (22, 2), (22, 7), (15, 7), (15, 4), (7, 4), (7, 10), (22, 10), (22, 20), (20, 22), (2, 22), (0, 20), (0, 2)])
    # Negative counter of the e and a matches the red body below.
    block('Badge • e counter', (4352.36, 101 - 41.3 * 1.14, 811), (1, 9, 5), 'red return', .39)
    for u in (57, 85, 141):
        shape(u, [(0, 0), (14, 0), (14, 3), (11, 3), (11, 16), (14, 18), (17, 18), (17, 14), (23, 14), (23, 20), (21, 22), (15, 22), (10, 19), (10, 22), (0, 22), (0, 19), (4, 19), (4, 3), (0, 3)])
    shape(113, [(2, 0), (14, 0), (16, 2), (16, 0), (25, 0), (25, 3), (21, 3), (21, 20), (19, 22), (3, 22), (1, 20), (1, 15), (8, 15), (8, 18), (14, 18), (14, 13), (3, 13), (0, 10), (0, 3)])
    block('Badge • a counter', (4352.36, 101 - 123.3 * 1.14, 801.6), (1, 8.1, 5.8), 'red return', .39)
    shape(168, [(0, 0), (13, 0), (13, 3), (10, 3), (10, 22), (0, 22), (0, 19), (3, 19), (3, 3), (0, 3)])


def make():
    group('02 · Body   /   air dams and lenses')
    nose()
    back()
