"""Inspect a saved Blender film without executing any of its text blocks.
Checks geometry in the same scene used to render the film. Measurements are
numerical sample checks, not physical validation of a real car or track.
"""
from pathlib import Path
import sys,os,json,math
import bpy
from mathutils import Vector as V, Matrix as M
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from cinema import *
from cuts import shots
import csv
out=Path(os.getenv('AUDIT_DIR',ROOT/'output/Checks'))
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
run=dict(np.load(AS/'Run.npz'))
ts=run['frame']
lenses=np.load(AS/'Lenses.npy')
assert len(lenses)==900 and np.array_equal(lenses[:,0],np.arange(1,901))
course=load()
base=sc.objects['F40 | Suspension']
body=sc.objects['F40 | Road']
assert body==base.parent
def vertices(o,ref):
    ui=np.empty(3*len(o.data.vertices),'f')
    o.data.vertices.foreach_get('co',ui)
    assert np.isfinite(ui).all() and np.max(abs(ui))<13.,o.name
    x=np.array(ref.matrix_world.inverted_safe()@o.matrix_world,dtype='f')
    return ui.reshape(-1,3)@x[:3,:3].T+x[:3,3]
def rider():
    sc.frame_set(384)
    s=sc.objects['F40 | Steering wheel']
    wheelpos=np.array(s.location)
    axle=np.array(s.rotation_axis_angle[1:])
    legs=np.concatenate([vertices(o,base)for o in sc.objects if o.type=='MESH'and o.name.startswith(('Pilot | Suit • side pockets','Pilot | Suit • shin'))])
    rel=legs-wheelpos
    axdist=rel@axle
    rad=np.sqrt(np.maximum(0,np.sum(rel*rel,axis=1)-axdist**2))
    dr=np.sqrt((rad-.163)**2+axdist**2)
    return {'minimum_sampled_trouser_to_wheel_rim_mm':round(1000.*dr.min()-16.63,3)}
def inspect_road():
    # Project the lowest part of the body onto the actual surface. Tyres are
    # purposefully excluded. Each tyre cuts the contact plane under load.
    sc.frame_set(1)
    q=np.concatenate([vertices(o,base) for o in sc.objects if o.type=='MESH' and o.parent==base and o.name.startswith('Car •')])
    q=q[q[:,2]<-.173]
    n=np.floor((q[:,0]+3.)/.042)*200+np.floor((q[:,1]+1.5)/.034)
    low=np.argsort(q[:,2])
    v=q[low[np.unique(n[low],return_index=True)[1]]].astype('d')
    log('Low points on chassis',len(v),v.min(0))
    pose=lambda bank,pitch:(M.Rotation(pitch,3,'Y')@M.Rotation(bank,3,'X'))
    wheel=[]
    raw=[]
    test=np.flatnonzero(np.isclose(ts,np.rint(ts),atol=.001))
    assert len(test)==900
    for i in test:
        road=course[('K','B','P','P')[int(run['part'][i])]]
        lift,bank,pitch=run['chassis'][i]
        w=(v@np.asarray(pose(bank,pitch)).T+[0,0,lift])@run['body_matrix'][i].T+run['position'][i]
        s=run['chain'][i]+v[:,0]
        for _ in (0,1):
            t=road.u(s);de=w[:,:2]-road.xy(s)
            d=np.sum(de*t[:,::-1]*[-1,1],axis=1)
            s=s+np.sum(de*t,axis=1)/np.maximum(.5,1-road.k(s)*d)
        z=roadheight(road,s,d)
        dz=w[:,2]-z
        lateral=np.minimum(road.rail(s,1)-d,road.rail(s,-1)+d)
        j=np.argmin(dz)
        raw.append([int(round(ts[i])),float(1000*dz[j]),float(lateral.min()),*map(float,v[j])])
        ss=run['tyre_s'][i];dd=run['tyre_d'][i]
        wheel.append(min(road.w(ss)-np.abs(dd)))
    q=np.array(raw)
    np.savetxt(out/'Clearance.csv',q,delimiter=',',fmt=['%d','%.3f','%.4f','%.4f','%.4f','%.4f'],header='Frame,Minimum underbody gap mm,Least side space m,Body x m,Body y m,Body z m',comments='')
    return {'low_body_grid_mm':[42,34],'lower_envelope_samples':len(v),'frames_checked':len(raw),
            'min_ground_clearance_mm':round(float(q[:,1].min()),2),'at_frame':int(q[np.argmin(q[:,1]),0]),
            'min_lower_body_distance_to_barrier_m':round(float(q[:,2].min()),3),
            'minimum_tyre_centre_to_white_line_m':round(float(np.min(wheel)),3)}
