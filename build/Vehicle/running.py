"""Lower surfaces visible from low angles. Simplified mechanical representation."""
from forge import *
from shell import rocker, sideY


def fastener(x, y, z):
    q = V((x, y, z))
    cyl('Undertray • washer', q, -Z, 9.1, 2.8, 'steel', .5, 16)
    cyl('Undertray • button', q - Z * 1.8, -Z, 5.74, 2.3, 'anodised', .48, 12)
    cyl('Undertray • socket', q - Z * 3.1, -Z, 2.84, .3, 'dark', 0, 6, sm=False)


def panels():
    # The floor expands under the sills, then tapers inside the rear wheels.
    def floor(t, l):
        pos = rocker(t)
        a = fade(1438, 1506, t) * fade(3060, 2974, t)
        half = 569 + a * (sideY(t, pos) - 601)
        z = 103.6 + 7.3 * fade(1140, 2754, t) + 42 * fade(3275, 3902, t) + 4 * l**8
        return (t, half * l, z)
    for i, (a, b) in enumerate([(650, 1430), (1430, 2674), (2674, 3100), (3100, 3904)]):
        top = grid(('Floor • forebody', 'Floor • cockpit', 'Floor • tank cover', 'Floor • engine')[i],
                 lin(a, b, 96), lin(-1, 1, 32), floor, 'carbon', solid=9, bevel=1.9)
        for t in (a + 29, b - 29):
            for u in (-.92, -.51, 0, .51, .92):
                fastener(*floor(t, u))
        if i:
            wire('Floor • stepped lap', [floor(a, l) for l in lin(-1, 1, 63)], 2.53, 'black')
        for h in [-1, 1]:
            wire('Floor • rolled edge', [floor(t, h) for t in lin(a, b, 80)], 3.1, 'rubber')
            for t in lin(a + 166, b - 166, max(1, round((b - a) / 190) - 1)):
                fastener(*floor(t, .947 * h))
    for h in (-1, 1):
        path = []
        for a, b in [(409, 654), (480, 361), (545, 213)]:
            p = (a, h * b, 94)
            fastener(*p)
            path.append(p)
        wire('Front undertray • join', path, 1.9, 'rubber')
        # Fore and aft section perimeter, bonded into the return lip.
        block('Sill • inside flange', (2225, 650 * h, 132), (1541, 161, 46), 'carbon', 8)
        for a in (1570, 2900):
            cyl('Sill • jacking pad', (a, 711 * h, 104), -Z, 37, 15, 'rubber', 4)
            ring('Jack pad • groove', (a, 711 * h, 96), Z, 29, 1.5, 'anodised', 36)
    block('Floor • core', (2227, 0, 151), (3230, 1110, 45), 'dark', 12)
    for i, (x, w, h) in enumerate([(1140, 365, 430), (2843, 218, 619), (3434, 307, 434)]):
        outline = rr(x, 0, w, h, 33)
        def project(u, v):
            return floor(u, v / 569)
        wire('Inspection hatch', [project(u, v) for u, v in poly(outline, 16)], 2.66, 'anodised', True)
        for a in (-1, 1):
            for b in (-1, 1):
                fastener(*project(x + a * (w / 2 - 18), b * (h / 2 - 18)))
    for x in (1178, 3294, 3716):
        cyl('Service bung', (x, 0, floor(x, 0)[2] - 2), Z, 19, 5, 'anodised', 2)
    for y in (-540, -301, -90, 90, 301, 540):
        fastener(568, y, 94)
    for y in (-530, -390, 390, 530):
        wire('Floor • longitudinal rib', [floor(t, y / 569) for t in lin(3175, 3820, 52)], 3.7, 'black')


def suspension(x, h, rear):
    # Two visible wishbones, hub carrier and an inclined coil-over.
    y = 803 if rear else 797
    z = 325 if rear else 306
    q = V((x, h * y, z))
    ax = Y * h
    rod('Axle • carrier', q - ax * 66 - Z * 122, q - ax * 76 + Z * 117, 29, 'anodised', 20)
    cyl('Axle • hub carrier', q - ax * 14, ax, 70, 97, 'cast', 4)
    for level in (-1, 1):
        foot = q - ax * (85 if level > 0 else 59) + Z * (123 if level > 0 else -121)
        for j in (-1, 1):
            joint = V((x + j * (178 if level == 1 else 221), h * 469, foot.z + 17 * level))
            rod('Wishbone', foot, joint, 13.75, 'anodised', 20)
            cyl('Suspension • pivot', joint, X, 23, 52, 'rubber', 1.91)
            cyl('Suspension • bolt', joint, X, 11.7, 64, 'steel', 1.3, 6, sm=False)
        ball('Suspension • outer joint', foot, (28, 24, 24), 'steel', n=18)
        cyl('Joint • cap', foot + Z * 23 * level, Z, 12, 9, 'titanium', 1, 6, sm=False)
    bottom = q - ax * 125 - Z * 115
    upper = q - ax * 315 + Z * 257
    if rear:
        bottom = V((3586, 588 * h, 239))
        upper = V((3713, 516 * h, 673))
    norm = (upper - bottom).normalized()
    u = Y.cross(norm).normalized()
    v = u.cross(norm)
    rod('Damper • lower body', bottom, bottom.lerp(upper, .74), 28, 'silicone', 32)
    rod('Damper • piston', bottom.lerp(upper, .56), upper, 11, 'chrome', 22)
    for r in (.19, .92):
        cyl('Damper • spring seat', bottom.lerp(upper, r), norm, 46, 13, 'anodised', 2.4)
    wire('Suspension • wound spring',
        [bottom.lerp(upper, .19 + .73 * i) + 41 * (u * cos(15 * pi * i) + v * sin(15 * pi * i)) for i in lin(0, 1, 197)], 6.46, 'enamel', res=2)
    if rear:
        for i in range(5):
            cyl('CV • gaiter', q - ax * (84 + 16 * i), ax, 52 - i * 4, 11.8, 'rubber', 2.8, 28)
    else:
        rod('Track rod', (x + 122, h * 414, z - 51), (x + 87, h * 733, z - 25), 11.8, 'steel', 16)


def make():
    group('08c · Mechanical   /   floor and suspension')
    panels()
    for h in [-1, 1]:
        suspension(1048, h, False)
        suspension(3498, h, True)
