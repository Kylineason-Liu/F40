"""Validate the close-up hand animation against the actual moving meshes.
Checks samples at 120 Hz on the 30 fps shot, including both exposure bounds.
Run inside Blender after saving F40_Nordschleife.blend. The file is not changed.
"""
from mathutils.bvhtree import BVHTree
import os,json,sys
from pathlib import Path
import numpy as np
import bpy
def check():
    sc=bpy.context.scene
    out=Path(os.getenv('AUDIT_DIR',str(Path(__file__).resolve().parents[1]/'output/Checks')))
    out.mkdir(exist_ok=True,parents=True)
    root=sc.objects['F40 | Suspension']
    gloves=[sc.objects['Pilot | '+side+' • Glove']for side in 'LR']
    wheel=sc.objects['Car • Steering wheel'];lever=sc.objects['Car • Gear lever']
    extras=[sc.objects['Car • '+tag]for tag in ['07','07b','Key ring','Safety tag']]
    for name in ['Momo • whip stitch','Momo • six countersunk fasteners']:
        if sc.objects.get(name):extras.append(sc.objects[name])
    targets=[wheel,lever]+extras
    for ob in targets:
        if ob.type!='MESH':
            copy=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            item=bpy.data.objects.new(ob.name+' • audit',bpy.data.meshes.new_from_object(copy))
            item.parent=ob.parent
            item.matrix_parent_inverse=ob.matrix_parent_inverse
            item.matrix_basis=ob.matrix_basis
            targets[targets.index(ob)]=item
            extras[extras.index(ob)]=item
    def local(ob):
        m=np.eye(4)
        while ob!=root:
            m=np.asarray(ob.matrix_basis)@m
            m=np.asarray(ob.matrix_parent_inverse)@m
            ob=ob.parent
        return m
    def coords(ob):
        a=np.empty(len(ob.data.vertices)*3,'f')
        ob.data.vertices.foreach_get('co',a)
        return a.reshape(-1,3)
    def mesh(ob):
        m=ob.data
        m.calc_loop_triangles()
        f=np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',f)
        return f.reshape(-1,3)
    def transform(a,m):
        return np.ascontiguousarray(a@m[:3,:3].T+m[:3,3],dtype='f')
    def tree(v,t):
        return BVHTree.FromPolygons(v,t,all_triangles=True)
    def settime(f):
        sc.frame_set(int(f),subframe=float(f-int(f)))
    settime(348)
    vertices={o:coords(o)for o in targets}
    faces={o:mesh(o)for o in targets+gloves}
    static={o:tree(transform(vertices[o],local(o)),faces[o]) for o in extras[:2]}
    rolling={};cache={}
    ticks=np.arange(347.75,399.45,.25)
    if os.getenv('SINGLE'):
        ticks=[352.,372.,375.,377.,378.,379.,380.,385.,391.,393.,395.,398.,399.]
    if not os.getenv('SINGLE') and os.getenv('ALL_GEAR_CHANGES','1')=='1':
        run=np.load(Path(__file__).resolve().parents[1]/'assets/Run.npz')
        fr=run['frame']
        mask=(run['curl']>0.) | (np.abs(fr-373.5)<26)
        idxs=set(np.flatnonzero(mask))
        take=sorted(idxs|{n+1 for n in idxs if n+1<len(fr)}|{n-1 for n in idxs if n>0})
        ticks=fr[take]
        ticks=ticks[(ticks>=1)&(ticks<=900)]
    min_torus=[1.,1.];min_ball=1.
    count=0;flag={};examples={};d={}
    for tm in ticks:
        settime(tm)
        graph=bpy.context.evaluated_depsgraph_get()
        for obj in [wheel,lever,*extras[2:]]:
            m=local(obj)
            if obj not in cache or not np.array_equal(m,cache[obj]):
                rolling[obj]=tree(transform(vertices[obj],m),faces[obj])
                cache[obj]=m
        for j,ob in enumerate(gloves):
            vec=coords(ob.evaluated_get(graph))
            assert np.isfinite(vec).all()
            pts=transform(vec,local(ob))
            hand=tree(pts,faces[ob])
            for o in targets:
                if o not in static:ref=rolling[o]
                else:ref=static[o]
                hits=ref.overlap(hand)
                count+=1
                if hits:
                    kind='LR'[j]+' vs '+o.name
                    flag.setdefault(kind,[]).append(float(tm))
                    if kind not in examples:
                        ids=faces[ob][[x[1]for x in hits]]
                        sub=faces[o][[x[0]for x in hits]]
                        mm={o.data.materials[o.data.loop_triangles[a].material_index].name for a,b in hits}
                        mm2={ob.data.materials[ob.data.loop_triangles[b].material_index].name for a,b in hits}
                        print('Materials',o.name,mm,mm2,'ids',ids.min(),ids.max(),'core',vertices[o][sub].mean((0,1))*1000,flush=True)

                        sel=pts[ids].reshape(-1,3)
                        examples[kind]=[float(tm),len(hits),np.array([sel.min(0),sel.max(0)]).round(5).tolist()]
            w=transform(pts,np.linalg.inv(local(wheel.parent)))
            c0=1/np.sqrt(1+.415**2);s0=.415*c0
            w=w@np.array([[c0,0,s0],[0,1.,0],[-s0,0,c0]])
            rim=np.hypot(np.hypot(w[:,1],w[:,2])-.163,w[:,0])-.01663
            min_torus[j]=min(min_torus[j],float(rim.min()))
            if j==1:
                g=transform(pts,np.linalg.inv(local(lever.parent)))-[.0072,0,.207]
                gap=np.linalg.norm(g,axis=1)-.0235
                min_ball=min(min_ball,float(gap.min()))
                if tm in [352,371,375,380,385,389,393,395,399]:
                    d[str(int(tm))]=dict(rim_mm=round(float(rim.min())*1000,3),ball_mm=round(float(gap.min())*1000,3))
    result=dict(scope='Both gloves sampled against 3D wheel, stitching, hardware, selector and interior assemblies. Samples at 120 Hz during six changes and the five-speed insert. Contact distances use nominal rim and knob radii.',
            first_sample_frame=float(ticks[0]),last_sample_frame=float(ticks[-1]),samples=len(ticks),pair_tests=count,overlaps={k:len(v)for k,v in flag.items()},
            min_rim_gap_mm=[round(v*1000,3)for v in min_torus],min_ball_gap_mm=round(min_ball*1000,3),right_hand_samples=d)
    (out/'Gloves.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print('Glove audit',result,flush=True)
    if flag:
        print('Examples',examples,flush=True)
        for k,v in flag.items():print(k,min(v),max(v),flush=True)
    assert not flag,flag.keys()
    assert max(min_torus+[min_ball])<.0012
if __name__=='__main__':check()

