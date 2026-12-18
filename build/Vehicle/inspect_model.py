"""Re-measure an opened .blend. No file changes to the model.

Run in the project folder with Blender -b -Y assets/F40_Stradale.blend
--python-exit-code 1 -P inspect_model.py. The optional REPORT variable
sets a different JSON destination. Measured geometry is evaluated after
modifiers, in the closed scene. The last block evaluates the design curves
from the project files on disk, not a user's later manual sculpt.
"""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import bpy
import numpy as np
import os
import json
import sys
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
OUTPUT = ROOT / os.getenv('REPORT', 'Checks/dimensions.json')
NOMINAL = dict(length=4358, body_width=1970, height=1124, wheelbase=2450,
               track_front=1594, track_rear=1606, overhang_front=1048, overhang_rear=860)

# Deliberate joins (e.g. seat belt hardware, gaskets, hinges, mounts and
# bonded panels) are separate from the following non-contact tests.
LIGHTS = ('Quad lamp', 'Direction indicator', 'Lamp •', 'Lamp bulb', 'Lamp screw')
SKINS = ('Cabin • cant rail','Intercooler • core','Transmission fin','Tail lamp • moulded prisms',
         'Diffuser • side cooling vane','Diffuser • radiused','Undertray • outer fence',
         'Door • upper inlet • side walls','Door • brake duct • side walls','Intercooler NACA • side walls',
         'Tail lamp • returning seal','Tail frame • bridge','Fog • lens','Fog • faceted cup','Bosch • blade',
        'Direction indicator • lens return','Quad lamp • lens return','Quad lamp • reflector',
         'Direction indicator • reflector','Quad lamp • formed bowl','Direction indicator • formed bowl',
         'Direction indicator • knurled centre','Direction indicator • diffusion matrix',
         'Brake inlet','Radiator inlet','Intake • dark rebate','Direction indicator • housing','Direction indicator • fluted glass','Quad lamp • housing','Quad lamp • fluted glass','Mirror • shell', 'Mirror • glass', 'Bonnet • composite', 'Upper flank •', 'Flank • flares',
         'Retractable cover', 'Lamp door • recessed frame', 'Nose • moulding', 'Optical housing • glass', 'Coda • rear', 'Ala • transverse',
         'Wing • endplate', 'Lexan • ventilated', 'Clamshell • engine surround', 'Roof • crown',
         'Windshield • curved', 'Side window • safety', 'Sill • inside', 'Bumper • perimeter',
         'Door • upper inlet • inclined', 'Door • brake duct • inclined', 'Intercooler NACA • inclined',
         'Bonnet NACA • inclined', 'Bucket • padded', 'Bucket • carbon shell', 'Seat belt', 'Speedline • face',
         'Front wing • exit well', 'Front wing • rolled outlet', 'Front wing • shadow', 'Front wing • vane',
         'Gills • sloping vanes', 'Gills • collector', 'Quarter gills', 'Rub strip • flank')

