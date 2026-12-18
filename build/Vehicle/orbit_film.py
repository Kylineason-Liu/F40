"""One continuous inspection orbit. Use Blender 5.3 in background mode.
The car, surfaces, world and lights stay fixed. Only the camera moves.
Example: SAVE=Orbit_camera.blend blender -b -Y assets/F40_Stradale.blend -P orbit_film.py
Use FILM=1 to write frames, or TEST=1 for 12 samples. No file is overwritten
unless requested. START and STOP are zero-based, STOP exclusive.
"""
import json
from math import sin, cos, pi, tau, radians, degrees
from pathlib import Path
import os
import sys
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from render import select_scene

def periodic(values, t):
    """Periodic interpolating cubic, with matching derivatives through frame zero."""
    n = len(values)
    values = np.asarray(values)
    mat = np.eye(n)
    lhs = 4.0 * mat + np.roll(mat, 1, axis=0) + np.roll(mat, -1, axis=0)
    rhs = 6 * (np.roll(values, 1) + np.roll(values, -1) - 2.0 * values)
    second = np.linalg.solve(lhs, rhs)
    pos = t * n
    a = np.floor(pos).astype(int) % n
    b = (a+1) % n
    f = pos - np.floor(pos)
    g = 1. - f
    return values[a] * g + values[b] * f + ((g**3-g)*second[a] + (f**3-f)*second[b])/6.


def support(sc):
    dependency = bpy.context.evaluated_depsgraph_get()
    points = []
    for ob in sc.objects:
        if ob.type not in {'CURVE','MESH'} or ob.hide_render:
            continue
        if not any(c.name.startswith(('01','02','03','04','05','06')) for c in ob.users_collection):
            continue
        ev = ob.evaluated_get(dependency)
        m = ev.to_mesh()
        v = np.empty((len(m.vertices),3),np.float32)
        m.vertices.foreach_get('co',v.ravel())
        mt = np.asarray(ev.matrix_world)
        points.append(v @ mt[:3,:3].T + mt[:3,3])
        ev.to_mesh_clear()
    cloud = np.concatenate(points)
    cells = np.rint(cloud/.016).astype('int64')
    chosen = np.unique(cells[:,0]*1048576 + cells[:,1]*1024 + cells[:,2],return_index=True)[1]
    return cloud[chosen]


def path(sc, count, ratio):
    # The front and rear have the greatest change of apparent width per
    # degree of azimuth. Move a little more slowly through those views.
    t = np.arange(count,dtype=float)/count
    az = radians(51) - tau*t
    az = az - .095*np.sin(2*az)
    alt = np.radians(periodic([10.5,3.4,8.4,26.,30.5,13.7,5.5,1.45],t))
    target = np.array([.094,0.,.039])
    cloud = support(sc)-target
    values = []
    radius = 11.1
    for a, e in zip(az,alt):
        x,y = cos(a),sin(a)
        c,s = cos(e),sin(e)
        # Camera right, up, and view direction
        rotation = np.array([[-y,x,0],[-s*x,-s*y,c],[-c*x,-c*y,-s]])
        camera = cloud @ rotation.T
        xy = camera[:,:2]*radius/(radius+camera[:,2:])
        lo,hi = xy.min(axis=0),xy.max(axis=0)
        dx,dy = hi-lo
        span = max(dx/.845,dy/(.822*ratio), 3.02 + 2.28*y*y)
        values.append([span,*((lo+hi)/2)])
    controls = np.asarray(values)
    # Smooth framing over a closed path, without changing the shape of the car.
    half = max(3,round(count*.055))
    k = np.arange(-half,half+1)
    bell = np.exp(-.5*(k/(half*.43))**2)
    controls = sum(w*np.roll(controls,i,axis=0) for w,i in zip(bell/sum(bell),k))
    controls[:,0] *= 1.015
    return az,alt,target,radius,controls


