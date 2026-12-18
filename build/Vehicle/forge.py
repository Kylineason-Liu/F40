"""Surface construction in mm. Station s grows from nose to tail along -X.
Original scene wheelbase midpoint, +X heading and Y handedness are retained.
"""
import bpy, math, bmesh, os
from math import pi, sin, cos, sqrt, radians, atan2, hypot, acos, exp
from mathutils import Vector, Matrix, geometry
import numpy as np
from bisect import bisect_right
from pathlib import Path

D = Path(__file__).parent
V = Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
TAU = 2 * pi
scene = bpy.context.scene
mats = {}
collections = {}
original = {o.name: o for o in scene.objects}


def position(p):
    x, y, z = p
    return V(((2273 - x) * .001, y * .001, (z - 470) * .001))


def direction(p): return V((-p[0], p[1], p[2]))
def lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
def lerp(a, b, t): return a + (b - a) * t
def clamp(t): return min(1, max(0, t))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def fade(a, b, t): return smooth((t - a) / (b - a))


def pchip(*pts):
    """C1 piecewise monotone Hermite section through measured stations."""
    x, y = zip(*pts)
    h = [b - a for a, b in zip(x, x[1:])]
    slopes = [(b - a) / q for a, b, q in zip(y, y[1:], h)]
    d = [slopes[0]]
    for u, v, f, g in zip(h, h[1:], slopes, slopes[1:]):
        d.append(0 if f * g <= 0 else 3 * (u + v) / ((2 * v + u) / f + (v + 2 * u) / g))
    d.append(slopes[-1])
    coef = [(y[i], d[i] * q, 3 * (y[i + 1] - y[i]) - (2 * d[i] + d[i + 1]) * q, 2 * (y[i] - y[i + 1]) + (d[i] + d[i + 1]) * q) for i, q in enumerate(h)]
    def interp(s):
        i = min(len(h) - 1, max(0, bisect_right(x, s) - 1))
        t = (s - x[i]) / h[i]
        a, b, c, e = coef[i]
        return a + t * (b + t * (c + t * e))
    return interp


def group(name):
    global coll
    if name not in collections:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        collections[name] = col
    coll = collections[name]
    return coll


def obj(name, data=None, src=None):
    if src:
        ob = original[src].copy()
        ob.modifiers.clear()
        ob.animation_data_clear()
        ob.name = name
        ob.data = data
        ob.matrix_world = Matrix.Identity(4)
        ob.hide_render = False
        ob.hide_viewport = False
        ob['Original object'] = src
    else:
        ob = bpy.data.objects.new(name, data)
    coll.objects.link(ob)
    return ob


def prepare():
    global root, master
    src = next(c for c in scene.collection.children if original['Cube'].name in c.objects)
    src.name = '99 · Skydive   /   original, unaltered'
    src.hide_render = True
    src.hide_viewport = True
    group('00 · F40   /   assembly')
    master = obj('F40   /   chassis origin')
    master.empty_display_size = .35
    master['Length / mm'] = 4358
    master['Width / mm'] = 1970
    master['Height / mm'] = 1124
    master['Wheelbase / mm'] = 2450
    master['Base file'] = 'F40_Refined.blend'
    root = master


def parent(ob):
    if root:
        world = ob.matrix_basis.copy()
        ob.parent = root
        ob.matrix_parent_inverse = root.matrix_basis.inverted()
    return ob


def set_root(r=None):
    global root
    root = master if r is None else r


def mesh(name, verts, faces, mat, sm=True, flip=False, solid=0, bevel=0, src=None, normals=None, recalc=False, indices=None):
    d = bpy.data.meshes.new(name)
    ob = obj(name, d, src)
    d.from_pydata([position(p) for p in verts], [], [f[::-1] for f in faces] if flip else faces)
    for key in ([mat] if isinstance(mat, str) else mat):
        d.materials.append(mats[key])
    if indices is not None:
        d.polygons.foreach_set('material_index', indices)
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(d)
        bm.free()
    if sm:
        d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    d.update()
    if normals is not None:
        d.normals_split_custom_set_from_vertices([direction(v).normalized() for v in normals])
    if solid:
        m = ob.modifiers.new('Laminate', 'SOLIDIFY')
        m.thickness = abs(solid) * .001
        m.offset = -1 if solid > 0 else 0
    if bevel:
        m = ob.modifiers.new('Edge radius', 'BEVEL')
        m.width = bevel * .001
        m.segments = 3 if bevel < 3 else 5
        m.limit_method = 'ANGLE'
        m.angle_limit = .40
        m.harden_normals = True
        n = ob.modifiers.new('Face weights', 'WEIGHTED_NORMAL')
        n.keep_sharp = True
    return parent(ob)


