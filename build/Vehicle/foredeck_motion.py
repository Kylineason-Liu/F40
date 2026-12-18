"""Moving comparison of the two actual F40 bodies using an identical camera and studio.
Run with Blender -b -Y assets/F40_Stradale.blend -P foredeck_motion.py.
Modes SIDE=old, SIDE=new. TEST=1 renders a sparse set of camera checks.
This routine does not save Blender changes. Render files go to Motion or OUT.
"""
from pathlib import Path
from math import sin, cos, radians, pi
import sys, os, bpy
from mathutils import Vector

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import render
import studio
from forge import position
from shell import fair_knots

ACT = 168
TOTAL = 264
CAMERA_PATH = [
    (0,   87, .6, 152,  1.81, 788, 751, 495),
    (.17, 79, 5, 126,  1.92, 754, 713, 494),
    (.34, 64, 11, 104, 2.16, 700, 550, 482),
    (.51, 52, 18,  94, 2.4, 606, 311, 481),
    (.7,  37, 25,  88, 2.54, 536, 100, 490),
    (.88, 19, 29,  86, 2.48, 558,  26, 496),
    (1.,   1, 28,  85, 2.41, 572,   0, 505)]
CURVES = [fair_knots(*[(a[0], a[i]) for a in CAMERA_PATH]) for i in range(1, 8)]


def shot(frame):
    if frame < ACT:
        t = (1 - cos(pi * frame / (ACT - 1))) * .5
    else:
        t = 1. - .70 * (1 - cos(pi * (frame - ACT) / (TOTAL - ACT - 1))) * .5
    return tuple(f(t) for f in CURVES)


def import_old(base):
    # Replace the car, keeping the lights, floor, world and camera unchanged.
    names = ('01', '02', '03', '04', '05', '06', '07', '08')
    path = BASE.parents[1] / 'assets' / 'Source' / 'Before_Foredeck.blend'
    original_red = bpy.data.materials['red']
    for c in list(base.collection.children):
        if c.name.startswith(names):
            c.hide_render = True
    with bpy.data.libraries.load(str(path), link=False) as (lib, append):
        append.collections = [k for k in lib.collections if k.startswith(names)]
    old_red = None
    for c in append.collections:
        base.collection.children.link(c)
        if c.name.startswith('01'):
            old_red = next(o for o in c.objects if o.name.startswith('Bonnet • composite')).data.materials[0]
        group = bpy.data.collections.get('Light links   /   F40 body and fittings')
        if group:
            group.children.link(c)
        if c.name.startswith('04'):
            link = bpy.data.collections.get('Light links   /   Speedline')
            if link:
                link.children.link(c)
    if old_red and old_red != original_red:
        old_red.user_remap(original_red)
    bpy.context.view_layer.update()


def move(camera, frame):
    az, al, lens, span, x, y, z = shot(frame)
    a, b = radians(az), radians(al)
    v = Vector((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
    camera.location = position((x, y, z)) + v * (span * lens / 36.)
    camera.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = lens


def main():
    sc = sorted(bpy.data.scenes, key=lambda x:x.name)[0]
    render.select_scene(sc)
    side = os.getenv('SIDE', 'new')
    if side not in ('old', 'new'):
        raise ValueError(side)
    if side == 'old':
        import_old(sc)
    output = BASE / os.getenv('OUT', 'Motion') / side
    output.mkdir(parents=True, exist_ok=True)
    lens = bpy.data.cameras.new('Inspection lens')
    lens.sensor_width = 36.
    lens.clip_start = .015
    lens.clip_end = 210.
    camera = bpy.data.objects.new('Inspection dolly', lens)
    sc.collection.objects.link(camera)
    sc.camera = camera
    sc.render.image_settings.file_format = 'PNG'
    sc.render.resolution_percentage = 100
    sc.render.resolution_x = int(os.getenv('W','928'))
    sc.render.resolution_y = round(sc.render.resolution_x * .625)
    sc.render.use_persistent_data = True
    sc.cycles.samples = int(os.getenv('SPP', '10'))
    sc.cycles.use_denoising = True
    sc.cycles.seed = 27
    sc.cycles.use_animated_seed = False
    sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 5
    if os.getenv('DEVICE') == 'METAL':
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'METAL'
        p.refresh_devices()
        if any(d.type == 'METAL' for d in p.devices):
            for d in p.devices:
                d.use = d.type == 'METAL'
            sc.cycles.device = 'GPU'
    frames = range(int(os.getenv('START',0)), int(os.getenv('STOP',TOTAL)))
    if os.getenv('TEST'):
        frames = [0, 38, 70, 93, 123, 167, 168, 229, 263]
    stripes = False
    for i in frames:
        file = output / ('F%03d.png' % i)
        if os.getenv('RESUME') and file.exists():
            continue
        if i >= ACT and not stripes:
            os.environ['PANELS_ONLY'] = '1'
            render.reflected_bands(sc, 1)
            sc.cycles.samples = max(3, sc.cycles.samples//2)
            sc.cycles.max_bounces = 2
            stripes = True
        move(camera, i)
        sc.render.filepath = str(file)
        bpy.ops.render.render(write_still=True)
    print('Complete', side, output)


if __name__ == '__main__':
    main()
