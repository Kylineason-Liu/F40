"""Door jambs, quarter returns, engine cradle and the end of the open lid."""
from forge import *
from shell import edgeZ, cap, side, edgeY, sideY, hood, sectionW, corn, station, belt
from glazing import deck, cheek, windshield, side_edge
from ends import rear, lower


def panel_fastener(p, n, r=6):
    p = V(p)
    n = V(n).normalized()
    cyl('Fastener • cup', p, n, r * 1.32, 2.5, 'anodised', .68, 18)
    cyl('Fastener • head', p + n * 2, n, r, 4.2, 'bright steel', .63, 18)
    cyl('Fastener • hex', p + n * 4.23, n, r * .58, .5, 'black', 0, 6, sm=False)


def aperture(moving):
    """Match the door-skin cut to the inner reveal, including the return inside the upper scoop."""
    path = poly([(1502, 663), (1502, 440), (1516, 293), (1538, 232), (1563, 218), (1926, 218),
           (2390, 218), (2468, 241), (2532, 310), (2588, 414), (2626, 512), (2631, 590), (2622, 723), (2622, 730)], 6, False)
    def outer(s, z):
        d = -94 * fade(2629, 2588, abs(s - 2628) + 2588) * fade(577, 601, z) * fade(724, 692, z)
        return V(side(s, z, 1, d))
    def inner(s, z):
        x = s - 17 * fade(2150, 2520, s) + 25 * fade(1690, 1507, s)
        return V((x, 684 + .026 * (z - 475), z + 5))
    a = [outer(*p) for p in path]
    b = [inner(*p) for p in path]
    if moving:
        rows('Door • red folded hem', [[p.lerp(q, u) + V((0, 0, 1.7 * sin(pi * u))) for p, q in zip(a, b)]
             for u in (0, .019, .11, .86, .99, 1)], 'red', solid=-3.6)
        wire('Door • hem seal', [q.lerp(p, .10) for p, q in zip(a, b)], 6.4, 'rubber', res=2)
        wire('Door • inner piping', b, 4.65, 'black')
        # Top edge, lip around the pull handle, fixed quarter-light edging.
        strip('Door • top return', [cap(t, sectionW(t), 1, -1.1) for t in lin(1503, 2618, 101)],
              [(t, 690, 697 + (t - 1503) * .033) for t in lin(1503, 2618, 101)], 'red return')
        for s in (1502, 2622):
            path = [V(corn(s, t)) for t in lin(0, pi / 2, 19)]
            path += [V(cap(s, u)) for u in lin(edgeY(s), sectionW(s), 20)[1:]]
            rows('Door • shoulder capping', [path, [p - Z * (p.z - edgeZ(s) + 2) for p in path]], 'red', solid=-2.8)
        wire('Door • window upright', [cheek(2619 + 65 * t, t, 1, -.5) for t in lin(0, 1, 30)], 10, 'black')
        wire('Door • trim return', [cheek(t, .924, 1, -3) for t in lin(1490, 2676, 149)], 4.2, 'rubber')
        q = V((2614, 711, 523))
        axes = (X, Y, Z)
        block('Door latch • escutcheon', q, (18, 63, 96), 'bright steel', 7, axes)
        block('Door latch • lock', q + X * 9, (11, 41, 42), 'iron', 3)
        cyl('Door latch • cylinder', q + X * 16, X, 18.81, 10, 'polish', 1)
        block('Door latch • recess', q + X * 23, (11, 31, 11), 'dark', 2)
        for j in (-1, 1):
            panel_fastener(q + Z * j * 33 + X * 10, X, 4.21)
        block('Lock • lever', (2443, 693, 731), (24, 13, 28), 'anodised', 5)
        for x in (1555, 1803, 2243, 2410):
            panel_fastener((x, 685, 634), -Y, 3.65)
        for z in (339, 566):
            block('Hinge • door leaf', (1518, 745, z), (35, 61, 53), 'red', 5)
            cyl('Hinge • barrel', (1527, 769, z), Z, 15, 59, 'steel', 2.6)
        return
    # Red painted door jamb and carbon sill, fixed to the tub.
    def shift(p):
        return V((8 * fade(2100, 2500, p.x) - 6 * fade(1780, 1500, p.x), 0, -5.1 * fade(275, 218, p.z)))
    A = [p + shift(p) for p in a]
    B = [q + shift(q) for q in b]
    rows('Door • inner aperture', [[p.lerp(q, t) for p, q in zip(A, B)] for t in (0, .2, .72, 1)], 'red', solid=-3)
    wire('Door • aperture radius', A, 3.4, 'red', res=2)
    wire('Door • sealing bead', B, 12.1, 'rubber', res=3)
    wire('Door • lower seal', [q.lerp(p, .2) for p, q in zip(A, B)], 7.24, 'black', res=2)
    for s, z in [(1503, 659), (2624, 716)]:
        q = V(side(s, z))
        prism('Aperture • boxed shoulder', [(s, q.y, z - 6), (s, q.y - 18, z + 24), (s, q.y - 72, z + 40),
            (s, sectionW(s), hood(s, sectionW(s)) - 3), (s, 674, z - 6)], X * 6, 'red', 1.2)
    block('Sill • stepped moulding', (1996, 749, 228), (951, 167, 28), 'clear carbon', 11)
    block('Sill • inner return', (1986, 661, 217), (925, 41, 83), 'clear carbon', 8)
    for k in (0, 1):
        wire('Door • sill edging', [(t, 802 + 14 * k, 248) for t in lin(1540, 2410, 42)], 5.3, 'rubber')
    wire('Door • top welt', [(s, y - 12, z - 17) for s, y, z in [side_edge(t) for t in lin(1490, 2692, 121)]], 11.1, 'rubber', res=3)
    wire('Door • top inner seal', [(s, y - 18, z - 12) for s, y, z in [side_edge(t) for t in lin(1490, 2692, 120)]], 7.6, 'heater duct')
    q = V((2633, 724, 497))
    block('Striker • base', q, (8, 69, 76), 'bright steel', 3.6)
    for j in (-1, 1):
        panel_fastener(q - X * 5 + Z * 27 * j, -X, 5.75)
    rod('Striker • post', q, q - X * 31, 10, 'steel')
    cyl('Striker • stop', q - X * 32, X, 14, 8, 'polish', 1.21)
    for z in (339, 566):
        block('Hinge • frame leaf', (1503, 748, z), (28, 83, 76), 'red', 5)
        cyl('Hinge • body barrel', (1511, 761, z), Z, 15, 66, 'steel', 2.6)
        for j in (-1, 1):
            panel_fastener((1517, 723, z + 22 * j), X, 5)


