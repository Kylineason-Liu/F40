"""Check gear gate clearance from actual meshed shaft and finished slot plate.
Reads the saved animation in a temporary process. No source edits.
"""
from pathlib import Path
import sys,os,csv,json
import bpy,numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from roads import *
out=Path(os.getenv('AUDIT_DIR',ROOT/'output/Checks'))
out.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
rig=sc.objects['F40 | Suspension']
lever=sc.objects['F40 | Gear lever']
shaft=sc.objects['Car • Gear lever']
gate=sc.objects['Cambio • slotted plate']
motion=dict(np.load(AS/'Run.npz'))
def mesh(ob,mat):
    points=np.empty(len(ob.data.vertices)*3,'f')
    ob.data.vertices.foreach_get('co',points)
    T=np.array(mat)
    return (points.reshape(-1,3)@T[:3,:3].T+T[:3,3]),[tuple(f.vertices)for f in ob.data.polygons]
def check():
    sc.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    plate=gate.evaluated_get(graph)
    local=rig.matrix_world.inverted()
    v,f=mesh(plate,plate.matrix_local if gate.parent==rig else local@plate.matrix_world)
    gate_tree=BVHTree.FromPolygons(v,f)
    assert shaft.parent==lever and lever.parent==rig
    r,f=mesh(shaft,shaft.matrix_local)
    only=[k for k in f if r[list(k),2].min()<.031]
    use=np.unique([i for k in only for i in k])
    assert len(only)>20
    sets,idx=np.unique(np.round(motion['lever'],8),axis=0,return_index=True)
    npd=np.ptp(r[use],axis=0)
    print('Selector',len(only),'faces    size m',npd,'unique poses',len(sets),flush=True)
    lowest=10.
    hits=0
    failures=[]
    for i in idx:
        x=motion['frame'][i]
        sc.frame_set(int(x),subframe=float(x-int(x)))
        d=np.asarray(lever.matrix_local)
        w=r@d[:3,:3].T+d[:3,3]
        tree=BVHTree.FromPolygons(w,only)
        matches=gate_tree.overlap(tree)
        hits+=bool(matches)
        if matches:failures.append(round(float(x),5))
        # For each long edge probe a few heights throughout the true plate.
        points=[]
        for k in only:
            for j,n in enumerate(k):
                a,b=w[n],w[k[j-1]]
                if b[2]-a[2]<.05:continue
                for z in np.linspace(v[:,2].min(),v[:,2].max(),5):
                    if a[2]<=z<=b[2]:points.append(a+(b-a)*((z-a[2])/(b[2]-a[2])))
        for p in points:
            distance=gate_tree.find_nearest(Vector(p))[3]
            if distance<lowest:lowest=distance;worst=float(x)
    assert lowest<10.
    summary=dict(scope='Rigid lever versus evaluated bevelled gate, samples at 120 Hz including six gear changes. Gap is a vertex-edge sample, not a tolerance certificate.',
                 unique_poses=len(sets),samples=len(motion['frame']),lever_faces=len(only),intersecting_poses=int(hits),
                 intersecting_samples=failures,min_probed_gap_mm=round(lowest*1000,4),closest_frame=round(worst,4))
    print(summary,flush=True)
    (out/'Selector.json').write_text(json.dumps(summary,indent=2))
    assert not hits
if __name__=='__main__':check()