def inspect_cuts():
    exitlist=[]
    for i,start,end,title,sector,mode in shots():
        rows=lenses[start:end]
        assert int(np.min(rows[:,1]))==i and int(np.max(rows[:,1]))==i
        edge=np.linalg.norm(rows[:,2:5]-rows[:,-3:],axis=1)
        t=np.arange(start+1,end+1)
        v=np.interp(t,ts,run['speed'])*3.6
        for fr in [start+1,(start+end+1)//2,end]:
            sc.frame_set(fr)
            assert sc.camera.name==title,(fr,sc.camera.name,title)
            e=lenses[fr-1]
            assert np.linalg.norm(np.array(sc.camera.location)-e[2:5])<.00042
            assert abs(e[9]-sc.camera.data.lens)<.002
            bodyloc=np.array(body.location)
            assert np.linalg.norm(bodyloc-np.array([np.interp(fr,ts,y) for y in run['position'].T]))<.00026
        exitlist.append([i+1,title,sector,start+1,end,round(start/30,4),round(end/30,4),round(float(v.min()),2),round(float(v.max()),2),round(float(min(rows[:,9])),3),round(float(max(rows[:,9])),3)])
    with open(out/'Shots.csv','w',newline='') as f0:
        w=csv.writer(f0)
        w.writerow(['Camera','Title','Sector','First frame','Last frame','Start s','End s exclusive','Min km/h','Max km/h','Min lens mm','Max lens mm']);w.writerows(exitlist)
    return {'cameras':len(exitlist),'marker_and_transform_samples':3*len(exitlist)}

def verify_assets():
    missing=[]
    external=[]
    for im in bpy.data.images:
        if im.source=='FILE'and im.users>0 and not im.packed_file:
            external.append(im.name)
            if not Path(bpy.path.abspath(im.filepath)).is_file():missing.append(im.filepath)
    for source in bpy.data.sounds:
        if not source.packed_file:
            external.append(source.name)
            if not Path(bpy.path.abspath(source.filepath)).is_file():missing.append(source.filepath)
    if sc.sequence_editor:
        strips=[(s.name,int(s.frame_start),int(s.frame_final_duration))for s in sc.sequence_editor.strips if s.type=='SOUND']
    else:strips=[]
    return dict(standalone=(not external and not bpy.data.libraries),missing=missing,external=external,
                packed_images=len([x for x in bpy.data.images if x.packed_file]),
                packed_sounds=len([x for x in bpy.data.sounds if x.packed_file]),strips=strips)
def animation():
    assert sc.render.fps==30 and sc.render.fps_base==1.
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1920,1080,100)
    assert sc.frame_start==1 and sc.frame_end==900
    assert np.all(np.isfinite(lenses))and all(np.all(np.isfinite(v))for v in run.values())
    inner=[]
    for k,name in enumerate(['Caracciola-Karussell','Brünnchen','Pflanzgarten I','Sprunghügel']):
        t=(run['part']==k)&(np.abs(np.rint(ts)-ts)<1.e-5)
        spd=3.6*run['speed'][t]
        roll=np.degrees(run['bank'][t])
        inner.append({'name':name,'start':int(ts[t][0]),'end':int(ts[t][-1]),
            'distance_along_road_m':round(np.ptp(run['chain'][t]),3),
            'speed_range_kph':[round(float(spd.min()),2),round(float(spd.max()),2)],
            'max_abs_bank_deg':round(float(abs(roll).max()),2),
            'peak_rpm':int(round(np.max(run['rpm'][t]))),
            'shifts':int(np.count_nonzero(np.diff(run['gear'][t])))})
    return dict(fps=30,frames=[1,900],frame_size=[1920,1080],sectors=inner)
def main():
    report={'file':Path(bpy.data.filepath).name, 'blender':bpy.app.version_string,
            'scope':'Numeric checks on selected samples in this film. Not a laser scan of the vehicle or a certified physics simulation.'}
    for name,fn in [('contents',verify_assets),('timeline',animation),('cuts',inspect_cuts),('driver',rider),('vehicle',inspect_road)]:
        report[name]=fn()
        log(name,str(report[name])[:420])
    (out/'Preflight.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    assert not report['contents']['missing']
    if os.getenv('PACKED'):
        assert report['contents']['standalone'] and len(report['contents']['strips'])==4
        assert all(x[1:]==(1,900) for x in report['contents']['strips'])
    assert report['vehicle']['min_ground_clearance_mm']>0
    assert report['vehicle']['min_lower_body_distance_to_barrier_m']>0
    assert report['driver']['minimum_sampled_trouser_to_wheel_rim_mm']>0
    log('Checked',out)
if __name__=='__main__':main()

