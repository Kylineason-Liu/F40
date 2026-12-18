"""Linked workshop presentation. The exterior scene and the Skydive source stay closed.
The inspection scene shares the interior, running gear, chassis and paint with the exterior.
All cutting is done on new meshes. Station coordinates in mm, Y positive for the driver.
"""
from forge import *
import forge
from shell import side, cap, edgeZ, sectionW, hood, rocker, belt, sideY, corn
import glazing
from glazing import cheek, deck
from mathutils import Matrix

SERVICE = '02   /   Officina'
CLOSED = '01   /   Rosso Corsa'
HATCH = (2813, 0, 1086)
DOOR = (1537, 814, 515)

angles = {
    'Workshop': ((-352, 6118, 2760), (2276, 321, 896), 40.5),
    'Tour': ((5682, 5540, 2580), (2518, 361, 932), 38.8),
    'Berlinetta': ((-2632, 4686, 2355), (2176, 225, 882), 39.5),
    'V8': ((4728, 0, 1485), (3362, 0, 738), 41.5),
    'Powertrain': ((4756, 637, 1510), (3496, 0, 661), 29.3),
    'Chassis': ((4940, -1135, 1568), (3630, 31, 528), 29.6),
    'Injection': ((4095, 198, 1184), (3308, 27, 723), 39.5),
    'Silencer': ((4864, -1163, 1159), (3943, -7, 406), 35),
    'Cabin': ((2470, 1381, 1246), (1932, 89, 486), 30.8),
    'DriverView': ((2481, 1149, 1132), (1959, 198, 464), 29.4),
    'OpenDoor': ((2552, 1209, 1035), (1947, 109, 515), 31.8),
    'DetailSeats': ((1892, 1008, 1059), (2240, 144, 581), 24.5),
    'EngineDeck': ((5125, -4080, 2910), (3321, 0, 1234), 41.2),
    'Buckets': ((1839, 1037, 1051), (2250, -71, 590), 26.6),
    'Door': ((2755, 1277, 894), (1640, 1135, 546), 27.2),
    'DriverFootwell': ((2382, 819, 760), (1632, 330, 403), 30.6)
}


def insert_group(name):
    group = forge.collections.get(name)
    if group is None:
        group = bpy.data.collections.new(name)
        workshop.collection.children.link(group)
        forge.collections[name] = group
    forge.coll = group
    return group


def hinge(key, p):
    empty = bpy.data.objects.new(key, None)
    empty.empty_display_size = .15
    hinge_group.objects.link(empty)
    empty.location = position(p)
    empty.parent = forge.master
    return empty


def constrain(obj, pivot):
    if not pivot:
        return
    original = obj.matrix_basis.copy()
    inv = Matrix.Translation(-pivot.location)
    obj.parent = pivot
    obj.matrix_parent_inverse = inv
    obj.matrix_basis = original


def separates(o, signed, pivot):
    """Clip parametric skins at individual parting lines without destructive booleans."""
    ev = o.evaluated_get(deps)
    mesh = ev.to_mesh()
    verts = np.empty((len(mesh.vertices), 3), 'f')
    mesh.vertices.foreach_get('co', verts.ravel())
    mat = np.array(ev.matrix_world)
    verts = verts @ mat[:3, :3].T + mat[:3, 3]
    s, y, z = (verts * np.array((-1000, 1000, 1000)) + np.array((2273, 0, 470))).T
    d = signed(s, y, z)
    faces = [tuple(p.vertices) for p in mesh.polygons]
    v = verts.tolist()
    cuts = {}
    inner = []
    outer = []
    for face in faces:
        pos = [d[i] >= 0 for i in face]
        if all(pos):
            outer.append(face)
            continue
        if not any(pos):
            inner.append(face)
            continue
        a = []
        b = []
        for i, j in zip(face, face[1:] + face[:1]):
            p, q = d[i], d[j]
            (a if p >= 0 else b).append(i)
            if (p >= 0) != (q >= 0):
                key = min(i, j), max(i, j)
                if key not in cuts:
                    cuts[key] = len(v)
                    v.append((verts[i] + (verts[j] - verts[i]) * p / (p - q)).tolist())
                a.append(cuts[key])
                b.append(cuts[key])
        if len(a) >= 3:
            outer.append(tuple(a))
        if len(b) >= 3:
            inner.append(tuple(b))
    def subset(F, root, collection):
        if not F:
            return None
        used = sorted({i for f in F for i in f})
        index = {i: j for j, i in enumerate(used)}
        data = bpy.data.meshes.new(o.name + ' / part')
        data.from_pydata([v[i] for i in used], [], [tuple(index[i] for i in f) for f in F])
        data.materials.append(bpy.data.materials[mesh.materials[0].name])
        data.polygons.foreach_set('use_smooth', [True] * len(F))
        data.update()
        ob = bpy.data.objects.new(o.name + ' / cut', data)
        collection.objects.link(ob)
        ob.parent = forge.master
        constrain(ob, root)
        return ob
    static = subset(inner, None, stays)
    mobile = subset(outer, pivot, panels[pivot])
    ev.to_mesh_clear()
    return static, mobile