def install(sc, n=360, ratio=9/16, workspace=False):
    """Add the path without moving the car or changing the studio render camera."""
    old = sc.objects.get('Orbit_F40')
    if old and old.get('inspection_camera'):
        if old.get('duration_frames') == n and abs(ratio-9/16)<1e-7:
            a,e,_,_,_ = path(sc,n,ratio)
            return old,a,e
        bpy.data.objects.remove(old,do_unlink=True)
    a,e,center,radius,controls = path(sc,n,ratio)
    lens = bpy.data.cameras.new('F40  /  sweep')
    lens.type = 'PERSP'
    lens.sensor_width,lens.clip_start,lens.clip_end = 36.,.01,210.
    lens.sensor_fit = 'HORIZONTAL'
    camera = bpy.data.objects.new('Orbit_F40',lens)
    camera['inspection_camera'] = True
    camera['duration_frames'] = n
    cameras = next((c for c in sc.collection.children if c.name.startswith('91')),sc.collection)
    cameras.objects.link(camera)
    for i in range(n+1):
        j = i % n
        u,v = a[j],e[j]
        ray = np.array((cos(u)*cos(v),sin(u)*cos(v),sin(v)))
        span,dx,dy = controls[j]
        lens.lens,lens.shift_x,lens.shift_y = 36*radius/span, dx/span, dy/span
        camera.location = Vector(center+radius*ray)
        camera.rotation_euler = (pi/2-v,0.,u+pi/2-(tau if i==n else 0.))
        for obj,attrs in ((camera,['location','rotation_euler']),(lens,['lens','shift_x','shift_y'])):
            for attr in attrs:obj.keyframe_insert(data_path=attr,frame=i+1)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    if workspace:
        sc.frame_start, sc.frame_end = 1,n
        sc.render.fps = 24
        sc.render.fps_base = 1.
        screen = bpy.data.screens.get('Animation')
        if screen:
            panes = sorted((area for area in screen.areas if area.type=='VIEW_3D'),
                           key=lambda area:area.width,reverse=True)
            for j,area in enumerate(panes):
                sp = area.spaces.active
                sp.use_local_camera = True
                sp.camera = camera if j==0 else sc.camera
                sp.region_3d.view_perspective = 'CAMERA'
                sp.region_3d.view_camera_zoom = 20 if j==0 else 13
                sp.region_3d.view_camera_offset = (0,0)
                sp.overlay.show_overlays = False
                sp.show_gizmo = False
    return camera,a,e


def main():
    sc = sorted(bpy.data.scenes,key=lambda s:s.name)[0]
    select_scene(sc)
    n = int(os.getenv('N','360'))
    width = int(os.getenv('W','1600'))
    height = 2*round(width*(9/16)*.5)
    assert n>=24 and width>=128
    camera,a,e=install(sc,n,height/width)
    lens=camera.data
    sc.camera = camera
    sc.frame_start,sc.frame_end = 1,n
    sc.render.resolution_x,sc.render.resolution_y = width,height
    sc.render.resolution_percentage = 100
    sc.render.fps = int(os.getenv('FPS','24'))
    sc.render.fps_base = 1.
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.use_persistent_data = True
    sc.cycles.seed = 24
    sc.cycles.use_animated_seed = False
    sc.cycles.use_denoising = True
    sc.cycles.samples = int(os.getenv('SPP','24'))
    sc.cycles.max_bounces = 6
    sc.render.use_motion_blur = False
    sc.render.filepath = '//Motion/Orbit/S'
    sc.frame_set(1)
    bpy.context.view_layer.update()
    print('Camera',n,'frames, elevation',np.degrees(e).min(),np.degrees(e).max(),flush=True)
    if os.getenv('SAVE'):
        dest = ROOT/os.environ['SAVE']
        if dest.exists():
            raise FileExistsError('Use a new file for the animation.')
        dest.parent.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    if not any(os.getenv(k)=='1' for k in ('FILM','TEST','MEASURE')):
        return
    out = ROOT/os.getenv('OUT','Motion/Orbit')
    out.mkdir(exist_ok=True,parents=True)
    if os.getenv('MEASURE')=='1':
        dep = bpy.context.evaluated_depsgraph_get()
        log = []
        for i in range(n+1):
            sc.frame_set(i+1)
            proj = camera.calc_matrix_camera(dep,x=width,y=height) @ camera.matrix_world.inverted()
            log.append(dict(frame=i+1,azimuth=degrees(a[i%n])%360,elevation=degrees(e[i%n]),lens=float(lens.lens),matrix=np.array(proj).tolist()))
        (out/'cameras.json').write_text(json.dumps(log,indent=1))
    if os.getenv('FILM')!='1' and os.getenv('TEST')!='1':return
    sc.cycles.device='CPU'
    if os.getenv('DEVICE')=='METAL':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        if any(d.type=='METAL' for d in prefs.devices):
            for d in prefs.devices:d.use=(d.type=='METAL')
            sc.cycles.device='GPU'
    seq = range(int(os.getenv('START','0')),int(os.getenv('STOP',str(n))))
    if os.getenv('TEST')=='1':seq = [round(j*n/12) for j in range(12)]
    for i in seq:
        if not 0<=i<n:raise IndexError(i)
        file=out/('S%04d.png'%i)
        if os.getenv('RESUME')=='1' and file.exists():continue
        sc.frame_set(i+1)
        sc.render.filepath=str(file)
        bpy.ops.render.render(write_still=True)
    print('Finished',len(seq),'samples',flush=True)


if __name__=='__main__':
    main()