TESTS = [
    ('Dead pedal', ('Wheel house', 'Toe board • side', 'P Zero •')),
    ('Pedal • drilling', ('Wheel house', 'Toe board • side', 'Dead pedal')),
    ('Seat belt', ('Restraint • through slot', 'Restraint • lip', 'Bolster • outer welt')),
    ('Belt • web edge', ('Bucket • padded', 'Bucket • carbon shell', 'Bucket • carbon rail', 'Restraint • lip', 'Restraint • through slot')),
    ('Belt • lock slide', ('Bucket • padded', 'Bucket • carbon shell', 'Bucket • moulded')),
    ('Knob legend', ('Gear knob',)),
    ('Handbrake • grip', ('Centre tunnel • flocked', 'Centre tunnel • curved', 'Centre tunnel • trim')),
    ('Brake inlet', ('Radiator inlet', 'Optical housing •', 'Optical seal', 'Bonnet •', 'Splitter •', 'Bumper • perimeter', 'Upper flank •') + LIGHTS),
    ('Radiator inlet', ('Optical housing •', 'Auxiliary •', 'Bonnet •', 'Splitter •', 'Bumper • perimeter') + LIGHTS),
    ('Grille • wire weave', ('Nose • moulding', 'Bumper • perimeter', 'Splitter •', 'Optical housing •', 'Brake inlet', 'Radiator inlet')+LIGHTS),
    ('Intake • dark rebate', ('Optical housing •', 'Bonnet •', 'Nose • moulding', 'Auxiliary •', 'Splitter •', 'Upper flank •')+LIGHTS),
    ('Defroster trace', LIGHTS),
    ('Direction indicator', ('Quad lamp', 'Lamp •', 'Lamp bulb')),

    ('Front wing • vane', ('Front wing • exit well', 'Front wing • shadow', 'Front wing • rolled outlet', 'Front wing • lip')),
    ('Front wing • exit well', ('Flank • flares', 'Upper flank •', 'Arch return', 'P Zero', 'Door • sill',
                                'Carbon • inner door', 'Wheel house')),
    ('Front wing • shadow', ('Flank • flares', 'Upper flank •', 'Arch return', 'P Zero', 'Door • sill',
                             'Carbon • inner door', 'Wheel house')),
    ('Gills • sloping', ('Flank • flares', 'Upper flank •', 'Gills • collector', 'Arch return', 'P Zero',
                         'Wheel house', 'Coda •')),
    ('Quarter gills • inlet', ('Flank • flares', 'Upper flank •', 'Wheel house', 'Ala •', 'P Zero', 'Coda •')),
    ('Flank • flares', ('Bucket • padded', 'Carbon • inner door', 'Side window • safety', 'Door pocket',
                        'Mirror • shell', 'Mirror • glass', 'Lamp • central optic', 'Damper •', 'Interior •')),
    ('Front wing • vane', ('Flank • flares', 'Upper flank •', 'Arch lip', 'Arch return', 'P Zero', 'Bonnet • composite')),
    ('Lexan • louvre', ('Tubular brace', 'Intercooler • end tanks', 'Plenum •', 'Air box •')),
    ('Retractable cover', ('Lamp door • recessed frame', 'Bonnet • composite', 'Optical housing •', 'Optical seal') + LIGHTS),
    ('Lamp door • recessed frame', ('Optical housing •', 'Optical seal') + LIGHTS),
    ('Optical housing • glass', LIGHTS),
    ('Optical housing • depth', LIGHTS),
    ('Optical housing • lining', LIGHTS),
    ('Direction indicator • housing', ('Quad lamp',)),
    ('Bonnet • composite', LIGHTS + ('Mirror • shell',)),
    ('Mirror • shell', ('Mirror • glass', 'Side window • safety', 'Upper flank • rolled', 'Windshield • curved', 'Door • upper inlet', 'Drip seal', 'Bonnet •')),
    ('Bosch • blade', ('Windshield • curved','Bonnet • composite','Roof • crown')),
    ('Wiper • arm', ('Windshield • curved','Bonnet • composite')),
    ('Mirror • glass', ('Side window • safety', 'Upper flank • rolled')),
    ('Mirror • plinth', ('Side window • safety',)),
    ('P Zero •', ('Wheel house', 'Arch lip', 'Arch return', 'Flank •', 'Toe board', 'Damper •', 'Rocker return')),
    ('Door • upper inlet • inclined', ('Carbon • inner door', 'Door pocket', 'B-pillar', 'Air inlet')),
    ('Door • brake duct • inclined', ('Carbon • inner door', 'Door pocket', 'B-pillar', 'Air inlet')),
    ('Side window • safety', ('B-pillar', 'Seat belt', 'Bucket •', 'Instrument •')),
    ('Windshield • curved', ('Dash • flocked', 'Instrument • coaming', 'Instrument • back', 'Gauge •',
                              'Dashboard •', 'Interior mirror • glass', 'Wiper • arm')),
    ('Scuttle • black', ('Dash • flocked', 'Instrument • coaming', 'Dashboard •', 'Instrument • back', 'Gauge •')),
    ('Seat belt', ('Bucket •', 'Carbon • inner door', 'Pillar', 'B-pillar', 'Door • sill', 'Seat runner')),
    ('B-pillar', ('Bucket • padded', 'Bucket • carbon shell', 'Bucket • rolled', 'Bucket • moulded')),
    ('Coda • rear fascia', ('Carello', 'Fog •', 'Rear clamshell • catch', 'Screw')),
    ('Wing • endplate', ('Intercooler NACA', 'Lexan • ventilated')),
    ('Lexan • ventilated', ('Tubular brace', 'Engine • bolt', 'Intercooler •', 'Filter •',
                             'Manifold', 'Plenum •', 'Air box •', 'Rear rail')),
    ('Tubular brace', ('Plenum •', 'Intercooler •', 'Badge • plenum', 'Damper •', 'Air box •')),
]


