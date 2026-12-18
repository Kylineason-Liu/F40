"""Verify unobstructed lines from tracking cameras to the moving shell.
Run on a separate, non-saving background instance after audit_film.py.
This tests centre-line geometry. The final image review also checks borders.
"""
from pathlib import Path
import os,sys
import bpy,numpy as np,csv
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from cinema import *
from cuts import shots
dest=Path(os.getenv('AUDIT_DIR',ROOT/'output/Checks'))
dest.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
q=np.load(AS/'Run.npz')
lens=np.load(AS/'Lenses.npy')
ts=q['frame'];idx=np.where(abs(ts-np.rint(ts))<.00001)[0]
p=q['position'][idx]
rot=q['body_matrix'][idx]
modes={i:mode for i,_,_,_,_,mode in shots()}
# The car itself and the pilot must be excluded from occluder queries.
base=scene.objects['F40 | Road']
for ob in [base,*base.children_recursive]:
    ob.hide_viewport=True
dep=bpy.context.evaluated_depsgraph_get()
dep.update()
step=int(os.getenv('EACH','1'))
rows=[]
for i,row in enumerate(lens):
    n=int(row[1]);label=modes[n]
    if label in ('cabin','onboard') or i%step:continue
    c=V(row[2:5])
    target=V(p[i]+rot[i]@np.array([.2,0,.13]))if label!='rig' else V(row[12:15])
    direction=(target-c).normalized()
    ray_length=(target-c).length-.051
    hit,x,normal,face,ob,_=scene.ray_cast(dep,c,direction,distance=ray_length)
    # Sample the near frustum as well. World coordinates here are camera
    # directions, not image-space reinterpretations of the finished picture.
    if not hit:
        from mathutils import Quaternion
        for u,v in ((-.73,.71),(-.74,-.71),(.74,.71),(.74,-.71)):
            rd=Quaternion(row[5:9])@V((u*18,v*10.125,-row[9])).normalized()
            test=scene.ray_cast(dep,c,rd,distance=min(1.26,ray_length))
            if test[0] and test[4].name.startswith('Stand •'):
                hit,x,normal,face,ob,_=test
                break
    rows.append((i+1,n+1,label,round(ray_length,3),ob.name if hit else '',round((x-c).length,3)if hit else ''))
    if i%100==0:log('Camera',i+1,len(rows))
with (dest/'Sightlines.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Frame','Camera','View','Target depth m','Intersection','Distance to hit m']);w.writerows(rows)
log('Sightlines',len(rows),'possible occlusions',len([q for q in rows if q[4]]))

