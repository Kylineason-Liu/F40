"""Convert the detailed studio build into a compact set of moving assemblies.
Run in background mode on a copy of the studio model. No source files change.
All animated transforms are in local coordinates. X forward, Y left, Z up.
"""
import os, math, time
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
B=Path(__file__).resolve().parent
D=B.parent
DEST=Path(os.environ.get('MOVING_CAR',str(D/'assets'/'Car.blend'))).resolve()
assert Path(bpy.data.filepath).resolve()!=DEST
t0=time.monotonic()
def say(*args):print(round(time.monotonic()-t0,2),*args,flush=True)
def p(s,y,z):return V(((2273-s)*.001,y*.001,(z-470)*.001))
def at(c,q):return (c.matrix_world@V(q)).y
def empty(name,coll,parent=None,xyz=(0,0,0)):
    ob=bpy.data.objects.new(name,None)
    coll.objects.link(ob)
    ob.parent=parent
    ob.empty_display_size=.065
    ob.location=xyz
    return ob
def round_tire(ob):
    # A rotating, pre-flattened contact patch would cause a ripple.
    # Reconstruct the round carcass. The road plane cuts the last 8 mm
    # of unladen radius as on the loaded wheel in the reference model.
    a=np.array([v.co[:] for v in ob.data.vertices])
    a=a.reshape((-1,192,3))
    z0=(.325 if '335' in ob.name else .306)-.470
    r=a[:,48,2]-z0
    assert np.isclose(r.max(),(.333 if '335' in ob.name else .314),atol=1e-5)
    a[:,:,2]=z0+r[:,None]*np.sin(np.arange(192)*(2*math.pi/192))
    ob.data.vertices.foreach_set('co',a.astype(np.float32).ravel())
    ob.data.update()

