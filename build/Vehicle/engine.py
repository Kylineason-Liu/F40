"""Visible engine-bay detail beneath the louvred rear window. Exterior study, not mechanical CAD."""
from forge import *


def make():
    from materials import shader
    shader('azure', (.009, .159, .517), .73, .182, .45, .23, .161, .082)
    shader('vermillion', (.38, .0078, .0064), .115, .438, .347, .16, .215, noise=768, grain=.000072)
    shader('silicone', (.36, .021, .008), .1, .51)
    shader('magnesium', (.476, .467, .435), .44, .39, .42, noise=845, grain=.00012)
    group('08 · Mechanical   /   rear chassis')
    block('Cradle floor', (3355, 0, 288), (1370, 1240, 85), 'carbon', 30)
    block('Firewall', (2774, 0, 548), (65, 1320, 392), 'carbon', 14)
    block('V8 • crankcase', (3096, 0, 444), (541, 419, 307), 'cast', 26)
    block('V8 • upper block', (3061, 0, 647), (480, 394, 125), 'cast', 21)
    turn('Bell housing', (3424, 0, 416), X, [(-73, 156), (-44, 163), (-31, 163), (20, 145), (84, 131)], 'anodised')
    for a in lin(0, TAU, 18)[:-1]:
        y, z = cos(a), sin(a)
        rod('Bell housing • rib', (3379, 164 * y, 416 + 164 * z), (3482, 138 * y, 416 + 138 * z), 3.87, 'steel')
        cyl('Bell housing • bolt', (3387, 157 * y, 416 + 157 * z), X, 8, 16, 'alloy', .64, 6)
    block('Gearbox', (3712, 0, 401), (572, 285, 277), 'steel', 51)
    for i in range(9):
        block('Transmission fin', (3546 + i * 42, 0, 409), (10, 293, 267), 'cast', 4.51)
    exhaust()
    for h in (-1, 1):
        rod('Rear • half shaft', (3498, 0, 325), (3498, 809 * h, 325), 34, 'anodised')
        block('Subframe • chassis member', (3498, 548 * h, 233), (751, 40, 68), 'enamel', 8)
        block('Valve cover', (3103, 258 * h, 646), (560, 222, 142), 'red return', 25, (X, Y + Z * (.41 * h), Z - Y * (.41 * h)))
        for i in range(4):
            s = 2890 + 122 * i
            rod('Intake runner', (s, 102 * h, 806), (s, 227 * h, 650), 43, 'cast', 24)
            cyl('Intake coupling', (s, 201 * h, 685), V((0, h, -1)), 51, 52, 'silicone', 3)
            wire('HT lead', curve([(s, 249 * h, 684), (s + 21, 282 * h, 737), (s + 35, 332 * h, 743), (3070 + i * 14, 367 * h, 692), (2964, 431 * h, 607)], 8), 5.84, 'silicone', res=2)
            wire('Exhaust runner', curve([(s, 279 * h, 585), (s, 361 * h, 493), (s + 52, 381 * h, 414), (3290 + i * 27, 417 * h, 431), (3485, 409 * h, 489)], 9), 19.8, 'titanium', res=2)
        for delta in [-73, 73]:
            rod('Chassis rail', (2770, (511 + delta) * h, 680), (3750, (506 + delta * .46) * h, 635), 22, 'black')
        wire('Heat exchanger manifold', curve([(3870, 349 * h, 549), (3882, 409 * h, 484), (3906, 424 * h, 321), (4019, 377 * h, 324)], 8), 51, 'steel', res=3)
        turn('Turbine scroll', (3548, 431 * h, 478), X, [(-77, 74), (-54, 95), (-17, 101), (5, 99), (37, 82), (55, 68)], 'cast')
        ring('Turbine collar', (3573, 431 * h, 478), X, 93, 5, 'steel')
        air_filter(h)
    group('08b · Mechanical   /   induction')
    block('Plenum • lower casting', (3077, 0, 745), (476, 380, 93), 'sandcast', 28)
    for i in range(4):
        s = 2907 + 116 * i
        runners(s, i)
        for h in [-1, 1]:
            cyl('Casting • shoulder', (s, h * 213, 784), Y, 54, 79, 'sandcast', 9)
            cyl('Casting • clamp', (s, h * 169, 785), Y, 57, 7, 'sandcast', 1)
    block('Badge • plenum', (3294, 0, 803), (117, 237, 77), 'sandcast', 20)
    block('Badge • raised bed', (3309, 0, 840), (49, 158, 9), 'sandcast', 4.4)
    rod('Plenum • bar', (3296, -65, 846), (3296, 65, 846), 1.63, 'vermillion', 14)
    badge('Ferro • induction script', (3310, 0, 845), -Y, -X, 'Ferrari', 45.9, 'vermillion', depth=1.25, font='Times New Roman Bold')
    for h in [-1, 1]:
        wire('Charge hose', curve([(3254, 155 * h, 787), (3254, 226 * h, 787), (3265, 290 * h, 792), (3296, 316 * h, 784), (3373, 344 * h, 749)], 10), 48, 'sandcast', res=3)
        c = V((3314, 323 * h, 779))
        axis = V((1, h * .359, -.366)).normalized()
        cyl('Hose • silicone', c, axis, 55, 92, 'coolant hose', 4)
        for u in (-35, 35):
            clamp_ring(c + axis * u, axis, 56)
        # Twin intercoolers and their tightly spaced fins.
        q = V((3532, 343 * h, 698))
        u = V((1, 0, -.124)).normalized()
        n = V((.124, 0, 1)).normalized()
        axes = (u, Y, n)
        block('Intercooler • end tanks', q, (392, 246, 144), 'satin alloy', 16, axes)
        block('Intercooler • core', q + n * 72, (343, 233, 8), 'iron', 3.66, axes)
        cooler_details(q, u, n, h)
        wire('Intercooler • folded fins', [[q + u * t + Y * d + n * 77.6 for d in (-116, 116)] for t in lin(-170, 170, 116)], .714, 'pressed tab', res=0)
        reservoir(h)
        block('Bank • electrical', (3091, 458 * h, 719), (271, 131, 112), 'black', 12)
        for s in [3012, 3172]:
            block('Chassis tab', (s, 458 * h, 777), (26, 86, 9), 'polish', 2)
            cyl('Terminal', (s, 458 * h, 786), Z, 11, 14, 'brass', 1, 6)
        plenum_detail(h)
        wire('Return hose', curve([(3122, 466 * h, 622), (3345, 535 * h, 642), (3561, 530 * h, 694), (3708, 514 * h, 633), (3752, 449 * h, 550)], 10), 9, 'silicone', res=2)
        cyl('Damper mount', (3722, 508 * h, 625), Z, 46, 111, 'black', 5)
        cyl('Damper • upper cup', (3722, 508 * h, 688), Z, 35, 19, 'polish', 2)
        cyl('Damper • fastener', (3722, 508 * h, 703), Z, 16, 16, 'brass', 1, 6)
        crossbar(h)
        rod('Bay • subframe', (2801, 466 * h, 849), (3732, 535 * h, 666), 17.2, 'black')
    wire('Plenum balance pipe', curve([(3372, 196, 688), (3419, 181, 647), (3461, 129, 626), (3467, 0, 626), (3461, -129, 626), (3419, -181, 647), (3372, -196, 688)], 8), 16, 'rubber', res=2)
    hardware()
    # Narrow metal stay between the intercoolers.
    path = [(3618, -218, 656), (3618, -145, 662), (3620, 0, 664), (3618, 145, 662), (3618, 218, 656)]
    rows('IC • bridge', [[V(c) + V((a, 0, b)) for a, b in rr(0, 0, 32, 5, 1.3, 3)] for c in path],
        'welded', close=True, cap=True, recalc=True)
    for i in (-1, 1):
        cyl('Bridge • fastener', (3619, i * 199, 661), Z, 6, 7, 'steel', 1.08, 6, sm=False)
        block('Bridge • tab', (3618, i * 213, 650), (31, 41, 7), 'cast', 2.7)
    cyl('Bridge • pivot', (3620, 0, 667), Z, 7, 7, 'polish', .88, 6, sm=False)
    block('Bridge • plate', (3620, 0, 642), (26, 18, 39), 'welded', 2.2)

    # Frame diagonal visible through the window.
    p = V((2805, -361, 1001))
    q = V((3756, 556, 801))
    rod('Tubular brace', p, q, 14.8, 'enamel', 24, 1)
    for root, t in [((2801, -466, 849), p), ((3752, 542, 681), q)]:
        a = V(root)
        rod('Brace • foot upright', a, t - Z * 17, 15.4, 'wrinkle black', 24, 1)
        for k in (-1, 1):
            prism('Brace • gusset', [a + X * k * 12, a + Y * 18 + X * k * 12, t + Y * 14 + X * k * 12 - Z * 21, t + X * k * 12 - Z * 21], X * 3.6, 'anodised', 1.2)
    for c in [p, q]:
        block('Brace foot', c - Z * 14, (54, 73, 22), 'anodised', 6)
        cyl('Brace fastener', c + Z * 5, Z, 11, 28, 'brass', 1, 6)