def bay_frame():
    # Rear bulkhead, glass aperture and gasket follow the cab's rear rake.
    glass = curve([(-460, 817), (-455, 946), (-410, 993), (-322, 1010), (310, 1010),
           (419, 990), (465, 944), (469, 818), (387, 798), (-349, 798)], 6, True, .25)
    surround = curve([(-567, 666), (-556, 949), (-500, 1022), (-443, 1036),
            (0, 1049), (446, 1036), (497, 1020), (548, 953), (566, 668), (0, 668)], 6, True, .26)
    def end(y, z, t=0): return 2713 + .238 * (z - 799) + t, y, z
    patch('Firewall • composite bulkhead', surround, [glass], end, 'wrinkle black', 19, solid=-8)
    wire('Firewall • glazing stop', [end(u, v, 3) for u, v in glass], 16, 'black', True, res=3)
    wire('Firewall • lip', [end(u, v, 9) for u, v in glass], 8.5, 'enamel', True)
    rod('Firewall • lower reinforcement', (2760, -522, 771), (2760, 522, 771), 20, 'wrinkle black')
    for h in (-1, 1):
        # Main wheel tub stops at the leading tangent of the rear tyre.
        outline = [(3086, 542 * h, 142), (3086, 918 * h, 142), (3086, 952 * h, 442),
                (3109, 943 * h, 679), (3129, 862 * h, 763), (3129, 579 * h, 744)]
        prism('Rear arch • end dam', outline, X * 19, 'clear carbon', 3)
        wire('Wheel tub • bead', outline, 6.4, 'rubber', True)
        wire('Arch • flange screw strip', [(3113, u * h, 715 + 15 * sin(pi * (u - 548) / 402))
              for u in lin(548, 946, 50)], 8, 'black')
        for t in (590, 730, 881):
            panel_fastener((3130, h * t, 718), X, 5)
        # Rolled structure directly under the lid, linking the sail panel to the frame.
        def panel(r, v):
            s, y, z = deck(r, 545 + 175 * r / 395)
            p = V((s, h * y, z - 6))
            q = V((s + 24, h * 545, 727 - 49 * r / 395))
            return p.lerp(q, v) + V((19 * sin(pi * v), 0, 0))
        grid('Quarter • liner', lin(0, 395, 64), lin(0, 1, 12), panel, 'wrinkle black', solid=-7)
        wire('Engine • upper seal', [panel(r, .023) for r in lin(0, 395, 75)], 14.2, 'heater duct', res=3)
        wire('Engine • lower seal', [panel(r, .948) for r in lin(0, 395, 75)], 11.2, 'enamel', res=2)
        wire('Engine • cant rail', curve([(2765, 478 * h, 1009), (2843, 512 * h, 974),
             (3000, 532 * h, 842), (3182, 543 * h, 730), (3491, 548 * h, 697), (3745, 538 * h, 676)], 8), 24, 'enamel', res=3)
        block('Engine • longitudinal', (3432, h * 539, 677), (655, 76, 43), 'wrinkle black', 7)
        block('Engine • inner shield', (3430, h * 576, 500), (631, 12, 303), 'clear carbon', 3)
        rod('Shock tower • diagonal', (3122, h * 552, 291), (3712, h * 538, 662), 18, 'anodised')
        rod('Shock tower • forward brace', (3093, h * 533, 689), (3493, h * 552, 287), 18, 'wrinkle black')
        for t in (3235, 3427, 3594, 3662):
            panel_fastener((t, h * 564, 699), Z, 4.89)
        q = V((3176, 659 * h, 726))
        prism('Frame • end return', [q + V((0, h * u, v)) for u, v in [(-100, -207), (-99, 7), (42, 8), (99, -55), (178, -194)]], X * 11, 'carbon', 3)
        # Bright join where the sill skin curls over into the wheel house.
        strip('Quarter • leading cap', [side(3176, edgeZ(3176), h)] + [corn(3176, t, h) for t in lin(0, pi / 2, 23)],
            [(3147, h * y, 716) for y in lin(946, 790, 25)], 'red return', solid=-3)
        for j in range(2):
            p = V((3320 + j * 142, 538 * h, 704))
            block('Data plate', p, (137, 52, 3), 'iron' if j else 'alloy', 1.29)
            wire('Data plate • border', [p + V((u, v, 1.93)) for u, v in rr(0, 0, 130, 47, 2)], .86, 'white' if j else 'black', True)
            badge('Data plate • maker', p + Z * 2.24 - Y * h * 7, X * h, Y * h, 'Ferrari', 15, 'white' if j else 'black', depth=.14, font='Times New Roman Bold')
            badge('Data plate • type', p + Z * 2.24 + Y * h * 9, X * h, Y * h, 'TIPO   F120', 8, 'white' if j else 'black', depth=.094)
        for z in (719, 917):
            block('Quarter • stay', (2806, 509 * h, z), (128, 37, 34), 'heater duct', 6)

    # Pull the cabin wiring out of the heat and along the right side.
    for h in (-1, 1):
        wire('Harness • sleeved loom', curve([(2846, h * 483, 818), (3076, h * 514, 798),
            (3362, h * 502, 642), (3706, h * 481, 558), (3782, h * 427, 374)], 11), 8.14, 'rubber', res=2)
        rod('Rear frame • cross tube', (3720, 516 * h, 309), (3898, 456 * h, 282), 17, 'enamel')
        block('Frame • bumper pad', (3897, 483 * h, 366), (138, 87, 68), 'wrinkle black', 8)
        cyl('Frame • rubber washer', (3918, 488 * h, 403), Z, 22, 16, 'rubber', 3)
        panel_fastener((3918, 488 * h, 413), Z, 11)


