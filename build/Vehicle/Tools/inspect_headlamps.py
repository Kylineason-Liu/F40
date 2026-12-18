"""Local geometric checks for the closed headlamp doors.
Run with Blender -b -Y assets/F40_Stradale.blend --python-exit-code 1
-P Tools/inspect_headlamps.py. HEADLAMP_REPORT sets an alternative report.
Uses mesh ring order from headlamp_doors.py. Subdivision, reordering vertices
or retopology will invalidate these ring indices. No model changes are made.
"""
import json
import os
import sys
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from headlamp_doors import CORNERS, outline, evaluated

def points(o):
    data = np.empty(len(o.data.vertices)*3, dtype=np.float32)
    o.data.vertices.foreach_get('co', data)
    mat = np.array(o.matrix_world)
    return (data.reshape(-1,3) @ mat[:3,:3].T + mat[:3,3]) * [-1000.,1000.,1000.] + [2273.,0.,470.]

def desc(x):
    return dict(zip(('min','median','max'),np.round(np.percentile(x,[0,50,100]),5).tolist()))

def planar(a,b):
    # Minimum vertex-to-segment distances in XY, with cyclic indices.
    d = np.roll(b,-1,axis=0)-b
    r = a[:,None,:]-b
    u = np.clip((d*r).sum(axis=2)/np.maximum((d*d).sum(axis=1),1e-14),0,1)
    return np.linalg.norm(r-u[:,:,None]*d,axis=2).min(axis=1)

def check():
    bpy.context.view_layer.update()
    s = bpy.context.scene
    pairs = {}
    ok = []
    clouds = []
    for h,side,suffix in [(1,'left',''),(-1,'right','.001')]:
        lid = s.objects['Retractable cover'+suffix]
        seat = s.objects['Lamp door • recessed frame'+suffix]
        hood = s.objects['Bonnet • composite shell '+str(h)]
        n = int(lid['Boundary samples'])
        assert n==seat['Boundary samples']==len(outline(True))
        xyz,q,skin = map(points,(lid,seat,hood))
        clouds.append((xyz*[1,h,1],q*[1,h,1]))
        bm = bmesh.new()
        bm.from_mesh(lid.data)
        holes = sum(not e.is_manifold for e in bm.edges)
        flipped = sum(not e.is_contiguous for e in bm.edges)
        chi = len(bm.verts)-len(bm.edges)+len(bm.faces)
        sign = bm.calc_volume(signed=True)
        bm.free()
        # The first border ring of the recess should coincide with
        # the free boundary of the adjoining hood, not an intact sheet.
        edge = KDTree(len(skin))
        for i,p in enumerate(skin):
            edge.insert(tuple(p),i)
        edge.balance()
        near = [edge.find(tuple(p)) for p in q[:n]]
        residual = np.asarray([distance for _,_,distance in near])
        indices = [i for _,i,_ in near]
        bm = bmesh.new()
        bm.from_mesh(hood.data)
        bm.verts.ensure_lookup_table()
        boundary = {tuple(sorted((e.verts[0].index,e.verts[1].index))) for e in bm.edges if e.is_boundary}
        matched = sum(tuple(sorted((u,v))) in boundary for u,v in zip(indices,indices[1:]+indices[:1]))
        bm.free()
        # Outermost tangent rings are the seventh increment on each roll.
        top = (len(xyz)-12*n)//2
        rail = xyz[top+6*n:top+7*n]
        recess = q[7*n:8*n]
        design = np.array([evaluated(u,v,True) for u,v,_,_ in outline(True)])*[1,h,1]
        d = np.linalg.norm(rail-design+[0.,0.,1.08],axis=1)
        gap = np.r_[planar(rail[:,:2],recess[:,:2]),planar(recess[:,:2],rail[:,:2])]
        tree = BVHTree.FromPolygons(q.tolist(),[tuple(f.vertices) for f in seat.data.polygons])
        clear = np.array([tree.find_nearest(tuple(v))[3] for v in xyz])
        passed = bool(holes==flipped==0 and sign>0 and chi==2 and d.max()<.002 and
                      matched==n and residual.max()<.002 and gap.min()>1. and clear.min()>.2)
        ok.append(passed)
        pairs[side] = dict(panel=lid.name,recess=seat.name,vertices=len(xyz),faces=len(lid.data.polygons),
            rim_samples=n,euler_characteristic=chi,non_manifold_edges=holes,orientation_errors=flipped,
            outward=bool(sign>0),matched_hood_edges=matched,max_join_residual_mm=round(float(residual.max()),6),
            max_ring_residual_mm=round(float(d.max()),6),wall_gap_plan_mm=desc(gap),
            min_vertex_to_recess_mm=round(float(clear.min()),5),passed=passed)
    mirror = max(float(np.linalg.norm(a-b,axis=1).max())for a,b in zip(*clouds))
    ok.append(mirror<.002)
    fi,fo,ao,ai=CORNERS
    inside=ai[0]-fi[0]
    outside=ao[0]-fo[0]
    return dict(source=Path(bpy.data.filepath).name,configuration='closed',
        method='Design corners are nominal intersections, before corner rounding. Gap is sampled on side walls in orthographic plan. Clearance samples panel vertices against the entire recess, not continuous-motion clearance. See dimensions.json for triangle intersections.',
        definition='x is aft from the nose. y is absolute distance from vehicle centre. Model geometry in millimetres, not factory measurements.',
        nominal_gap_corners_xy_mm=dict(zip(('front_inboard','front_outboard','rear_outboard','rear_inboard'),CORNERS)),
        inner_x_mm=round(inside,2),outer_x_mm=round(outside,2),outer_inner_x_ratio=round(outside/inside,6),
        max_mirror_residual_mm=round(mirror,6),components=pairs,passed=all(ok))
if __name__=='__main__':
    result=check()
    out=ROOT/os.getenv('HEADLAMP_REPORT','Checks/headlamps.json')
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Headlamps',out,result)
    if not result['passed']:
        raise AssertionError('Headlamp seam or topology check failed')