def plenum_detail(h):
    """Asymmetric feed fittings and formed hard lines on the rear face of the casting."""
    # Ribbed red anodized end housing on each bank, canted toward the oil filter.
    off = 1 if h > 0 else -1
    origin = V((3340, 91 * h, 663 + 2 * h))
    A = V((1, 0, .115)).normalized()
    U = V((-.027 * h, 1, .239 * h)).normalized()
    W = A.cross(U).normalized()
    def loc(x, y, z): return origin + x * A + y * U + z * W
    outline = curve([(-47, 18), (-43, 29), (-9, 38), (31, 34), (48, 24), (42, 0),
                   (24, -21), (1, -33), (-22, -31), (-41, -17)], 5, True, .4)
    rows('Bank • casting', [[loc(x, u * r, v * r) for u, v in outline] for x, r in
         [(-54, .83), (-48, .96), (-28, 1), (-8, 1), (7, .96)]], 'wrinkle black', close=True, cap=True, recalc=True)
    rows('Bank • red end cap', [[loc(x, u * r, v * r) for u, v in outline] for x, r in
         [(6, .978), (9, 1), (12, 1), (14, .965), (14.45, .85), (20, .814), (24, .718)]],
          'vermillion', close=True, cap=True, recalc=True)
    cyl('Cap • raised boss', loc(25, 1, 3), A, 14.1, 4.2, 'vermillion', 1.4, 32)
    cyl('Cap • die mark', loc(27, 1, 3), A, 10.1, 2, 'red return', 1.0, 32)
    for y, z in [(-39, 19), (38, 18), (7, -24)]:
        cyl('Cap • ear', loc(11, y, z), A, 7, 11, 'iron', .75, 16)
        cyl('Cap • fixing', loc(18, y, z), A, 4.5, 4.9, 'brass' if y * h < 0 else 'bright steel', .5, 6, sm=False)
    wire('Cap • raised ridge', [loc(20, u, 19.6 - .005 * u * u) for u in lin(-24, 26, 21)], 1.6, 'vermillion')
    # Bellows, bends and clips provide real transitions into the corrugated loom.
    t = loc(17, -27 * h, -9)
    path = curve([t, t + 12 * X - 5 * Z, (3382, h * 73, 632), (3384, h * 74, 602), (3360, h * 109, 538), (3300, h * 195, 530)], 9)
    wire('Ignition • sheathing', path, 6.52, 'heater duct', res=2)
    for p, q in zip(path[3:26], path[4:27]):
        ring('Loom • corrugation', p, V(q) - V(p), 6.52, 1.34, 'rubber', 14, 6)
    cyl('Ignition • sleeve', t + 4 * X, X, 9.2, 17, 'enamel', 2, 20)
    # The short blue crossover has two positive fittings at the manifold.
    p = V((3326, 70 * h, 728))
    q = V((3313, 126 * h, 706))
    cyl('Manifold • seat', p - 16 * X, X, 16.9, 34, 'sandcast', 2.3)
    cyl('Manifold • elbow seat', q - 17 * X, X, 14.8, 36, 'bright steel', 1.7)
    for j, anchor in enumerate([p, q]):
        color = 'signal red' if not j and h > 0 else 'blue'
        cyl('Line • ferrule', anchor - 3.5 * X, X, 11.2, 13, color, .92, 6, sm=False)
        cyl('Line • nut', anchor + 6.0 * X, X, 9.34, 9.64, 'azure', .53, 6, sm=False)
        ring('Line • lock', anchor + 11.3 * X, X, 7.6, .88, 'bright steel', 18)
    wire('Hardline • return', curve([p + X * 7, p + X * 22, p + X * 29 - Z * 7,
         V((3353, h * 93, 709)), q + X * 31, q + X * 16, q + X * 7], 10), 5.39, 'azure', res=2)
    if h < 0:
        start = p + X * 17 + Y * h * 2
        pipe = curve([start, start + Y * h * 32 + Z * 7, (3357, -156, 721), (3374, -202, 684),
                     (3478, -239, 600), (3612, -194, 541)], 9)
        wire('Ancillary • curved feed', pipe, 7.56, 'coolant hose', res=2)
        clamp_ring(start + Y * h * 23 + 5 * Z, V((0, -1, .228)), 8.91)
    # The red/orange feed along the inner wall is visible between intercooler and cam cover.
    wire('Fuel rail • coated line', curve([(3250, h * 179, 629), (3309, h * 186, 647), (3403, h * 210, 625),
             (3490, h * 134, 573), (3596, h * 96, 563), (3696, h * 104, 589)], 9), 6.7, 'silicone', res=2)
    wire('Stainless line', curve([(3291, h * 151, 634), (3346, h * 166, 615), (3423, h * 164, 582),
         (3491, h * 189, 589), (3591, h * 191, 564), (3672, h * 257, 550)], 9), 4.1, 'bright steel', res=2)
    # Real hose ends replace visible open pipe ends in the service view.
    cyl('Bypass • collar', (3384, 190 * h, 675), V((1, -.69 * h, -.59)), 18.8, 28, 'iron', 1.7, 32)
    cyl('Bypass • clamp', (3388, 186 * h, 675), V((1, -.69 * h, -.59)), 19.8, 7, 'bright steel', .63, 32)
    wire('Breather', curve([(2853, h * 437, 809), (3001, h * 411, 784), (3067, h * 386, 806),
         (3194, h * 420, 787), (3244, h * 452, 714), (3331, h * 488, 696)], 7), 6.7, 'heater duct', res=2)