import sys
sys.path.insert(0,str(B))
from finishes import special_surfaces,alternate
def main():
    sc=sorted(bpy.data.scenes,key=lambda q:q.name)[0]
    bpy.context.window.scene=sc
    sc.camera=None
    sc.animation_data_clear()
    sc.timeline_markers.clear()
    sc.world=None
    sc.use_nodes=False
    for scene in list(bpy.data.scenes):
        if sc!=scene:bpy.data.scenes.remove(scene)
    sc.name='Eifel  /  Nordschleife'
    for t in list(bpy.data.texts):bpy.data.texts.remove(t)
    for im in bpy.data.images:
        if im.name.startswith('F40   /   '):im.use_fake_user=False
    for c in list(sc.collection.children):
        if not c.name.startswith(('00','01','02','03','04','05','06','07','08')):
            sc.collection.children.unlink(c)
    for o in list(sc.objects):
        if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    root=sc.objects.get('F40   /   chassis origin')
    assert root and abs(root.location.length)<1e-4
    root.name='F40 | Suspension'
    rig=root.users_collection[0]
    moving=empty('F40 | Road',rig)
    moving.empty_display_type='ARROWS';moving.empty_display_size=.44
    root.parent=moving
    steer=empty('F40 | Steering wheel',rig,root,p(1856,367,639))
    steer.rotation_mode='AXIS_ANGLE'
    steer.rotation_axis_angle=(0,*V((-1,0,.415)).normalized())
    fob=empty('F40 | Key ring',rig,root,p(1729,201,533))
    flag=empty('F40 | Safety tag',rig,root,p(1730,104,459))
    knob=empty('F40 | Gear lever',rig,root,p(1863,16,309))
    meters={'Speed':empty('F40 | Speed',rig,root,p(1654.9,431,722)),
            'Tach':empty('F40 | Tach',rig,root,p(1654.9,295,722)),
            'Boost':empty('F40 | Boost',rig,root,p(1654.9,197,696))}
    pins={}
    for j,name in enumerate(('FL','FR','RL','RR')):
        wheel=sc.objects.get('Axle   /   '+('Rear' if j>=2 else 'Front')+' · '+('R' if j%2 else 'L'))
        assert wheel
        hub=empty('F40 | Upright '+name,rig,moving,wheel.location.copy())
        hub['Radius']=.325 if j>=2 else .306
        pins[wheel.name]=(hub,empty('F40 | Rim '+name,rig,hub))
    bpy.context.view_layer.update()
    obs=[o for o in sc.objects if o.type in ('MESH','CURVE','FONT') and not o.hide_render]
    full={o.name:o.matrix_world.copy() for o in obs}
    targets={}
    rejected=[]
    grouped=defaultdict(list)
    bygroup={}
    for obj in obs:
        n=obj.name
        prefix=obj.users_collection[0].name.split(' · ')[0]
        # Replace the old gate drawing with an actual pierced stainless plate.
        if n.startswith(('Cambio •','Gated shifter • polished surround','Selector gate','Gate end','Gear gate •','Neutral')):
            rejected.append(obj);continue
        # Six fasteners are reconstructed in the steering assembly.
        if n.startswith('Boss •'):
            rejected.append(obj);continue
        parent=root
        if obj.parent and obj.parent.name in pins:
            a,b=pins[obj.parent.name]
            parent=a if n.startswith('Brembo') else b
            if n.startswith('P Zero •'):round_tire(obj)
        if n.startswith(('Momo •','Wheel • inner seam','Steering boss','Horn ','Boss •')):
            parent=steer
        elif n.startswith('Key •') and not n.startswith(('Key • blade','Key • grip')):
            parent=fob
        elif n.startswith(('Pull • wire','Pull • ribbon','Pull • stripe','Pull tab •')):
            parent=flag
        elif n.startswith(('Selector • chrome','Gear knob','Knob legend')):
            parent=knob
        elif n.startswith('Pointer') and obj.type=='CURVE':
            start=at(obj,obj.data.splines[0].points[0].co[:3])
            pointer=min(meters.values(),key=lambda x:abs(x.location.y-start))
            if abs(pointer.location.y-start)<.026:parent=pointer
        elif n.startswith(('Seat belt','Belt •','Restraint • selvedge')) and at(obj,sum([V(q) for q in obj.bound_box],V())/8)>.02:
            rejected.append(obj)
            continue
        elif n.startswith(('Carello •','Tail lamp •','Stop •','Stop ','Indicator • orange','Fresnel prism','Signal reflector','Signal centre')):
            prefix='02 Lights'
        elif n.startswith(('Lexan •','Windshield • curved','Side window •')):
            prefix='03 Glass'
        groups=(prefix,parent.name)
        grouped[groups].append(obj)
        bygroup[groups]=obj.users_collection[0]
        targets[groups]=parent
    for o in rejected:bpy.data.objects.remove(o,do_unlink=True)
    for ob in sc.objects:ob.select_set(False)
    bpy.context.view_layer.update()
    say('Grouped',len(grouped),len(obs))
    # Freeze the housing subdivision and edge radii before joining. Each
    # assembly retains its UV maps and its own set of shader assignments.
    deps=bpy.context.evaluated_depsgraph_get()
    made=[]
    for i,(g,objs) in enumerate(grouped.items()):
        parent=targets[g]
        dest=bygroup[g]
        batch=[]
        for ob in objs:
            ev=ob.evaluated_get(deps)
            me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
            if not me or not len(me.polygons):continue
            special_surfaces(me,ob)
            temp=bpy.data.objects.new('Part',me)
            temp.matrix_world=parent.matrix_world.inverted()@full[ob.name]
            batch.append(temp)
        made.append((g,parent,dest,batch))
    say('Road package',sorted(alternate))
    say('Baked curves, trim and relief details')
    bpy.data.batch_remove(ids=[o for grp in grouped.values() for o in grp])
    bpy.data.batch_remove(ids=[bpy.data.objects.get(k)for k in pins])
    bpy.context.view_layer.update()
    for g,parent,dest,batch in made:
        if not batch:continue
        new=bpy.data.objects.new('Car • '+(g[0] if parent==root else parent.name.split('| ')[-1]),bpy.data.meshes.new('Combined'))
        dest.objects.link(new)
        for o in batch:dest.objects.link(o)
        bpy.context.view_layer.update()
        selection=batch+[new]
        for o in selection:o.select_set(True)
        bpy.context.view_layer.objects.active=new
        with bpy.context.temp_override(active_object=new,object=new,selected_objects=selection,selected_editable_objects=selection):
            bpy.ops.object.join()
        new.select_set(False)
        new.parent=parent
        new.data.name=new.name
        say(new.name,len(batch),'objects',len(new.data.polygons),'polygons')
    bpy.context.view_layer.update()
    bpy.data.orphans_purge(do_recursive=True)
    for name in ('FL','FR','RL','RR'):
        rim=sc.objects['Car • Rim '+name]
        upright=sc.objects['Car • Upright '+name]
        assert len(rim.data.polygons)>25000 and 'Brembo' not in rim.name
        assert len(upright.data.polygons)>0
        assert len(rim.data.uv_layers)>0
    for key in ['Tach','Speed','Steering wheel','Gear lever']:
        assert sc.objects.get('Car • '+key),key
    say('Total',len(sc.objects),sum(len(q.data.polygons) for q in sc.objects if q.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    DEST.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
    say('Wrote',DEST)
if __name__=='__main__':main()

