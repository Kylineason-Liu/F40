"""Read the generated fixed optics and nose directly from a .blend, without
editing it. Angles are width/height chords on the pressed lens, not a light
distribution or an estimate of alignment on the original car. All distances
are design mm. Only inputs with the named parts and original loop order apply.
"""
import bpy
from pathlib import Path
import numpy as np
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import os, json

scene = sorted(bpy.data.scenes,key=lambda s:s.name)[0]
bpy.context.window.scene = scene
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
dest = Path(__file__).resolve().parents[1]/os.getenv('NOSE_REPORT','Renders/front.json')
dest.parent.mkdir(parents=True,exist_ok=True)


def points(ob, with_tri=False):
    ev = ob.evaluated_get(deps)
    geom = ev.to_mesh()
    try:
        arr = np.empty((len(geom.vertices),3),'f')
        geom.vertices.foreach_get('co',arr.ravel())
        T = np.asarray(ev.matrix_world)
        p = (arr@T[:3,:3].T+T[:3,3])*[-1000,1000,1000]+[2273,0,470]
        if not with_tri:
            return p
        geom.calc_loop_triangles()
        ii = np.empty((len(geom.loop_triangles),3),'i')
        geom.loop_triangles.foreach_get('vertices',ii.ravel())
        return p,ii
    finally:
        ev.to_mesh_clear()


def find(key):
    return [o for o in scene.objects if o.name.startswith(key)]


def tree(ob):
    xyz, ii = points(ob,True)
    return BVHTree.FromPolygons(xyz, ii, all_triangles=True)


def matched(a,b):
    index=KDTree(len(b))
    for i,q in enumerate(b):
        index.insert(q,i)
    index.balance()
    return max(index.find(q)[2] for q in a)


def seam_angles(body,port,perim):
    """Compare displayed corner normals at corresponding mouth samples."""
    idx=KDTree(len(body.data.vertices))
    for vert in body.data.vertices:
        idx.insert(vert.co,vert.index)
    idx.balance()
    def vectors(mesh):
        loops=mesh.loops
        normals=np.zeros((len(mesh.vertices),3),float)
        ids=np.empty(len(loops),'i')
        loops.foreach_get('vertex_index',ids)
        values=np.empty((len(loops),3),'f')
        mesh.corner_normals.foreach_get('vector',values.ravel())
        np.add.at(normals,ids,values)
        return normals/np.maximum(np.linalg.norm(normals,axis=1)[:,None],1.e-9)
    a=vectors(body.data)
    b=vectors(port.data)[:perim]
    a=a[[idx.find(v.co)[1] for v in port.data.vertices[:perim]]]
    theta=np.degrees(np.arccos(np.clip((a*b).sum(1),-1,1)))
    return np.percentile(theta,[50,95,100]).round(5).tolist()


def slice_at_height(loop,z=220.):
    b=np.roll(loop,-1,axis=0)
    mask=(loop[:,2]>z)!=(b[:,2]>z)
    p,q=loop[mask],b[mask]
    xy=p+((z-p[:,2])/(q[:,2]-p[:,2]))[:,None]*(q-p)
    return xy[np.argsort(abs(xy[:,1]))]