def hardware():
    # F40 twin-turbo installation seen through the polycarbonate hatch.
    # Add the two overlapping heat shields and the fasteners visible along the transverse rail.
    def bolt(centre, axis=Z, r=6.5):
        p = V(centre)
        cyl('Engine • washer', p, axis, r * 1.46, 2.1, 'steel', .48, 16)
        cyl('Engine • bolt', p + axis * 3, axis, r, 6, 'polish', .5, 6, sm=False)
        cyl('Engine • inset', p + axis * 6.1, axis, .45 * r, .5, 'anodised', 0, 6, sm=False)
    tilt = V((1, 0, -.234)).normalized()
    n = V((.234, 0, 1)).normalized()
    block('Manifold • heat shield', (3922, 0, 567), (345, 390, 6), 'satin alloy', 2.75, (tilt, Y, n))
    pad = V((3808, 0, 717))
    block('Crossmember • satin heat shield', pad, (164, 211, 4), 'welded', 1.88, (tilt, Y, n))
    for h in [-1, 1]:
        bolt(pad + Y * (78 * h) - tilt * 27 + n * 3)
        bolt(V((3922, 0, 567)) + Y * 69 * h + tilt * 36 + n * 4)
        block('Heat shield • folded return', pad + Y * 103 * h - n * 10, (165, 4, 24), 'magnesium', 1.8, (tilt, Y, n))
    turn('Wastegate • capsule', (3820, 0, 611), X, [(-53, 64), (33, 64), (41, 59), (62, 53), (71, 47), (72, 19)], 'rotor')
    bolt((3893, 0, 611), X, 9)
    for r in [3768, 3844]:
        ring('Wastegate • weld', (r, 0, 611), X, 62, 2.7, 'titanium')
    for h in (-1, 1):
        # Oiled braided lines and silicone elbows crossing below the plenum.
        path = curve([(3307, h * 168, 664), (3365, h * 169, 642), (3424, h * 149, 638), (3458, h * 75, 637), (3458, 0, 638)], 10)
        wire('Oil • moulded return', [V(n) - Z * 45 for n in path], 11.3, 'rubber', res=2)
        cyl('Banjo • sleeve', path[0], (0, h * .7, 1), 24, 38, 'steel', 1.2)
        wire('Lower induction • bridge', curve([(3487, 0, 591), (3560, h * 82, 612), (3627, h * 164, 595),
              (3633, h * 253, 555), (3668, h * 324, 548)], 10), 34, 'rubber', res=3)
        for d in (104, 124):
            cyl('Duct • clamp', (3582 + (d - 104), d * h, 609), (.91, h, -.178), 35, 7, 'polish', .5)
        wire('Charge pipe • woven sleeve', curve([(3811, h * 259, 462), (3627, h * 204, 621),
              (3525, h * 231, 652), (3438, h * 265, 644)], 7), 27, 'silicone', res=2)
        wire('Steel braid', curve([(3353, h * 117, 643), (3447, h * 123, 552), (3625, h * 199, 604),
              (3667, h * 281, 592), (3673, h * 364, 502)], 9), 9, 'steel', res=2)
        for j in range(4):
            x = 2907 + 116 * j
            # Characteristic raised ridges on the pressure casting.
            wire('Plenum • seam', curve([(x, h * 210, 837), (x, h * 152, 840),
                 (x + 7, h * 84, 837.4), (x + 24, 0, 832)], 9), 2.68, 'sandcast', res=2)
            block('Intake • lug', (x + 28, h * 172, 836), (24, 28, 8), 'sandcast', 3.6)
            bolt((x + 28, h * 172, 840), Z, 5.65)
        for x in (3374, 3610, 3720):
            plate = V((x, h * 478, 710))
            block('Intercooler • folded mounting ear', plate, (47, 49, 12), 'cast', 4.7)
            bolt(plate + 6 * Z)
        for x in (3452, 3556):
            wire('Air box • harness', curve([(x, h * 473, 684), (x + 30, h * 517, 631),
                (x + 47, h * 537, 682), (x + 91, h * 551, 688), (3701, h * 543, 628)], 5), 6, 'black')
        for dy in (-37, 37):
            for dx in (-43, 43):
                bolt((3721 + dx, h * 508 + dy, 681), Z, 6.1)
        block('Shock tower • service plate', (3720, h * 509, 673), (111, 100, 14), 'anodised', 5)
        for x in (3412, 3506, 3600):
            block('Relay • connector', (x, h * 538, 646), (77, 44, 45), 'anodised', 4)
            block('Relay • top', (x, h * 538, 672), (71, 38, 9), 'black', 3.7)
            for y in (-13, 0, 13):
                cyl('Relay • plug', (x + 18, h * 538 + y, 678), Z, 5, 3, 'steel', .8, 12)
        for x in (2998, 3076, 3180):
            p = V((x, h * 453, 779))
            block('Control unit • tag', p, (56, 78, 1.5), 'white', .5)
            wire('Control unit • type', [[p + V((9 * j, y, 1)) for y in (-28, 26 - 6 * (j%2))] for j in range(-2, 3)], 1.94, 'anodised', res=0)
        # Small threaded fittings on the charge-air coupling.
        for e in (-35, 35):
            p = V((3333 + e, h * (328 + e * .36), 833 - e * .38))
            cyl('Band • screw', p, Y, 6, 25, 'steel', 1.2, 18)
            cyl('Band • nut', p + 12 * h * Y, Y, 6.3, 6, 'polish', .63, 6)
        # A pair of service hoses and the heat shielding just ahead of the bulkhead.
        wire('Hose • auxiliary', curve([(2779, h * 487, 895), (2785, h * 466, 918),
            (2786, h * 256, 935), (2787, h * 134, 926), (2806, h * 122, 873)], 8), 14, 'black', res=2)
        p = V((2801, h * 361, 847))
        block('Heat exchanger • shield', p, (123, 181, 71), 'welded', 23)
        block('Harness • tag', p + X * 62, (2, 94, 38), 'black', .84)
        badge('Harness • tag legend', p + X * 63.1 + Z * 6, -Y, Z, 'Ferrari', 12.1, 'white', depth=.23, font='Times New Roman Bold')
        badge('Harness • tag type', p + X * 63.1 - Z * 7, -Y, Z, 'F120', 7.83, 'white', depth=.21)
    wire('Oil feed', curve([(3276, 42, 654), (3287, 47, 649), (3341, 44, 618), (3481, 69, 589), (3591, 121, 633), (3823, 0, 636)], 9), 6.4, 'steel', res=2)
    block('Cam cover • shoulder', (2944, 0, 801), (34, 322, 28), 'sandcast', 9)
    turn('Oil filter', (3378, 0, 632), Z, [(-90, 44), (-85, 48), (31, 48), (47, 46), (53, 44), (58, 38), (60, 29), (61, 12), (61.3, 3)], 'enamel')
    ring('Filter • roll', (3378, 0, 658), Z, 47, 2.19, 'anodised')


