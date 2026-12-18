"""Film the fixed lamps and the three front inlets from the delivered mesh.
The model, lights, geometry and materials are unchanged. The two continuous
takes have 120 and 168 frames at 24 fps. Frames are numbered from zero.
Run Blender in background with -P Tools/front_motion.py. Set TEST=1 for a
few key poses, or use START / STOP (exclusive) for part of either camera move.
No scene changes are saved. W is a multiple of 16, OUT may be absolute.
"""
import math
import sys
import os
import json
import bpy
from mathutils import Matrix, Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from forge import position
from render import select_scene

LAMP = 120
TOTAL = 288
FRAMERATE = 24


def ease(t):
    t = min(1., max(0., t))
    return (.5 - .5 * math.cos(math.pi*t))


def view(index):
    if index < LAMP:
        t = index/(LAMP-1.)
        u = ease(t)
        # Start with the exact orthographic plan camera. Stay parallel
        # throughout the move to avoid an abrupt lens change at the pole.
        a = 29.5*ease(t) - 10.8*math.sin(t*math.pi)
        b = 90. - 75.*u
        span = .531 + .078*u - .025*math.sin(math.pi*t)
        target = (252.-28.*u,684.-27.*u,451.-43.*u)
        return a,b,span,4.,target,'ORTHO'
    t = (index-LAMP)/(TOTAL-LAMP-1.)
    dolly = ease(t/.61)
    orbit = ease((t-.23)/.77)
    # Move towards the near return, then hold it as the view approaches
    # a side elevation. Use a longer lens to read the near-profile contour.
    a = 89.35*orbit
    b = 9.2*math.sin(math.pi*orbit)+1.24*orbit
    span = 2.296-1.458*dolly+.068*orbit
    target = (190.-68.*dolly+95.*orbit,552.*dolly+44.*orbit,412.-116.*dolly+33.*orbit)
    radius = 12.90-9.27*dolly+17.8*ease((orbit-.46)/.54)
    return a,b,span,radius,target,'PERSP'


def pose(camera, index):
    az,el,span,radius,target,kind=view(index)
    a,b = math.radians(az),math.radians(el)
    c,s = math.cos(a),math.sin(a)
    axis = Vector((c*math.cos(b),s*math.cos(b),math.sin(b)))
    right = Vector((-s,c,0))
    up = axis.cross(right)
    camera.rotation_mode='QUATERNION'
    camera.rotation_quaternion=Matrix((right,up,axis)).transposed().to_quaternion()
    camera.location=position(target)+axis*radius
    camera.data.type=kind
    camera.data.ortho_scale=span
    camera.data.lens=36.*radius/span
    return dict(frame=index,azimuth=az,elevation=el,span=span,radius=radius,aim_mm=target,projection=kind)


def main():
    scene=sorted(bpy.data.scenes,key=lambda s:s.name)[0]
    select_scene(scene)
    lens=bpy.data.cameras.new('Atelier • inspection lens')
    lens.sensor_width=36.
    lens.clip_start=.01
    lens.clip_end=250.
    cam=bpy.data.objects.new('Front sweep',lens)
    scene.collection.objects.link(cam)
    scene.camera=cam
    out=ROOT/os.getenv('OUT','Renders/FrontMotion')
    out.mkdir(exist_ok=True,parents=True)
    start=int(os.getenv('START','0'))
    stop=int(os.getenv('STOP',str(TOTAL)))
    w=int(os.getenv('W','1600'))
    if w<128 or w%16 or not 0<=start<stop<=TOTAL:
        raise ValueError('Invalid width or frame range')
    scene.render.resolution_x=w
    scene.render.resolution_y=w*5//8
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.use_file_extension=True
    scene.render.fps=FRAMERATE
    scene.cycles.samples=int(os.getenv('SPP','28'))
    scene.render.use_persistent_data=True
    scene.cycles.use_animated_seed=False
    if os.getenv('DEVICE','METAL')=='METAL':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type='METAL'
            prefs.refresh_devices()
            if any(d.type=='METAL' for d in prefs.devices):
                for d in prefs.devices:d.use=d.type=='METAL'
                scene.cycles.device='GPU'
        except Exception as exc:
            print('Metal not available',exc)
    frames=range(start,stop)
    if os.getenv('TEST')=='1':frames=(0,20,40,60,80,100,119,120,148,169,188,211,232,256,270,287)
    data=dict(fps=FRAMERATE,cut_at=LAMP,model=Path(bpy.data.filepath).name,poses=[pose(cam,i) for i in range(TOTAL)])
    (out/'motion.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print('Two shots',w,scene.cycles.samples,scene.cycles.device,flush=True)
    for i in frames:
        path=out/('F%03d.png'%i)
        if os.getenv('RESUME')=='1' and path.is_file() and path.stat().st_size>2000:
            continue
        pose(cam,i)
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
    print('Finished',len(frames),'frames',flush=True)


if __name__=='__main__':main()
