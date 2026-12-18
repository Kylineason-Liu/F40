"""Continuous closed-headlamp inspection. The body and studio stay fixed.
The view crosses the centreline from the right-hand cover to the left.
Run from the project root with Blender -b -Y assets/F40_Stradale.blend
--python-exit-code 1 -P Tools/headlamp_motion.py. TEST=1 renders key poses.
The script creates a temporary camera and never saves the Blender project.
"""
import os, sys, json, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import render
from forge import position

N = int(os.getenv('N','216'))
WIDTH = int(os.getenv('W','1280'))
if N<3 or WIDTH<64 or WIDTH%16:
    raise ValueError('Choose N>=3, W>=64, W divisible by 16')
def ease(x):
    return x*x*x*(10.-15.*x+6.*x*x)
def view(index):
    # Smooth crossing at near-vertical incidence. Avoid the pole of the
    # up-vector construction by retaining a small forward component.
    t = 2.*index/(N-1)-1.
    d = min(abs(t),1.)
    sweep = ease(d)
    bias = math.copysign(sweep,t)
    azimuth = 34.*bias
    elevation = 89.3 - 67.8*sweep
    span = 2.145 - 1.402*sweep
    lens = 149. - 46.*sweep
    centre = (463.+30.*sweep, 684.*bias, 512.+29.*sweep)
    return (azimuth, elevation, span, lens, centre)

def pose(camera,index):
    az,el,span,lens,centre=view(index)
    a,b=math.radians(az),math.radians(el)
    v=Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))
    camera.location=position(centre)+v*(span*lens/36.)
    camera.rotation_mode='QUATERNION'
    camera.rotation_quaternion=(-v).to_track_quat('-Z','Y')
    camera.data.lens=lens
    return [az,el,span,lens,*centre]

def rings(scene):
    paths=[]
    for s in ('','.001'):
        ob=scene.objects['Retractable cover'+s]
        n=ob['Boundary samples']
        pts=[ob.matrix_world@v.co for v in ob.data.vertices[:n]]
        paths.append(np.c_[np.array(pts),np.ones(n)])
    return paths

def highlight(scene):
    """Reuse a feathered strip of the studio diffusion fabric for the inspection shot."""
    template=scene.objects['Silk • skyline']
    for j,(x,angle,width,level) in enumerate([(1.38,76.,.98,10.),(2.25,78.,.235,5.4)]):
        ob=template.copy()
        ob.name='Light tent / headlamps '+str(j)
        ob.data=template.data.copy()
        silk=template.active_material.copy()
        ob.data.materials[0]=silk
        source=next(k for k in silk.node_tree.nodes if k.type=='EMISSION')
        source.inputs[1].default_value=level
        ob.location=(x,0.,3.14)
        ob.rotation_euler=(math.pi,0.,math.radians(angle))
        ob.dimensions=(4.52,width,0.)
        scene.collection.objects.link(ob)


def main():
    sc=sorted(bpy.data.scenes,key=lambda scene:scene.name)[0]
    render.select_scene(sc)
    if not os.getenv("NO_CARD"):
        highlight(sc)
    bpy.context.view_layer.update()
    camera=bpy.data.objects.new('Headlamp traverse',bpy.data.cameras.new('Headlamp lens'))
    camera.data.sensor_width=36.
    camera.data.clip_start=.02
    camera.data.clip_end=100.
    sc.collection.objects.link(camera)
    sc.camera=camera
    sc.render.resolution_x=WIDTH
    sc.render.resolution_y=round(WIDTH*.625)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_persistent_data=True
    sc.render.fps=24
    sc.cycles.device='CPU'
    sc.cycles.seed=23
    sc.cycles.samples=int(os.getenv('SPP','14'))
    sc.cycles.max_bounces=6
    sc.cycles.use_animated_seed=False
    sc.cycles.use_denoising=True
    if os.getenv('DEVICE')=='METAL':
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='METAL'
        p.refresh_devices()
        if any(d.type=='METAL' for d in p.devices):
            for dev in p.devices:
                dev.use=dev.type=='METAL'
            sc.cycles.device='GPU'
    out=ROOT/os.getenv('OUT','Motion/Headlamps')
    out.mkdir(parents=True,exist_ok=True)
    if os.getenv('MEASURE'):
        contours=rings(sc)
        rows=[]
        for i in range(N):
            values=pose(camera,i)
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            mat=np.array(camera.calc_matrix_camera(dg,x=sc.render.resolution_x,y=sc.render.resolution_y)@camera.matrix_world.inverted())
            bounds=[]
            for contour in contours:
                p=contour@mat.T
                q=p[:,:2]/p[:,3:]*.5+.5
                bounds.append(np.round(np.r_[q.min(axis=0),q.max(axis=0)],6).tolist())
            rows.append({'frame':i,'view':values,'bounds':bounds})
        (out/'poses.json').write_text(json.dumps(rows,indent=1)+'\n')
        if os.getenv('MEASURE')=='only':
            return
    frames=range(int(os.getenv('START','0')),int(os.getenv('STOP',str(N))))
    if os.getenv('TEST'):
        frames=sorted({round((N-1)*j/10) for j in range(11)})
    for i in frames:
        path=out/('L%04d.png'%i)
        if os.getenv('RESUME')and path.exists():
            continue
        pose(camera,i)
        sc.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