def exhaust():
    # Pressed, rolled silencer and bronze-tinted pipes to the two oval tail outlets.
    p = V((4029, 0, 448))
    half = [(0, 105), (243, 105), (277, 104), (287, 102), (306, 96), (323, 85),
          (339, 70), (350, 53), (358, 31), (360, 12)]
    turn('ANSA • transverse muffler', p, Y, [(-a, r) for a, r in half[:0:-1]] + half, 'thermal ceramic', n=86)
    for h in (-1, 1):
        for d in (265, 277):
            ring('Silencer • rolled seam', p + h * Y * d, Y, 105, 2.69, 'Inconel', 64)
        turn('Silencer • strap', p + Y * 237 * h, Y, [(-18, 105), (-18, 109), (-16, 110), (16, 110), (18, 109), (18, 105)], 'welded', n=86, loop=True)
        for z in (-1, 1):
            q = p + Y * (237 * h) + X * (109 * z)
            block('Strap • clamp', q, (12, 38, 31), 'pressed tab', 2.88)
            cyl('Strap • bolt', q, Z, 5.6, 52, 'steel', 1, 16)
            for k in [-1, 1]:
                cyl('Strap • nut', q + Z * (k * 19), Z, 8, 8, 'polish', .65, 6, sm=False)
        for i in (-1, 1):
            wire('Silencer • pinch seam', [(4029 + i * r, y * h, 448) for y, r in half], 3.58, 'Inconel', res=2)
        path = curve([(4094, h * 262, 398), (4137, 215 * h, 347), (4158, h * 161, 325),
              (4196, 94 * h, 317), (4255, 82 * h, 316)], 11)
        wire('Exhaust • exit pipe', path, 36, 'Inconel', res=3)
        ring('Exhaust • weld', path[11], V(path[12]) - V(path[10]), 36, 1.97, 'titanium')
        wire('Exhaust • turbo return', curve([(3619, h * 434, 463), (3672, h * 405, 401),
             (3829, h * 338, 374), (3971, h * 219, 383), (4026, h * 164, 410)], 10), 37, 'Inconel', res=3)
        for i in [-1, 1]:
            rod('Exhaust • suspension link', (3842, 405 * h, 420 + 25 * i), (4002, 253 * h, 483 + 19 * i), 6, 'steel')
    for a in (-.78, -.28, .28, .78):
        q = p + Z * (105 * cos(a)) + X * (105 * sin(a))
        rod('Silencer • pressed rib', q - Y * 182, q + Y * 182, 2.94, 'thermal ceramic', 14)
    wire('Wastegate • bypass pipe', curve([(3820, 0, 615), (3894, 0, 498), (3980, 0, 297),
         (4127, 0, 304), (4240, 0, 316)], 10), 23, 'Inconel', res=3)