def rows(name, r, mat, close=False, cycle=False, cap=False, **kw):
    n = len(r[0])
    m = len(r)
    vs = [p for row in r for p in row]
    fs = []
    for i in range(m if cycle else m - 1):
        a = i * n
        b = (i + 1)%m * n
        for j in range(n if close else n - 1):
            k = (j + 1)%n
            fs.append((a + j, a + k, b + k, b + j))
    if cap:
        fs.extend([tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))])
    return mesh(name, vs, fs, mat, **kw)


def grid(name, us, vs, fun, mat, **kw):
    return rows(name, [[fun(u, v) for u in us] for v in vs], mat, **kw)


def strip(name, a, b, mat, **kw):
    return rows(name, [a, b], mat, **kw)


def prism(name, outline, delta, mat, b=0, **kw):
    return rows(name, [outline, [V(v) + V(delta) for v in outline]], mat, close=True, cap=True, recalc=True, bevel=b, sm=False, **kw)


def block(name, p, size, mat, b=0, axes=(X, Y, Z), **kw):
    u, v, w = [V(axis).normalized() * dim * .5 for axis, dim in zip(axes, size)]
    return prism(name, [V(p) + u * i + v * j - w for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], 2 * w, mat, b, **kw)


def basis(ax):
    a = V(ax).normalized()
    b = (Y if abs(a.y) < .91 else X).cross(a).normalized()
    return a, b, a.cross(b)


def turn(name, ctr, ax, profile, mat, n=64, loop=False, phase=0, **kw):
    a, b, c = basis(ax)
    p = V(ctr)
    vec = [b * cos(th) + c * sin(th) for th in [phase + TAU * i / n for i in range(n)]]
    r = [[p + a * z + ray * rad for ray in vec] for z, rad in profile]
    reverse = kw.pop('flip', True)
    ob = rows(name, r, mat, close=True, cycle=loop, cap=not loop, flip=reverse, **kw)
    if not loop:
        for j in [-2, -1]:
            ob.data.polygons[j].use_smooth = False
    return ob


def cyl(name, ctr, ax, r, l, mat, b=0, n=48, **kw):
    return turn(name, ctr, ax, [(-.5 * l, r), (.5 * l, r)], mat, n, bevel=b, **kw)


def rod(name, p, q, r, mat, n=16, b=0):
    p = V(p)
    q = V(q)
    return cyl(name, (p + q) * .5, q - p, r, (q - p).length, mat, b, n)


def ring(name, ctr, ax, r, thick, mat, n=72, minor=10):
    return turn(name, ctr, ax, [(thick * sin(a), r + thick * cos(a)) for a in lin(0, TAU, minor)[:-1]], mat, n, True)


def ball(name, ctr, sizes, mat, axes=(X, Y, Z), n=32):
    u, v, w = [V(a) * s for a, s in zip(axes, sizes)]
    return grid(name, lin(0, TAU, n)[:-1], lin(-pi * .4999, pi * .4999, n // 2), lambda a, b: V(ctr) + (u * cos(a) + v * sin(a)) * cos(b) + w * sin(b), mat, close=True, cap=True, recalc=True)


def wire(name, pts, r, mat, closed=False, res=1):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.resolution_u = 1
    c.bevel_depth = r * .001
    c.bevel_resolution = res
    c.use_fill_caps = True
    if isinstance(pts[0][0], (float, int, np.floating)):
        pts = [pts]
    for line in pts:
        sp = c.splines.new('POLY')
        sp.points.add(len(line) - 1)
        sp.points.foreach_set('co', [v for p in line for v in (*position(p), 1)])
        sp.use_cyclic_u = closed
    c.materials.append(mats[mat])
    return parent(obj(name, c))


def rr(x, y, w, h, r, n=7):
    r = min(r, min(w, h) * .5 - .0001)
    return [(x + i * (w * .5 - r) + r * cos(a), y + j * (h * .5 - r) + r * sin(a)) for k, (i, j) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]) for a in lin(k * pi / 2, (k + 1) * pi / 2, n)]