def rear_apron():
    # The inner valance, visible with the rear lid raised.
    for h in (-1, 1):
        # Rear bumper has a black top return and woven aramid inner faces.
        path = [V(rear(h * u, 469, 6)) for u in lin(0, 865, 78)]
        wire('Rear apron • rubber rim', path, 9.42, 'black', res=2)
        grid('Rear apron • inner sleeve', lin(150, 849, 103), lin(0, 1, 21),
            lambda y, f: rear(y * h, lerp(lower(y) + 3, 465, f), 9), 'aramid', solid=-4)
        apron = [(3896, h * 572, 215), (3890, h * 926, 168), (3890, h * 936, 461), (3896, h * 578, 452)]
        prism('Rear apron • return', apron, X * 10, 'aramid', 2)
        wire('Rear apron • edging', [apron[2], apron[3]], 7.18, 'heater duct')
        wire('Rear apron • edge rail', [(station(s, sideY(s, belt(s))), h * (sideY(s, belt(s)) - 6), belt(s) - 7)
             for s in lin(3860, 4358, 63)], 9.08, 'rubber')
        grid('Bumper • side lining', lin(3896, 4357, 42), lin(0, 1, 7), lambda s, t:
            side(s, lerp(147 + .182 * (s - 3890), belt(s) - 5, t), h, -9), 'aramid', solid=-4)
        q = V((4254, h * 726, 366))
        block('Fog • rear of housing', q, (75, 159, 72), 'wrinkle black', 6)
        for j in [-57, 57]:
            panel_fastener(q - X * 38 + Y * j, X * -1, 5.9)
        wire('Fog • wiring', curve([q - X * 44, (4103, h * 649, 294), (3975, h * 625, 265), (3945, h * 369, 262)], 9), 4.7, 'rubber')
        p = V((3917, h * 492, 338))
        q = V(rear(h * 601, 419, 34))
        rod('Rear apron • diagonal stay', p, q, 9.5, 'pressed tab', n=20, b=1.2)
        rod('Rear apron • return stay', p + Y * h * 32, (3927, 848 * h, 431), 10, 'welded')
        for t in (p, q):
            block('Rear apron • stay foot', t, (48, 30, 46), 'black', 3.3)
            panel_fastener(t + Z * 23, Z, 6)
        block('Rear apron • latch pad', (4026, 846 * h, 446), (229, 46, 16), 'black', 4)
        for j in (-89, 89):
            panel_fastener((4026 + j, 846 * h, 454), Z, 6)
        rod('Rear apron • bracket', (3928, 846 * h, 438), (3961, 896 * h, 191), 12, 'anodised')
        rod('Rear apron • strip', (4126, 846 * h, 438), (4130, 846 * h, 235), 10, 'anodised')
        # Metal shielding follows the rising floor behind the transaxle.
        grid('Thermal shield • folded sheet', lin(3890, 4252, 22), lin(0, 555, 22),
             lambda s, y: (s, y * h, 170 + (s - 3890) / 362 * (lower(y) - 194)), 'welded', solid=-6)
        wire('Rear loom • inner routing', curve([(3788, h * 433, 348), (3863, h * 515, 333),
            (3933, h * 565, 227), (3993, h * 533, 228), (4129, h * 714, 291), (4204, h * 715, 351)], 8), 5.31, 'black')
        for j in (-1, 1):
            wire('Thermal shield • braided line', curve([(3773, 309 * h, 326), (3890, 309 * h, 271),
                (3960, h * 412, 223 + j * 15), (3999, h * 517, 231 + j * 15), (4181, h * 587, 264 + j * 15)], 9), 7.33, 'steel', res=2)
        for t in (-111, 111):
            panel_fastener((4148, 362 * h + t, 291), Z, 6)
        # Reinstate the aft portions of the wheel tubs, avoiding a flat black wall.
        block('Rear carrier • splice', (3952, h * 552, 371), (112, 43, 121), 'wrinkle black', 5)
    block('Exhaust • support', (4252, 0, 279), (34, 298, 16), 'steel', 4)
    block('Exhaust • insulating shield', (4280, 0, 367), (90, 318, 9), 'welded', 4)
    rod('Apron • inner tube', (3893, -505, 262), (3893, 505, 262), 12, 'iron')