def upper(s, y, z):
    stop = 3175 + np.maximum(0, 725 - z) * 1.02
    return np.minimum(s - stop, z - np.minimum(470, 462 + (s - 3498) * .0093))


def lower_door(s, y, z):
    front = np.interp(z, [0, 218, 232, 293, 440, 730], [1563, 1563, 1538, 1516, 1502, 1502])
    end = np.interp(z, [0, 218, 241, 310, 414, 512, 590, 723, 1300], [2390, 2390, 2468, 2532, 2588, 2626, 2631, 2622, 2622])
    return np.minimum(np.minimum(s - front, end - s), z - 218)


def front_pane(s, y, z):
    return 2621 + .224 * (z - 764) - s


def cut_panels(o, door=False, back=False):
    if back:
        o, _ = separates(o, upper, hatch)
        if not door or not o:
            return
        # A stationary flank may also contain the door. Subdivide only that portion.
        a, _ = separates(o, lower_door, driver)
        bpy.data.objects.remove(o, do_unlink=True)
    elif door:
        separates(o, lower_door, driver)
    else:
        stays.objects.link(o)


def copy_display(o):
    kind = o.users_collection[0].name[:2]
    name = o.name
    bounds = [o.matrix_world @ V(c) for c in o.bound_box]
    centre = sum(bounds, V((0, 0, 0))) / 8
    s = 2273 - 1000 * centre.x
    left = centre.y > 0
    z = 470 + centre.z * 1000
    moving = None
    if kind == '01':
        if name.startswith(('Bonnet • composite', 'Upper flank', 'Flank • flares')):
            cut_panels(o, left, True)
            return
        if name.startswith(('Arch lip', 'Arch return', 'Wheel house')) and s > 2800:
            if name.startswith('Wheel house'):
                return
            separates(o, upper, hatch)
            return
        if name.startswith(('Intercooler NACA', 'Gills', 'Quarter gills', 'Deck slot')):
            moving = hatch
        if name.startswith(('Panel gap', 'Upper shut')):
            if s > 3000:
                moving = hatch
            elif left:
                return
        if left:
            if name.startswith('Door • upper inlet'):
                separates(o, lower_door, driver)
                return
            if name.startswith('Rub strip') and 1585 < s < 2800:
                separates(o, lower_door, driver)
                return
            if name.startswith('Door • inside'):
                moving = driver
            if name.startswith('Rocker • crease'):
                separates(o, lower_door, driver)
                return
    if kind == '02':
        if name.startswith('Coda'):
            separates(o, lambda s, y, z: z - 476, hatch)
            return
        if s > 4100 and z > 499:
            moving = hatch
    if kind == '03':
        if name.startswith(('Lexan', 'Clamshell • engine', 'Wing', 'Ala', 'Hatch', 'Engine lid')):
            moving = hatch
        if left and name.startswith(('Drip seal', 'Side window', 'Side glass', 'Glazing • edge')):
            separates(o, front_pane, driver)
            return
        if left and name.startswith(('Quarterlight rail', 'Door • aperture seal')):
            moving = driver
    if kind == '06':
        if left and name.startswith(('Release', 'Door lock', 'Mirror')):
            moving = driver
    if kind == '07':
        if left and name.startswith(('Carbon • inner', 'Door pocket', 'Pull cable', 'Door trim', 'Window •', 'Door rivet')):
            moving = driver
        if left and name.startswith('Window rubber'):
            separates(o, front_pane, driver)
            return
    if not moving:
        stays.objects.link(o)
        return
    clone = o.copy()
    panels[moving].objects.link(clone)
    clone.name = 'Raised · ' + name if moving == hatch else 'Open · ' + name
    constrain(clone, moving)


