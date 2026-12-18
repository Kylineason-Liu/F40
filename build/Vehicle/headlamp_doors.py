"""Closed pop-up lights. Both sides share a pattern in plan coordinates (mm).
The corner table describes the centre of the gap. The two rolled edges
and the panel's forward tuck are modelled separately, without line decals.
"""
from forge import *
import shell as body

U, W = 248., 296.
# Front-inboard, front-outboard, aft-outboard and aft-inboard, in true x,y.
CORNERS = ((391.2, 544.2), (438., 830.9), (668.9, 849.6), (658.3, 546.8))
# Shorter sections by the front edge resolve the change in rake.
FILLET_SAMPLES = 8
SIDE_ROWS = [*lin(0, 10., 6)[:-1], *lin(10., 16., 16)[:-1], *lin(16., 237.8, 56)]
LEAD_IN = 17.8


def station_at(x, y):
    """Undo the foredeck's varying longitudinal setback at a given lateral coordinate."""
    d = body.leading(y)
    s = x - d * (1 - x / 890.) ** 2
    for _ in range(5):
        t = s / 890.
        w = 1. - t
        q = 1 + 1.94 * t + 1.65 * t * t
        ds = 1. + d / 890. * w**2 * (w * (1.94 + 3.3 * t) - 3. * q)
        s -= (s + d * w**3 * q - x) / ds
    return s


def plan(u, v):
    """Four-sided trimmed patch. u runs aft, v runs from centreline to wing."""
    a, b = u / U, v / W
    fi, fo, ao, ai = CORNERS
    crossbow = 4. * b * (1. - b)
    r = 2. * b - 1.
    front = lerp(fi[0], fo[0], b) - crossbow * (6.08 + 4.12 * r + 1.38 * r*r)
    aft = lerp(ai[0], ao[0], b) - crossbow * (2.06 + .56 * r)
    inside = lerp(fi[1], ai[1], a) - .34 * 4 * a * (1. - a)
    outside = lerp(fo[1], ao[1], a) + 1.65 * 4 * a * (1. - a)
    return lerp(front, aft, a), lerp(inside, outside, b)


def surface_uv(u, v):
    x, y = plan(u, v)
    return station_at(x, y), y


def tuck(u):
    """Linear front facet with a small, tangent-continuous blend into the top."""
    t = (u - LEAD_IN + 2.6) / 5.2
    if t < 0.:
        return .285 * (u - LEAD_IN)
    if t > 1.:
        return 0.
    return -.285 * 2.6 * (1. - t)**3 * (1. + t)


def evaluated(u, v, part):
    s, y = surface_uv(u, v)
    z = body.hood(s, y) + (tuck(u) - .18 if part else 0.)
    return (body.station(s, y), y, z)


def outline(part, expand=0.):
    """Positive winding with a shared vertex order on each ring."""
    # Gap between tangent walls, before the small paint radii.
    sign = 1 if part else -1
    radius = 3.3 if part else 7.2
    left, right = sign * 1.85 + radius, U - sign * 1.63 - radius
    bottom, top = sign * 2.26 + radius, W - sign * 2.26 - radius
    r = radius + expand
    centers = [(right,top), (left,top), (left,bottom), (right,bottom)]
    table = []
    for k, (x, y) in enumerate(centers):
        for a in lin(k * pi/2, (k + 1)*pi/2, FILLET_SAMPLES):
            dx, dy = cos(a), sin(a)
            table.append((x + r * dx, y + r * dy, dx, dy))
        if k == 0 or k == 2:
            fracs = [d / 237.8 for d in SIDE_ROWS[1:-1]]
            if k == 0:
                fracs = [1 - t for t in reversed(fracs)]
        else:
            fracs = lin(0., 1., 78)[1:-1]
        for t in fracs:
            xx, yy = centers[(k+1) % 4]
            table.append((lerp(x,xx,t) + r*dx, lerp(y,yy,t) + r*dy, dx, dy))
    return table


def cut():
    return [surface_uv(u, v) for u, v, dx, dy in outline(False, 1.05)]


