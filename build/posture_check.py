"""Numerical validation of the fitted, clothed driver. Distances are in local
mm and do not certify ergonomics, suit fit or real-world driving safety.
"""
from pathlib import Path
import numpy as np, bpy,sys,os,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
import posture
def local(o):
    m=np.eye(4)
    while o and o.name!='F40 | Suspension':
        m=np.asarray(o.matrix_parent_inverse)@np.asarray(o.matrix_basis)@m
        o=o.parent
    return m
def coords(o):
    a=np.empty(3*len(o.data.vertices),'f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape((-1,3)).astype('d')*1000
def apply(p,o):
    m=local(o)
    return p@m[:3,:3].T+m[:3,3]*1000.
def tris(o):
    o.data.calc_loop_triangles()
    a=np.empty(3*len(o.data.loop_triangles),'i')
    o.data.loop_triangles.foreach_get('vertices',a)
    return a.reshape(-1,3)
def tree(v,t):
    return BVHTree.FromPolygons(v,t,all_triangles=True)
def span(p):
    return np.round([p.min(0),p.max(0)],1).tolist()
def check():
    sc=bpy.context.scene
    sc.frame_set(385)
    out=Path(os.getenv('AUDIT_DIR',str(B.parent/'output/Checks')))
    out.mkdir(exist_ok=True,parents=True)
    legs=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Pilot | Suit • side pockets')]
    boots=[o for o in sc.objects if o.name in ('Pilot | Boot','Pilot | Boot.001')]
    assert len(legs)==len(boots)==2
    blockers=[sc.objects['Car • '+n] for n in ['07','07b']]
    wheel=sc.objects['F40 | Steering wheel']
    groups=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(('Car • Key ring','Car • Safety tag','Car • Steering wheel','Car • Gear lever','Pilot | Suit • sleeves','Pilot | L • Glove','Pilot | R • Glove','Pilot | Glove • gauntlet')) and 'binding'not in o.name]
    arms=[o for o in groups if 'Glove' in o.name or 'sleeves' in o.name]
    faces={o:tris(o) for o in [*legs,*boots,*blockers,*groups]}
    pts={o:coords(o)for o in faces}
    solid={o:tree(apply(pts[o],o),faces[o]) for o in [*legs,*boots,*blockers]}
    report={'scope':'Two articulated bone chains fitted to a fixed seated pose. Patella and fabric creases round the joint. Fabric-to-cushion contact is intentional. Boot position is posed, pedals do not animate. Sweeps test the two continuous main cloth meshes, not seam threads.',
        'lower_body':{},'rigid_surface_hits':{},'seat_contact':{},'motion':{}}
    assert not solid[legs[0]].overlap(solid[legs[1]])
    for o in [*legs,*boots]:
        v=apply(pts[o],o);t=faces[o]
        collisions=[(i,j) for i,j in solid[o].overlap(solid[o]) if i<j and set(t[i]).isdisjoint(t[j])]
        assert not collisions,(o.name,len(collisions))
        if o in legs:
            side=o['Side']
            hip,knee,ankle=[np.array(o.parent[n+' mm']) for n in ['Hip','Knee','Ankle']]
            fit,center,s=posture.skin(1 if side=='Left'else -1)
            assert np.max(abs(v-fit.reshape(-1,3)))<.0007
            femur=knee-hip;calf=ankle-knee
            fl=np.linalg.norm(femur);cl=np.linalg.norm(calf)
            assert abs(fl-posture.FEMUR)<1.e-6 and abs(cl-posture.TIBIA)<1.e-6
            e=femur/fl
            d=center[(s>=0)&(s<=fl-52.)]-hip
            deviation=np.linalg.norm(d-(d@e)[:,None]*e,axis=1)
            assert deviation.max()<1.e-5
            vec=v-np.array(wheel.location)*1000
            a=vec@np.array(wheel.rotation_axis_angle[1:])
            q=np.sqrt(np.maximum(0.,np.sum(vec**2,axis=1)-a*a))
            margin=np.hypot(q-163.,a)-16.63
            report['lower_body'][side]={'hip':hip.round(3).tolist(),'knee':knee.round(3).tolist(),'ankle':ankle.round(3).tolist(),'hip_to_knee_mm':float(round(fl,3)),'knee_to_ankle_mm':float(round(cl,3)),'included_angle_deg':round(float(np.rad2deg(np.arccos(-calf@e/cl))),3),'straight_axis_residual_mm':float(np.max(deviation)),'rim_clearance_mm':float(round(margin.min(),3))}
        for h in blockers:
            hits=solid[o].overlap(solid[h])
            for j,k in hits:
                material=h.data.materials[h.data.loop_triangles[k].material_index]
                name=material.name if material else 'no material'
                table=report['seat_contact']if h==blockers[0]and name in ('binding','fabric','fabric thread') and o in legs else report['rigid_surface_hits']
                key=o.name+' / '+name
                table[key]=table.get(key,0)+1
    values=np.arange(1.,900.04,.25)if not os.getenv('TRIAL')else np.unique(np.r_[np.arange(1.,901.,6.),np.arange(348.,399.5,.5)])
    count=0;full=0;flag={};last={}
    lower={o:np.array([pts[o].min(0),pts[o].max(0)])for o in legs}
    for tm in values:
        sc.frame_set(int(tm),subframe=float(tm-int(tm)))
        dg=bpy.context.evaluated_depsgraph_get()
        for o in groups:
            a=apply(coords(o.evaluated_get(dg)) if '• Glove' in o.name else pts[o],o)
            lo=a.min(0);hi=a.max(0)
            for leg in legs:
                count+=1
                if np.any(lo>lower[leg][1]) or np.any(hi<lower[leg][0]):continue
                full+=1
                h=solid[leg].overlap(tree(a,faces[o]))
                if h:
                    name=leg['Side']+' vs '+o.name
                    flag.setdefault(name,[]).append(float(tm))
                    if len(flag[name])==1:print(name,tm,len(h),span(a[faces[o][[j for i,j in h]]].reshape(-1,3)),flush=True)
    report['motion']={'samples':len(values),'comparisons':count,'narrow_phase':full,'objects':[o.name for o in groups],'intersections':{k:[len(s),min(s),max(s)]for k,s in flag.items()}}
    (out/'Posture.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('Posture report',report,flush=True)
    assert not flag and not report['rigid_surface_hits']
if __name__=='__main__':check()
