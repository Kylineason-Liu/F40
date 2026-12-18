"""Independent check of tyre planes from the rendered geometry.
Use rubber vertices to identify the axle, not the commanded wheel-angle data.
"""
from pathlib import Path
import sys,os
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
import bpy,numpy as np,math,csv,json
from cinema import *
def wheel_mesh_axis(obj):
    me=obj.data
    pts=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',pts)
    v=pts.reshape(-1,3)
    s=np.linalg.norm(v[:,[0,2]],axis=1)
    # The complete 192-vertex outer tread ring. Its plane's principal
    # normal is unchanged by spin around that same axis.
    band=v[abs(s-s.max())<.00004]
    assert len(band)>=180
    val,q=np.linalg.eigh(np.cov(band.T))
    u=q[:,0]
    if u[1]<0:u=-u
    log('Carcass',obj.name,'points',len(band),'width',np.round(np.ptp(band,axis=0),4).tolist(),'axis',u.round(6).tolist())
    return u
def run():
    dest=Path(os.getenv('AUDIT_DIR',ROOT/'output/Checks'))
    dest.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    sc.frame_set(1)
    wheels=[sc.objects['Car • Rim '+x] for x in ['FL','FR','RL','RR']]
    axes=[wheel_mesh_axis(o) for o in wheels]
    cabin=sc.objects['F40 | Steering wheel']
    q=np.load(AS/'Run.npz')
    j=np.where(np.abs(q['frame']-np.round(q['frame']))<.00001)[0]
    results=[]
    speed=q['speed'][j];data=q['yaw'][j]
    full=os.getenv('SAMPLES')
    for fr in (range(1,901) if not full else [int(m)for m in full.split()]):
        sc.frame_set(fr)
        dep=bpy.context.evaluated_depsgraph_get()
        world=sc.objects['F40 | Road'].evaluated_get(dep)
        up=np.asarray(world.matrix_world.to_3x3())[:,2]
        v=[np.array(o.evaluated_get(dep).matrix_world.to_3x3())@a for o,a in zip(wheels,axes)]
        rear=norm(v[2]+v[3])
        forward=np.cross(rear,up)
        angles=[np.degrees(np.arctan2(-u.dot(forward),u.dot(rear))) for u in v]
        driver=np.rad2deg(cabin.evaluated_get(dep).rotation_axis_angle[0])
        results.append([fr,(fr-1)/30,speed[fr-1]*3.6,*angles,driver,*np.degrees(data[fr-1])])
        if fr in (1,17,39,64,110,119,174,245,304,399,436,476,503,647,710,769,834):log('Measured L,R,rears,hand',fr,np.round(results[-1][3:8],4))
    a=np.array(results)
    if not full:
        err=float(np.abs(a[:,3:5]-a[:,8:]).max())
        peak=np.argmax(a[:,:],axis=0)
        log('Max difference from control channel',round(err,6))
        with (dest/'Steering.csv').open('w',newline='')as f:
            w=csv.writer(f);w.writerow(['Frame','Seconds','Speed km/h','FL deg','FR deg','RL deg','RR deg','Handwheel deg','FL input deg','FR input deg'])
            for r in results:w.writerow([r[0],*map(lambda x:round(float(x),6),r[1:])])
        assert err<.20
if __name__=='__main__':run()