def air_filter(h):
    # Tapered intake boxes with open mouths, exposed pleated filter and latches.
    c = V((3855, 354 * h, 571))
    edge = curve([(-134, -42), (-124, 48), (-91, 76), (56, 68), (92, 52), (134, -26),
                (134, -57), (112, -72), (-114, -72), (-134, -64)], 5, True, .36)
    def band(y, k):
        return [c + V((x * k, h * y, z * k)) for x, z in edge]
    rows('Filter • funnel', [band(y, k) for y, k in [(-133, .64), (-105, .91), (-70, .98),
            (64, 1), (103, .986), (132, .923), (134, .88), (132, .832), (83, .815)]], 'heater duct', close=True)
    wire('Filter • mouth lip', band(132, .903), 2.8, 'wrinkle black', True)
    prism('Filter • lining', band(-132, .635), Y * 15 * h, 'black', 4.28)
    prism('Filter • inner wall', band(82, .96), Y * -9 * h, 'dark', 3.28)
    block('Filter • lower shell', c - 59 * Z, (284, 249, 56), 'wrinkle black', 8)
    block('Filter • divider', c - 34 * Z, (294, 257, 12), 'rubber', 3)
    block('Filter • gasket', c - 22 * Z, (247, 248, 7), 'green', 2.32)
    for t in lin(-114, 110, 51):
        rod('Filter • pleat', c + X * t + Y * 81 * h - Z * 18, c + X * t + Y * 126 * h - Z * 18, 2.33, 'air filter', 8)
    for u in (-101, 101):
        for j in (-1, 1):
            q = c + X * 140 * j + Y * u - Z * 53
            block('Filter • tab', q, (18, 22, 24), 'anodised', 2.44)
            cyl('Filter • screw', q + X * 10 * j, X, 4.9, 4, 'steel', .78, 6, sm=False)
    wire('Turbo inlet • elbow', curve([c - 79 * Z, (3851, h * 328, 451),
           (3754, 376 * h, 382), (3662, 394 * h, 389), (3573, 429 * h, 461)], 10), 48, 'wrinkle black', res=3)
    clamp_ring(c - 95 * Z, Z, 49)