def oval(x, y, a, b, n=72, k=1):
    def sp(q): return math.copysign(abs(q)**k, q)
    return [(x + a * sp(cos(t)), y + b * sp(sin(t))) for t in lin(0, TAU, n)[:-1]]


def poly(points, seg=12, closed=True):
    out = []
    for a, b in zip(points, points[1:] + (points[:1] if closed else [])):
        n = max(1, math.ceil(math.dist(a, b) / seg))
        out.extend([tuple(lerp(x, y, i / n) for x, y in zip(a, b)) for i in range(n)])
    if not closed:
        out.append(points[-1])
    return out


def curve(points, n=8, closed=False, tension=.5):
    # Catmull-Rom interpolation
    p = [V(q) for q in points]
    lst = []
    for i in range(len(p) if closed else len(p) - 1):
        a = p[i]
        b = p[(i + 1)%len(p)]
        u = (b - (p[i - 1] if i or closed else a)) * tension
        v = ((p[(i + 2)%len(p)] if i + 2 < len(p) or closed else b) - a) * tension
        for j in range(n):
            t = j / n
            lst.append(tuple(a * (1 - smooth(t)) + b * smooth(t) + u * (t * (1 - t)**2) - v * (t * t * (1 - t))))
    if not closed:
        lst.append(tuple(p[-1]))
    return lst


def scale2(loop, t, center=None):
    if center is None:
        center = tuple(np.mean(loop, axis=0))
    if not isinstance(t, tuple):
        t = (t, t)
    return [(center[0] + (u - center[0]) * t[0], center[1] + (v - center[1]) * t[1]) for u, v in loop]


def patch(name, outer, holes, fn, mat, step=0, flip=False, cn=False, extra=(), **kw):
    """Trim a parametric surface, retaining individual boundary vertices for the returns."""
    v = []
    loops = []
    for path in [outer] + holes:
        if sum(q[0] * t[1] - q[1] * t[0] for q, t in zip(path, path[1:] + path[:1])) < 0:
            path = path[::-1]
        loops.append(list(range(len(v), len(v) + len(path))))
        v.extend(path)
    if step:
        u, v0 = zip(*outer)
        a, b = min(u), min(v0)
        v.extend((x, y) for x in np.arange(a + step * .43, max(u), step) for y in np.arange(b + step * .43, max(v0), step))
    v.extend(extra)
    vs, _, fs, _, _, ids = geometry.delaunay_2d_cdt(v, [], loops, 1, .0001, True)
    fs = [face for face, m in zip(fs, ids) if len(m) == 1 and m[0] == 0]
    used = sorted(set(i for face in fs for i in face))
    lut = {j: i for i, j in enumerate(used)}
    uv = [vs[j] for j in used]
    faces = [tuple(lut[j] for j in face) for face in fs]
    normals = None
    if cn:
        def norm(u, v):
            a = V(fn(u + .06, v)) - V(fn(u - .06, v))
            b = V(fn(u, v + .06)) - V(fn(u, v - .06))
            return a.cross(b) if flip else b.cross(a)
        normals = [norm(u, v) for u, v in uv]
    return mesh(name, [fn(u, v) for u, v in uv], faces, mat, flip=flip, normals=normals, **kw)


def rim(name, loop, fn, sections, mat, **kw):
    return rows(name, [[fn(u, v, z) for u, v in scale2(loop, t)] for t, z in sections], mat, close=True, **kw)


def badge(name, loc, right, up, text, height, mat, width=0, depth=.35, italic=0, font=''):
    r = direction(right).normalized()
    u = direction(up).normalized()
    n = r.cross(u).normalized()
    u = n.cross(r)
    data = bpy.data.curves.new(name, 'FONT')
    data.body = text
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    path = Path('/System/Library/Fonts/Supplemental') / (font + '.ttf')
    if font and path.is_file():
        if font not in fonts:
            fonts[font] = bpy.data.fonts.load(str(path))
        data.font = fonts[font]
    data.shear = italic
    data.size = height * .001
    data.extrude = depth * .001
    data.resolution_u = 5
    data.materials.append(mats[mat])
    ob = obj(name, data)
    ob.location = position(loc)
    ob.rotation_euler = Matrix((r, u, n)).transposed().to_euler()
    if width:
        data.space_character = 1.0
        ob.scale.x = width / (height * .6 * len(text))
    return parent(ob)


fonts = {}
