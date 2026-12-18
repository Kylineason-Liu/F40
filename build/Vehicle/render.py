"""Render stills from an existing F40 project, or make the numbered orbit frames.
Example (macOS):
    W=1920 SPP=48 VIEWS="Poster Tail" /Applications/Blender.app/Contents/MacOS/Blender \
        -b -Y ../../assets/F40_Stradale.blend --python-exit-code 1 -P render.py
"""
from pathlib import Path
import bpy
import os
import sys
from math import cos, sin, radians, tau
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import studio


def orbit_framing(scene, elevation, radius=10.75):
    """Evaluate the actual car at 2.5-degree intervals, smooth the framing
    around the full circle, and keep the horizon and the ground contact.
    Filter the camera only. No vertices on the car are moved by this routine.
    """
    import numpy as np
    support = []
    ab = ('Bonnet • composite', 'Upper flank •', 'Flank • flares', 'Wing • endplate',
          'Ala • transverse', 'Mirror • shell', 'Splitter •', 'Roof • crown', 'Coda • rear',
          'Nose • moulding', 'P Zero •', 'Rocker return', 'Diffuser • radiused',
          'Windshield • curved', 'Clamshell • engine', 'Crown • upper radius')
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in scene.objects:
        if ob.type not in ('MESH', 'CURVE') or not ob.name.startswith(ab):
            continue
        ev = ob.evaluated_get(deps)
        mesh = ev.to_mesh()
        coords = np.empty((len(mesh.vertices), 3), 'f')
        mesh.vertices.foreach_get('co', coords.ravel())
        m = np.asarray(ev.matrix_world)
        support.append(coords @ m[:3, :3].T + m[:3, 3])
        ev.to_mesh_clear()
    cloud = np.concatenate(support)
    # Keep one representative per 12 mm cell for this lens estimate.
    bins = np.rint(cloud / .012).astype(np.int64)
    ix = np.unique(bins[:, 0] * 1048576 + bins[:, 1] * 1024 + bins[:, 2], return_index=True)[1]
    cloud = cloud[ix]
    center = np.array([.094, 0., .031])
    azimuth = np.linspace(0, tau, 144, endpoint=False)
    c, s = cos(elevation), sin(elevation)
    parameters = []
    for t in azimuth:
        x, y = cos(t), sin(t)
        rot = np.array([[-y, x, 0], [-s * x, -s * y, c], [-c * x, -c * y, -s]])
        cam = (cloud - center) @ rot.T
        xy = cam[:, :2] * radius / (radius + cam[:, 2:])
        low, high = xy.min(0), xy.max(0)
        middle = (low + high) * .5
        dx, dy = high - low
        span = max(dx / .845, dy / (.625 * .835), 3.28 + 2.12 * y * y + .57 * sin(2 * t)**2)
        parameters.append([span, *middle])
    values = np.array(parameters)
    weights = np.exp(-.5 * (np.arange(-10, 11) / 3.34)**2)
    smooth = sum(v * np.roll(values, j - 10, axis=0) for j, v in enumerate(weights / weights.sum()))
    def at(t):
        a = (t / tau%1) * len(smooth)
        i, blend = int(a), a - int(a)
        return (1 - blend) * smooth[i%len(smooth)] + blend * smooth[(i + 1)%len(smooth)]
    return Vector(center), at


def orbit(count):
    """Move the camera rather than the car so the reflection field stays in world space."""
    keys = []
    scene = bpy.context.scene
    elev = radians(float(os.getenv('ELEVATION', '11.5')))
    radius = 10.75
    target, framing = orbit_framing(scene, elev, radius)
    for index in range(count):
        angle = tau * index / count
        ray = Vector((cos(angle) * cos(elev), sin(angle) * cos(elev), sin(elev)))
        span, dx, dy = framing(angle)
        lens = bpy.data.cameras.new('Orbit')
        lens.lens = 36 * radius / span
        lens.shift_x = dx / span
        lens.shift_y = dy / span
        lens.clip_start = .01
        lens.clip_end = 250
        camera = bpy.data.objects.new('Q%03d' % index, lens)
        scene.collection.objects.link(camera)
        camera.location = target + ray * radius
        camera.rotation_euler = (-ray).to_track_quat('-Z', 'Y').to_euler()
        studio.cameras[camera.name] = camera
        keys.append(camera.name)
    return keys


def select_scene(sc):
    bpy.context.window.scene = sc
    bpy.context.view_layer.update()
    studio.scene = sc
    studio.cameras.clear()
    studio.cameras.update({o.name: o for o in sc.objects if o.type == 'CAMERA'
                            and not any(c.name.startswith('99') for c in o.users_collection)})