def triangulate(perimeter, detail):
    """Keep the curved rim intact and add transverse rows across the leading fold."""
    points = [p[:2] for p in perimeter]
    n = len(points)
    us = lin(9.27, 241., 20)
    if detail:
        us = lin(5.94, 13.84, 3)[:-1] + lin(13.84, 21.8, 22)[:-1] + lin(21.8, 242.13, 46)
    vv = lin(4.34, W - 4.34, 64) if detail else lin(4.34, W - 4.34, 22)
    points += [(u, v) for u in us for v in vv]
    uv, _, faces, ids, _, polygons = geometry.delaunay_2d_cdt(points, [], [list(range(n))], 1, .00001, True)
    # The Delaunay solver may permute the original vertices.
    if len(uv) != len(points) or any(len(indices) != 1 for indices in ids):
        raise ValueError('Unexpected edge split on headlight door')
    lut = [a[0] for a in ids]
    tris = [tuple(lut[i] for i in f) for f, src in zip(faces,polygons) if src]
    if len(tris) != 2 * len(points) - 2 - n:
        raise ValueError('Incomplete headlight door patch')
    return points, tris


def build_side(h, part):
    """Closed moving panel or matching fixed recess. No overlapping cover sheets."""
    def loc(u, v):
        x, y, z = evaluated(u, v, part)
        return V((x, h*y, z))

    def basis_at(u, v):
        t = .039
        return ((loc(u+t,v)-loc(u-t,v)) / (2*t), (loc(u,v+t)-loc(u,v-t)) / (2*t))

    pts, normals, faces, mats_id = [], [], [], []
    def vertex(q, n):
        pts.append(q)
        normals.append(n.normalized())
        return len(pts) - 1

    def polygon(corners, material):
        faces.append(corners)
        mats_id.append(material)

    radius = 1.08 if part else 1.05
    grow = 1 if part else -1
    depth = 8.45 if part else 18.
    contour = outline(part, -radius)
    n = len(contour)
    points, tris = triangulate(contour, part)
    # An exact surface derivative at the first row avoids a narrow false highlight.
    pairs = [basis_at(u, v) for u, v in points]
    coords = [loc(u,v) for u,v in points]
    if part:
        for p, (a,b) in zip(coords,pairs):
            vertex(p, a.cross(b) * h)
        for tri in tris:
            polygon(tri, 0)

    last = list(range(n)) if part else None
    def link_ring(ids, surface):
        nonlocal last
        if last is not None:
            for i in range(n):
                j = (i+1) % n
                quad = (last[i], ids[i], ids[j], last[j])
                polygon(quad if part else quad[::-1], surface)
        last = ids

    def rim(offset, dz, radial, vertical, material):
        ring = []
        for u,v,dx,dy in outline(part, offset):
            a,b = basis_at(u,v)
            tangent = -dy*a + dx*b
            across = ((dx*a + dy*b) * radial - Z * vertical)
            normal = across.cross(tangent) * (grow*h)
            ring.append(vertex(loc(u,v)-Z*dz, normal))
        link_ring(ring, material)

    for theta in lin(0., pi/2., 8)[1 if part else 0:]:
        rim(grow*radius*(sin(theta)-1), radius*(1-cos(theta)), grow*cos(theta), sin(theta), 0)
    rim(0., 2.37, 0., 1., 1)
    rim(0., depth-radius, 0., 1., 2)
    for theta in lin(0., pi/2., 5)[1:]:
        rim(radius*(cos(theta)-1), depth-radius*(1-sin(theta)), -sin(theta), cos(theta), 2)
    base = list(last)
    for p,(a,b) in zip(coords[n:],pairs[n:]):
        base.append(vertex(p-Z*depth, a.cross(b)*(-h*grow)))
    for tri in tris:
        polygon(tuple(base[i] for i in (tri[::-1] if part else tri)), 2)
    name = 'Retractable cover' if part else 'Lamp door • recessed frame'
    ob = mesh(name, pts, faces, ['red','red return','seam'], flip=h>0, normals=normals, indices=mats_id)
    ob['Boundary samples'] = n
    ob['Design / mm'] = 'Closed pop-up light. Trim follows the physical plan of the bonnet.'
    return ob


def make(h):
    build_side(h, False)
    build_side(h, True)