def clamp_ring(ctr, axis, r):
    axis = V(axis).normalized()
    ctr = V(ctr)
    cyl('Hose • Jubilee clip', ctr, axis, r, 11, 'bright steel', .77, 64)
    for t in [-5, 5]:
        ring('Hose • rolled rim', ctr + axis * t, axis, r, 1.11, 'polish', 64)
    a, u, v = basis(axis)
    wire('Hose • clamp slots', [[ctr + (r + .16) * (u * cos(t) + v * sin(t)) + a * j for j in [-3, 3]]
        for t in lin(0, TAU, 82)[:-1]], .34, 'iron', res=0)


def runners(x, i):
    def section(y):
        f = abs(y) / 180.
        shift = 21 * (1 - f * f)
        z = 788 - 3.2 * (1 - f)**2
        return [(x + shift + 54 * math.copysign(abs(cos(a))**.76, cos(a)), y,
                 z + (52 - 4.3 * (1 - f)) * math.copysign(abs(sin(a))**.81, sin(a))) for a in lin(0, TAU, 55)[:-1]]
    rows('Plenum • curved cast runners', [section(y) for y in lin(-184, 184, 42)], 'sandcast', close=True, cap=True, recalc=True)
    for h in (-1, 1):
        block('Plenum • flange', (x, 171 * h, 788), (116, 10.6, 101), 'sandcast', 5.1)
        q = V((x - 26, h * 172, 831))
        block('Flange • tab', q, (21, 26, 21), 'sandcast', 3.1)
        cyl('Flange • through bolt', q, Y, 4.26, 41, 'steel', .5, 16)
        cyl('Flange • acorn nut', q + Y * 17 * h, Y, 7.06, 9.5, 'bright steel', 1, 6, sm=False)
        block('Throttle • linkage', (x, h * 253, 801), (53, 18, 30), 'pressed tab', 3.8)
        cyl('Throttle • spindle', (x, h * 264, 803), Y, 8.68, 14, 'brass', 1, 16)