def reflected_bands(base, axis):
    """Study paint normals with a periodic environment in this render only."""
    directions = {1: (.79, .15, .4), 2: (-.215, .998, .063), 3: (.08, -.11, .974)}
    mat = bpy.data.materials['red']
    graph = mat.node_tree
    graph.nodes.clear()
    n = graph.nodes.new
    link = graph.links.new
    geom = n('ShaderNodeNewGeometry')
    reflected = n('ShaderNodeVectorMath')
    reflected.operation = 'REFLECT'
    link(geom.outputs['Incoming'], reflected.inputs[0])
    link(geom.outputs['Normal'], reflected.inputs[1])
    proj = n('ShaderNodeVectorMath')
    proj.operation = 'DOT_PRODUCT'
    proj.inputs[1].default_value = directions[axis]
    link(reflected.outputs[0], proj.inputs[0])
    frequency = n('ShaderNodeMath')
    frequency.operation = 'MULTIPLY'
    frequency.inputs[1].default_value = 54
    link(proj.outputs['Value'], frequency.inputs[0])
    bands = n('ShaderNodeMath')
    bands.operation = 'SINE'
    link(frequency.outputs[0], bands.inputs[0])
    scale = n('ShaderNodeMath')
    scale.operation = 'MULTIPLY_ADD'
    scale.inputs[1].default_value = .5
    scale.inputs[2].default_value = .5
    link(bands.outputs[0], scale.inputs[0])
    pal = n('ShaderNodeValToRGB')
    link(scale.outputs[0], pal.inputs[0])
    for element, col, stop in zip(pal.color_ramp.elements, [(.078, .102, .141, 1), (1.91, 2.2, 2.5, 1)], [.552, .844]):
        element.color = col
        element.position = stop
    shader = n('ShaderNodeEmission')
    link(pal.outputs[0], shader.inputs[0])
    link(shader.outputs[0], n('ShaderNodeOutputMaterial').inputs[0])
    base.cycles.use_denoising = False
    if os.getenv('PANELS_ONLY') == '1':
        keep = ('Bonnet • composite', 'Upper flank •', 'Flank • flares', 'Retractable cover', 'Lamp door • recessed frame',
              'Nose • moulding', 'Brake inlet', 'Radiator inlet', 'Bumper •', 'Optical housing • glass', 'Door •', 'Arch return')
        for ob in base.objects:
            if ob.type not in ('MESH', 'CURVE', 'FONT'):
                continue
            if not ob.name.startswith(keep):
                ob.hide_render = True
            if ob.name.startswith('Optical housing • glass'):
                ob.data.materials[0] = mat


def main():
    """Select each camera's own scene, preserving the four light setups."""
    stages = sorted(bpy.data.scenes, key=lambda x: x.name)
    base = stages[0]
    select_scene(base)
    os.environ.setdefault('W', '1920')
    os.environ.setdefault('SPP', '48')
    os.environ.setdefault('OUT', '../../output/Views')
    wanted = os.getenv('VIEWS', 'Poster Tail Driver').split()
    if os.getenv('STRIPES'):
        reflected_bands(base, int(os.getenv('STRIPES')))
        if os.environ['OUT'] == '../../output/Views':
            os.environ['OUT'] = '../../output/Checks/Stripes'
    if os.getenv('ORBIT'):
        count = int(os.environ['ORBIT'])
        if count < 2:
            raise ValueError('An orbit needs at least two frames.')
        keys = orbit(count)
        lo = int(os.getenv('START', '0'))
        hi = int(os.getenv('STOP', str(count)))
        wanted = keys[lo:hi]
    if os.getenv('BEFORE') == '1':
        stages = [base]
        for coll in base.collection.children:
            visible = coll.name[:2] in ('90', '91', '99')
            coll.hide_viewport = coll.hide_render = not visible
            if coll.name.startswith('99'):
                for ob in coll.objects:
                    if ob.type == 'LIGHT':
                        ob.hide_render = True
        bpy.context.view_layer.update()
    available = {}
    for sc in stages:
        for ob in sc.objects:
            if ob.type == 'CAMERA' and not any(c.name.startswith('99') for c in ob.users_collection):
                available.setdefault(ob.name, sc)
    if os.getenv('LIST') == '1':
        for sc in stages:
            print(sc.name, ' '.join(sorted(k for k, v in available.items() if v == sc)))
        return
    bad = set(wanted).difference(available)
    if bad:
        raise KeyError('Unknown camera(s) ' + ', '.join(sorted(bad)))
    if not wanted:
        raise ValueError('No views in the requested range.')
    for sc in stages:
        keys = [key for key in wanted if available[key] == sc]
        if not keys:
            continue
        select_scene(sc)
        print('Rendering', sc.name, keys, flush=True)
        os.environ['VIEWS'] = ' '.join(keys)
        studio.render()
    print('Done', len(wanted), 'views', flush=True)


if __name__ == '__main__':
    main()