def design_frame(xyz):
    return np.asarray(xyz, float) * [-1000, 1000, 1000] + [2273, 0, 470]


def read_scene(sc):
    bpy.context.window.scene = sc
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    bounds, groups, counts = {}, Counter(), Counter()
    mats, flags = set(), []
    axles = {}

    def extract(ob, triangles=False):
        ev = ob.evaluated_get(deps)
        m = ev.to_mesh()
        try:
            coords = np.empty((len(m.vertices), 3), 'f')
            m.vertices.foreach_get('co', coords.ravel())
            t = np.asarray(ev.matrix_world)
            verts = design_frame(coords @ t[:3, :3].T + t[:3, 3])
            if not triangles:
                return verts, len(m.polygons)
            m.calc_loop_triangles()
            ix = np.empty((len(m.loop_triangles), 3), 'i')
            m.loop_triangles.foreach_get('vertices', ix.ravel())
            return verts, ix
        finally:
            ev.to_mesh_clear()

    for o in sc.objects:
        group = next((c.name for c in o.users_collection if c.name.startswith('0')), '')
        if not group:
            continue
        if o.name.startswith('Axle   /'):
            axles[o.name] = design_frame(o.matrix_world.translation)
        if o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        v, n = extract(o)
        if not len(v) or not np.isfinite(v).all():
            flags.append(o.name)
            continue
        counts.update(vertices=len(v), polygons=n, objects=1)
        groups[group] += 1
        mats.update(slot.material.name for slot in o.material_slots if slot.material)
        bounds[o.name] = (v.min(0), v.max(0))

    def box(sel):
        all_boxes = np.array([b for k, b in bounds.items() if sel(k)])
        return all_boxes[:, 0].min(0), all_boxes[:, 1].max(0)

    body_lo, body_hi = box(lambda name: not name.startswith('Mirror •'))
    _, w_all, _ = np.subtract(*box(lambda name: True)[::-1])
    length, width, height = body_hi - body_lo
    f = np.array([v for k, v in axles.items() if 'Front' in k])
    r = np.array([v for k, v in axles.items() if 'Rear' in k])
    dims = dict(length=length, body_width=width, height=height,
                width_including_mirrors=w_all, wheelbase=r[:, 0].mean() - f[:, 0].mean(),
                track_front=np.ptp(f[:, 1]), track_rear=np.ptp(r[:, 1]),
                overhang_front=f[:, 0].mean() - body_lo[0],
                overhang_rear=body_hi[0] - r[:, 0].mean())
    dims = {k: round(float(v), 3) for k, v in dims.items()}

    @lru_cache(maxsize=120)
    def bvh(name):
        xyz, ij = extract(sc.objects[name], True)
        return BVHTree.FromPolygons(xyz, ij, all_triangles=True, epsilon=.00001)

    tests, hits = [], []
    for first, others in TESTS:
        ls = [name for name in bounds if name.startswith(first)]
        rs = [name for name in bounds if name.startswith(others)]
        n = 0
        if not ls or not rs:
            flags.append('Missing group for ' + first)
        for left in ls:
            lo1, hi1 = bounds[left]
            for right in rs:
                lo2, hi2 = bounds[right]
                if np.any(lo1 > hi2) or np.any(lo2 > hi1):
                    continue
                n += 1
                pairs = bvh(left).overlap(bvh(right))
                if pairs:
                    hits.append(dict(left=left, right=right, triangle_pairs=len(pairs)))
        tests.append(dict(part=first, against=others, object_pairs=len(ls) * len(rs), mesh_tests=n))
    bvh.cache_clear()
    # Exclude neighbouring triangles, which meet by construction.
    self_tests = {}
    for name in bounds:
        if sc.objects[name].type != 'MESH' or not name.startswith(SKINS):
            continue
        xyz, ix = extract(sc.objects[name], True)
        tree = BVHTree.FromPolygons(xyz, ix, all_triangles=True)
        self_tests[name] = sum(1 for i, j in tree.overlap(tree)
                               if i < j and set(ix[i]).isdisjoint(ix[j]))
    return dict(self_contact_counts=self_tests, evaluated=counts, collections=groups, used_materials=len(mats),
                measured_mm=dims, nominal_mm=NOMINAL, invalid=flags,
                difference_mm={k: round(dims[k] - v, 3) for k, v in NOMINAL.items()},
                fit_checks=tests, intersections=hits,
                mirror_shells=sum(k.startswith('Mirror • shell') for k in bounds),
                rear_window_cutouts=sum(k.startswith('Lexan • louvre') for k in bounds),
                deck_slots=sum(k.startswith('Deck slot • edge') for k in bounds),
                wheel_centres_mm={k: v.round(3).tolist() for k, v in axles.items()})