def cooler_details(q, u, n, h):
    for j in range(12):
        p = q + n * 80 + Y * (j - 5.5) * 20.45
        block('Intercooler • flute', p, (354, 10.65, 10), 'satin alloy', 3.2, (u, Y, n))
    for k in (-1, 1):
        p = q + u * 177 * k + n * 78
        wire('Intercooler • TIG seam', [p + Y * t + n * (.96 * cos(t * 1.132)) for t in lin(-106, 106, 206)], 2.04, 'welded', res=1)
        q1 = q + Y * 127 * k
        block('Cooler • tank seam', q1, (368, 7, 119), 'satin alloy', 3.2, (u, Y, n))
        for j in (-1, 1):
            tab = q1 + u * j * 126 + Y * k * 7
            block('Cooler • cleat', tab, (31, 35, 9), 'satin alloy', 2.36, (u, Y, n))
            cyl('Cooler • fastener', tab + Y * k * 6 + n * 7, n, 6.2, 8, 'polish', .62, 6)
    p = q + u * 192 - Y * (h * 63)
    for k in (-1, 1):
        prism('End tank • gusset', [p + n * 32 + Y * k * 14, p + n * 6 + u * 34 + Y * k * 14, p - n * 26 + Y * k * 14], Y * 4, 'satin alloy', 1.32)
    block('Cooler • foot', p - n * 17 + u * 17, (37, 36, 6), 'satin alloy', 2.79, (u, Y, n))
    cyl('Outlet • sleeve', q - 83 * n + u * 115, n, 53, 78, 'cast', 2.62)
    wire('Outlet • elbow', curve([q - 107 * n + u * 115, (3661, h * 334, 520), (3609, h * 376, 491),
        (3544, h * 419, 491)], 8), 43, 'coolant hose', res=3)
    clamp_ring(q - 125 * n + u * 115, n, 46)


