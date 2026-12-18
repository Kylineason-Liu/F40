"""Read actual rolling geometry against the road and check moving trim clearance.
This is an animation audit, without a rigid body simulation.
"""
from pathlib import Path
import os,sys,csv,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
from mathutils.bvhtree import BVHTree
out=Path(os.getenv('AUDIT_DIR',ROOT/'output/Checks'))
out.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
sc.frame_set(1)
def tree(seq,inv=None):
    pts=[];faces=[]
    for o in seq:
        transform=o.matrix_world if inv is None else inv@o.matrix_world
        k=len(pts)
        v=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',v)
        q=np.array(transform)
        pts.extend((v.reshape(-1,3)@q[:3,:3].T+q[:3,3]).tolist())
        faces.extend(tuple(i+k for i in p.vertices)for p in o.data.polygons)
    assert pts and faces
    return BVHTree.FromPolygons(pts,faces)
road=tree([o for o in sc.objects if o.type=='MESH' and ('   |   Asphalt  'in o.name or '   |   Kerb 'in o.name)])
base=sc.objects['F40 | Suspension']
legs=tree([o for o in sc.objects if o.type=='MESH' and o.name.startswith(('Pilot | Suit • side pockets','Pilot | Suit • shin'))],base.matrix_world.inverted())
rings=[sc.objects['Car • '+q]for q in ('Key ring','Safety tag')]
wheels=[sc.objects['Car • Rim '+q]for q in ('FL','FR','RL','RR')]
def diameter(ob):
    a=np.array([v.co[:]for v in ob.data.vertices])
    r=np.hypot(a[:,0],a[:,2])
    if not .31<r.max()<.34:raise AssertionError(r.max())
    return float(r.max())
def inspect():
    radii=[diameter(o)for o in wheels]
    half=[.078,.078,.112,.112]
    offsets=[-.98,0.,.98]
    log('Tread radii m',radii)
    rows=[];intersection=[0,0]
    for fr in range(1,901):
        sc.frame_set(fr)
        deps=bpy.context.evaluated_depsgraph_get()
        mat=sc.objects['F40 | Road'].evaluated_get(deps).matrix_world.to_3x3()
        up=(mat@Z).normalized()
        row=[fr]
        for wheel,r,w in zip(wheels,radii,half):
            ob=wheel.evaluated_get(deps)
            axis=ob.matrix_world.to_3x3()@Y
            hub=ob.matrix_world.translation.copy()
            for dy in offsets:
                start=hub+axis*(dy*w)
                hit,_,_,distance=road.ray_cast(start,-up,1.)
                if distance is None:raise RuntimeError((wheel.name,fr))
                row.append(round((distance-r)*1000.,3))
        inv=base.evaluated_get(deps).matrix_world.inverted()
        for j,o in enumerate(rings):
            hits=len(legs.overlap(tree([o.evaluated_get(deps)],inv)))
            row.append(hits)
            intersection[j]+=int(hits>0)
        rows.append(row)
    q=np.array(rows)
    ctr=q[:,[2,5,8,11]]
    edge=q[:,1:13].reshape((900,4,3))
    safety=edge.min(axis=-1)
    info=dict(method='Perpendicular road probe from wheel hub and either shoulder to evaluated asphalt and kerbs. Negative = unloaded tyre entering ground, in millimetres.',
              centre_gap_mm=[ctr.min(),ctr.max()],closest_probe_per_tyre_mm=[safety.min(),safety.max()],
              all_three_above_road=[int(np.sum(x>.01))for x in safety.T],
              leg_intersection_frames=dict(zip(['ignition key','cutoff tag'],intersection)))
    with (out/'Tyres.csv').open('w',newline='')as h:
        w=csv.writer(h)
        w.writerow(['Frame']+[a+' '+b+' mm' for a in ('FL','FR','RL','RR') for b in ('Right','Centre','Left')]+['Fob intersections','Tag intersections'])
        w.writerows(rows)
    (out/'Contact.json').write_text(json.dumps(info,indent=2))
    log('Contact',info)
if __name__=='__main__':inspect()