def lighting():
    insert_group('S5 · Workshop   /   bounce')
    for name, p, q, dimensions, energy in [
        ('Work light • motor', (4194, 1428, 2606), (3377, 0, 656), (1.5, 1.03), 68),
        ('Edge light • casting', (3350, -1262, 1641), (3546, 116, 664), (1.28, .415), 42),
        ('Light • exhaust', (4834, -74, 1084), (3992, 0, 376), (1.5, .37), 12),
        ('Casting • indirect', (3760, 34, 930), (3290, 0, 619), (.426, .239), 5.6),
        ('Door • bounce', (2400, 1458, 1243), (2027, 50, 519), (1.32, 1.55), 37),
        ('Door • seat return', (1800, 681, 1000), (2174, -337, 424), (.78, .375), 4.7)]:
        lamp = bpy.data.lights.new(name, 'AREA')
        lamp.shape = 'RECTANGLE'
        lamp.size, lamp.size_y = dimensions
        lamp.energy = energy
        o = obj(name, lamp)
        o.location = position(p)
        o.rotation_euler = (position(q) - o.location).to_track_quat('-Z', 'Y').to_euler()
        if name.startswith(('Door', 'Casting')):
            o.visible_glossy = False
    insert_group('S6 · Workshop   /   cameras')
    for key, (eye, aim, f) in angles.items():
        cam = bpy.data.cameras.new(key)
        cam.lens = f
        cam.clip_start = .79 if key == 'V8' else (.175 if key == 'Injection' else .005)
        cam.clip_end = 250
        o = obj(key, cam)
        o.location = position(eye)
        o.rotation_euler = (position(aim) - o.location).to_track_quat('-Z', 'Y').to_euler()
        if key == 'Workshop':
            workshop.camera = o


def make():
    global workshop, hinge_group, driver, hatch, panels, stays, deps
    bpy.context.view_layer.update()
    scene.name = CLOSED
    workshop = scene.copy()
    workshop.name = SERVICE
    workshop.use_fake_user = True
    orig_groups = []
    for g in list(workshop.collection.children):
        if g.name.startswith(('01', '02', '03', '06', '07 ')):
            workshop.collection.children.unlink(g)
            orig_groups.append(g)
    hinge_group = insert_group('S0 · Workshop   /   hinges')
    hatch = hinge('Hinge   /   rear lid  +Y', HATCH)
    driver = hinge('Hinge   /   left door  −Z', DOOR)
    panels = {hatch: insert_group('S1 · Workshop   /   rear lid'), driver: insert_group('S2 · Workshop   /   left door')}
    stays = insert_group('S3 · Workshop   /   fixed body')
    deps = bpy.context.evaluated_depsgraph_get()
    for g in orig_groups:
        for o in list(g.objects):
            copy_display(o)
    forge.set_root()
    insert_group('S4 · Workshop   /   jambs and retainers')
    fit()
    hatch.rotation_euler.y = radians(52)
    driver.rotation_euler.z = radians(-64)
    forge.root = None
    lighting()
    workshop.render.filepath = '//Views/Workshop.png'
    return workshop


def fit():
    import fitments as kit
    kit.aperture(False)
    kit.bay_frame()
    kit.rear_apron()
    kit.stay(HATCH, 52)
    forge.coll = panels[hatch]
    forge.set_root(hatch)
    kit.lid()
    forge.coll = panels[driver]
    forge.set_root(driver)
    kit.aperture(True)
    forge.set_root()