def crossbar(h):
    path = [(3758, 0, 705), (3764, 129 * h, 697), (3777, 508 * h, 649)]
    rows('Rear • box-section bridge', [[V(p) + V((u, 0, v)) for u, v in rr(0, 0, 49, 35, 4)] for p in path],
        'wrinkle black', close=True, cap=True, recalc=True)
    for j in (-1, 1):
        rod('Bridge • reinforcing tube', (3749 + j * 24, 55 * h, 675), (3797, 456 * h, 608), 8.26, 'bright steel')
    q = V((3697, 77 * h, 694))
    block('Bridge • backing plate', q, (51, 157, 4), 'welded', 1.95)
    cyl('Bridge • fixings', q + 3 * Z, Z, 6, 4, 'polish', .62, 6, sm=False)


def reservoir(h):
    q = V((2898, 397 * h, 779))
    cyl('Expansion tank', q, Z, 49, 118, 'wrinkle black', 5.64)
    if h > 0:
        path = [q + Z * 60 + V((u, v, 0)) for u, v in rr(0, 0, 65, 54, 15)]
        prism('Header tank • lever cap', path, Z * 12, 'brass', 4)
        cyl('Header tank • indent', q + 72 * Z, Z, 14, 4, 'titanium', 1)
    else:
        cyl('Oil cap', q + Z * 62, Z + X * .84, 35, 31, 'cast', 3.7)
    wire('Header • hose', curve([q + Z * 39 + Y * 38 * h, q + Y * 64 * h + Z * 34, (3036, h * 516, 716),
        (3368, h * 506, 645), (3438, h * 519, 520)], 10), 12, 'rubber', res=2)
    for j in (0, 1):
        wire('Ignition harness', curve([(2842 + 48 * j, h * 425, 743), (2910 + 48 * j, h * 350, 746),
              (3118, h * 285, 667 + 28 * j), (3279, h * 268, 548), (3480, h * 307, 682), (3610, h * 369, 586)], 7), 6.51, 'silicone')