def surface_tests():
    """Parameter-space seams and physical sections. These are not scan errors."""
    import math
    from shell import (lin, cap, edgeY, corn, side, edgeZ, hood, top,
                       sideY, rocker, sectionW, front_base, back_base)
    from ends import front, rear, lower
    import glazing as gg
    pi = math.pi
    report = {}
    def diff(name, f, t):
        a = [math.dist(*f(i)) for i in t]
        report[name] = dict(samples=len(a), max_mm=round(float(max(a)), 6))
    S = lin(0, 4358, 960)
    T = lin(0, 1, 200)
    diff('Hood to corner', lambda s: (cap(s, edgeY(s)), corn(s, pi * .5)), S)
    diff('Flank to corner', lambda s: (corn(s, 0), side(s, edgeZ(s))), S)
    diff('Front lip to hood', lambda y: (front(y, hood(0, y)), top(0, y)), lin(0, edgeY(0), 195))
    diff('Tail to clamshell', lambda y: (rear(y, hood(4358, y)), top(4358, y)), lin(0, edgeY(4358), 195))
    diff('Front to rocker', lambda x: (side(0, x), front(sideY(0, x), x)), lin(100, edgeZ(0), 91))
    diff('Rear to rocker', lambda x: (side(4358, x), rear(sideY(4358, x), x)), lin(232, edgeZ(4358), 111))
    diff('Lower rear corner', lambda y: (side(4358, rocker(4358)), rear(sideY(4358, rocker(4358)), lower(y))), [sideY(4358, rocker(4358))])
    diff('Window sill', lambda s: (gg.cheek(s, 0, 1), cap(s, sectionW(s))), lin(1490, 3165, 309))
    diff('Cowl to hood', lambda q: (gg.scuttle(q, 0), cap(*front_base(.93 * q + .07 * (math.asin(min(1, q)) / (pi * .5))))), T)
    diff('Cowl to windscreen', lambda q: (gg.scuttle(q, 1), gg.windshield(q, 0)), T)
    diff('Roof front', lambda q: (gg.windshield(q, 1), gg.crown(q, 0)), T)
    diff('Roof rear', lambda q: (gg.crown(q, 1), gg.deck(0, 545 * q)), T)
    diff('Roof to side glass', lambda q: (gg.cheek(gg.crown(1, q)[0], 1, 1), gg.crown(1, q)), T)
    diff('Quarter to side glass', lambda q: (gg.cheek(gg.deck(395 * q, gg.rearY(395 * q))[0], 1, 1), gg.deck(395 * q, gg.rearY(395 * q))), T)
    diff('Engine cover', lambda q: (cap(*back_base(q)), gg.deck(back_base(q)[0] - 2770, back_base(q)[1])), T)

    scans = []
    all_changes = []
    for y in (0, 127, 275, 400, 447, 540, 590, 645, 702, 750, 786, 817, 845, 870):
        points = [top(u, y) for u in range(1461) if y <= edgeY(u)]
        s, _, z = np.asarray(points).T
        if np.min(np.diff(s)) <= 0:
            raise ValueError('Non-monotonic longitudinal station at ' + str(y))
        x = np.arange(max(42, 10 * np.ceil((s.min() + 3) / 10)), 1097 if y < 472 else 1397, 5)
        profile = np.interp(x, s, z)
        secants = np.rad2deg(np.arctan((profile[2:] - profile[:-2]) / 10))
        changes = np.abs(secants[2:] - secants[:-2])
        all_changes.extend(changes.tolist())
        k = np.argmax(changes)
        scans.append(dict(offset_mm=y, station_peak_mm=int(x[k + 2]), samples=len(changes),
                          peak_deg=round(float(changes[k]), 4),
                          p95_deg=round(float(np.percentile(changes, 95)), 4)))
    return dict(model_design_seams=report,
                description='Underlying panel, not insert edges. Change of inclination between consecutive '
                            '10 mm chords in physical longitudinal planes, sampled every 5 mm.',
                foredeck=scans, samples=len(all_changes),
                peak_deg=round(max(all_changes), 4),
                p95_deg=round(float(np.percentile(all_changes, 95)), 4))