def lid():
    # Inner structure of the rotating clamshell.
    for h in (-1, 1):
        wire('Clamshell • inner gutter', [(deck(r, 0)[0], h * w, z) for r, w, z in
             [(22, 407, 1014), (147, 520, 928), (383, 613, 845), (591, 653, 799), (816, 634, 787), (1068, 506, 763)]],
             21, 'clear carbon', res=2)
        strip('Clamshell • inner flange', [side(x, belt(x) + 9, h, -6) for x in lin(3862, 4355, 63)],
            [side(x, belt(x) + 9, h, -41) for x in lin(3862, 4355, 63)], 'wrinkle black', solid=-4)
        rows('Clamshell • aero liner', [[cap(s, lerp(719, edgeY(s), f), h, -13 - 103 * fade(3200, 3685, s) * fade(3920, 3715, s))
              for s in lin(3188, 4237, 76)] for f in lin(0, 1, 24)], 'aramid')
        path = curve([(3214, 754 * h, 718), (3472, 794 * h, 695), (3739, 777 * h, 715),
                    (3912, 718 * h, 791), (4140, 718 * h, 799), (4262, 723 * h, 801)], 9)
        wire('Clamshell • stiffener', path, 21, 'carbon', res=3)
        for i in (549, 727):
            p = V(rear(i * h, 654, 123))
            cyl('Tail • gasket', p, X, 79, 25, 'heater duct', 4)
            cyl('Tail • bulb socket', p - X * 25, X, 34, 45, 'wrinkle black', 5)
            wire('Lamp • connection', curve([p - X * 49, p - X * 58 - Z * 32,
                  (4217, h * 743, 574), (4141, h * 765, 572)], 6), 4.4, 'rubber')
        block('Rear panel • side cap', (4202, 795 * h, 634), (35, 65, 289), 'clear carbon', 8)
        wire('Clamshell • rolled corner', [(x, h * sideY(x, edgeZ(x)), edgeZ(x) - 5)
              for x in lin(3190, 4310, 80)], 8, 'carbon')
    rod('Rear panel • transverse', (4189, -800, 538), (4189, 800, 538), 14, 'wrinkle black')
    block('Rear panel • central stay', (4174, 0, 532), (53, 89, 29), 'steel', 6)
    for h in (-1, 1):
        block('Clamshell • hinge', (2822, h * 377, 1065), (71, 39, 34), 'iron', 5)
        cyl('Clamshell • hinge pin', (2813, h * 377, 1078), Y, 12.4, 72, 'polish', 1)
        for k in (-1, 1):
            cyl('Hinge • locknut', (2813, h * 377 + k * 31, 1078), Y, 15, 8, 'steel', 1.1, 6, sm=False)


def stay(pivot, angle):
    # The inspection pose uses a manually installed prop rod.
    p = V((4266, 0, 422))
    tip = position(pivot) + Matrix.Rotation(radians(angle), 3, 'Y') @ (position((4174, 0, 532)) - position(pivot))
    q = V((2273 - 1000 * tip.x, 1000 * tip.y, 470 + 1000 * tip.z))
    rod('Service • prop', p, q, 7.92, 'anodised', 20)
    rod('Service • prop foot', p, p.lerp(q, .073), 11, 'steel')
    block('Service • prop socket', p - Z * 13, (64, 83, 38), 'black', 5)
    for k in (-1, 1):
        panel_fastener(p - Z * 2 + Y * 26 * k, Z, 5)
    ball('Prop • socket tip', q, (16, 15, 13), 'black', n=18)