def pressed(o):
    p=points(o)
    # First edge linking the first two rows gives the u sample count.
    n=max(o.data.polygons[0].vertices)-1
    a=p.reshape(-1,n,3)
    h=int(np.sign(np.mean(a[:,:,1])))
    # At half height, the lens width runs from inboard to outboard.
    col=(a[(len(a)-1)//2]+a[len(a)//2])*.5
    row=(a[:,(n-1)//2]+a[:,n//2])*.5
    u=col[-1]-col[0]
    v=row[-1]-row[0]
    centre=(col[0]+col[-1]+row[0]+row[-1])*.25
    return h,p,dict(centre_mm=centre.round(4).tolist(),
        transverse_yaw_deg=round(float(np.degrees(np.arctan2(u[0],u[1]*h))),3),
        upward_pitch_deg=round(float(np.degrees(np.arctan2(v[0],v[2]))),3),
        visible_width_mm=round(float(np.linalg.norm(u)),3),
        visible_height_mm=round(float(np.linalg.norm(v)),3),
        edge_midpoints_mm=np.array([col[0],col[-1],row[0],row[-1]]).round(4).tolist())


def main():
    data={'file':Path(bpy.data.filepath).name,'units':'mm, degrees',
          'method':'Evaluated geometry. Top-view yaw is measured across the pressed optic at half height. Inlet sections are physical intersections at z = 220 mm. Navigation coordinates start at the splitter, +x aft, +y driver side, +z up.',
          'lamps':{},'returns':{},'mirror_max_mm':{}}
    def mirror(label,shape):
        a=shape[1];b=shape[-1]*[1,-1,1]
        assert a.shape==b.shape
        data['mirror_max_mm'][label]=round(float(np.max(np.abs(a-b))),6)
    shades={int(np.sign(points(o)[:,1].mean())):tree(o) for o in find('Optical housing • glass')}
    for label,term in [('silver','Quad lamp'),('amber','Direction indicator')]:
        geom={}
        for o in find(term+' • fluted glass'):
            h,p,info=pressed(o)
            geom[h]=p
            info['pressed_lens_to_cover_min_vertex_mm']=round(min(shades[h].find_nearest(q)[3] for q in p),4)
            data['lamps'][label+(' L' if h>0 else ' R')]=info
        mirror(label,geom)
    nose=find('Nose • moulding')[0]
    skin=points(nose)
    checker={}
    for o in find(('Brake inlet','Radiator inlet')):
        n=int(o.get('Sections',9))
        p=points(o).reshape(n,-1,3)
        mainport=o.name.startswith('Radiator')
        h=int(np.sign(p[:,:,1].mean())) if not mainport else 0
        if h:checker[h]=p.reshape(-1,3)
        key='radiator' if mainport else ('brake L' if h==1 else 'brake R')
        section=np.array([slice_at_height(q) for q in p])
        y=abs(section[:,0,1]);x=section[:,0,0]
        rec=dict(rings=n,perimeter_points=len(p[0]),join_max_mm=round(matched(p[0],skin),6),
                 mouth_at_220_mm=section[0].round(3).tolist(),
                 throat_at_220_mm=section[-1].round(3).tolist())
        if n>9:
            rec['seam_angle_deg_p50_p95_max']=seam_angles(nose,o,len(p[0]))
        if h:
            slices=[]
            for z in range(182,264,4):
                xy=np.array([slice_at_height(q,z)[0] for q in p])
                w=abs(xy[:,1])
                delta=np.diff(np.stack((w,xy[:,0]),axis=1),axis=0)
                slopes=np.degrees(np.arctan2(delta[:,1],delta[:,0]))
                runs=np.diff(slopes)
                slices.append(dict(z_mm=z, width_mm=round(float(w[-1]-w[0]),3),
                    longitudinal_change_mm=round(float(xy[-1,0]-xy[0,0]),3),
                    forward_progress=bool(np.all(delta>-.001)),
                    largest_change_deg=round(float(abs(runs).max()),3),
                    minimum_change_deg=round(float(runs.min()),3)))
            rec['inner_slices']=slices
            rec.update(inner_return_width_mm=round(float(np.ptp(y)),3),
                       inner_profile_xy_mm=np.stack((x,y),axis=1).round(4).tolist(),
                       increasing_y=bool(np.all(np.diff(y)>-1.e-3)),
                       increasing_x=bool(np.all(np.diff(x)>-1.e-3)))
        data['returns'][key]=rec
    mirror('brake',checker)
    screen_data=[]
    for wire in find('Grille • wire weave'):
        ev=wire.evaluated_get(deps)
        T=np.asarray(ev.matrix_world)
        curves=wire.data.splines
        p=np.array([tuple(p.co) for line in curves for p in line.points])
        p=(p[:,:3]@T[:3,:3].T+T[:3,3])*[-1000,1000,1000]+[2273,0,470]
        if np.min(abs(p[:,1]))<100:
            screen_data.append(p)
    assert len(screen_data)==1
    central=screen_data[0]
    screen=np.median(central[abs(central[:,1])<15,0])
    apron=tree(nose)
    def forward(y,z):
        q=apron.ray_cast((-120,y,z),(1,0,0))[0]
        assert q is not None
        return float(q[0])
    data['central_screen_median_x_mm']=round(float(screen),3)
    data['central_screen_behind_apron_at_z_300_mm']=round(float(screen)-forward(0,300),3)
    data['post_x_at_y_490_mm']={str(z):round(forward(490,z),3) for z in range(130,311,10)}
    data['checks']={
        'bilateral':max(data['mirror_max_mm'].values())<.01,
        'mouth_corners_registered':max(v['join_max_mm'] for v in data['returns'].values())<.015,
        'no_inboard_reversal':all(z['forward_progress'] for v in data['returns'].values() for z in v.get('inner_slices',[])),
        'seam_normals_aligned':all(v.get('seam_angle_deg_p50_p95_max',[0])[-1]<.25 for v in data['returns'].values()),
        'lenses_below_glazing':min(q['pressed_lens_to_cover_min_vertex_mm'] for q in data['lamps'].values())>0.15}
    dest.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Front',dest,data['checks'])
    if os.getenv('STRICT')=='1' and not all(data['checks'].values()):raise ValueError(data['checks'])


if __name__=='__main__':
    main()