def main():
    sc = sorted(bpy.data.scenes, key=lambda stage: stage.name)
    data = read_scene(sc[0])
    data['blender'] = bpy.app.version_string
    data['file'] = Path(bpy.data.filepath).name
    data['scenes'] = {s.name: s.camera.name if s.camera else None for s in sc}
    data['units'] = sc[0].unit_settings.system
    data['scale'] = sc[0].unit_settings.scale_length
    data['cameras'] = sorted(o.name for o in bpy.data.objects if o.type == 'CAMERA'
                             and not any(c.name.startswith('99') for c in o.users_collection))
    data['assets'] = {im.name: dict(packed=bool(im.packed_file), size=list(im.size))
                      for im in bpy.data.images if im.type not in ('RENDER_RESULT', 'COMPOSITING')
                      and im.name not in ('Viewer Node', 'Render Result')}
    data['unpacked_images'] = [k for k, v in data['assets'].items() if not v['packed']]
    data['external_fonts'] = [f.name for f in bpy.data.fonts if f.users and f.filepath and
                              not f.filepath.startswith('<') and not f.packed_file]
    data['embedded_texts'] = sorted(t.name for t in bpy.data.texts)
    data['source_collections'] = {c.name: dict(objects=len(c.objects), hidden=c.hide_render and c.hide_viewport)
                                  for c in sc[0].collection.children if c.name.startswith('99')}
    data['design_check'] = surface_tests()
    data['check_summary'] = dict(
        valid_meshes=not data['invalid'],
        four_scenes=list(data['scenes'].values()) == ['Poster', 'Workshop', 'Strada', 'Sera'],
        local_assets=not (data['unpacked_images'] or data['external_fonts']),
        dimensions_match_to_mm=max(abs(x) for x in data['difference_mm'].values()) < .5,
        source_hidden=any(item['hidden'] and item['objects'] == 46 for item in data['source_collections'].values()),
        feature_counts=(data['rear_window_cutouts'] == 11 and data['deck_slots'] == 6 and data['mirror_shells'] == 2),
        selected_pairs_separate=not data['intersections'],
        skins_unfolded=bool(data['self_contact_counts']) and not any(data['self_contact_counts'].values()),
        analytic_edges_match=all(x['max_mm'] < .01 for x in data['design_check']['model_design_seams'].values())
    )
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Report', OUTPUT)
    print('Dimensions in mm', data['measured_mm'])
    print('Non-contact group tests', len(data['fit_checks']), 'intersections', data['intersections'][:12])
    print('Measured', data['evaluated'], 'in', len(data['scenes']), 'scenes')
    print('Design sections, peak and p95 (degrees)', data['design_check']['peak_deg'], data['design_check']['p95_deg'])
    print('Summary', data['check_summary'])
    if os.getenv('STRICT') == '1' and not all(data['check_summary'].values()):
        raise AssertionError('One or more inspections failed. See report for details.')


if __name__ == '__main__':
    main()
