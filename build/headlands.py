"""Second-storey trees on wooded slopes and along the two crests.
Regenerate with NumPy and SciPy outside Blender. The height survey supplies
the gaps. The forest species, exact crown shape and age mix are estimates.
"""
from scatter import *
def fill():
    stand=np.load(AS/'Survey/Stand.npz')
    major=np.vstack([v for name,v in stand.items()if name.startswith(('tree','fir'))])
    bases=cKDTree(major[:,:2])
    accepted=[]
    follow=[
     ('K',-62,213,-1),('K',159,296,1),
     ('B',2113,2544,-1),('B',2356,2485,1),
     ('P',3002,3430,-1),('P',3029,3226,1),('P',3356,3449,1),
     ('P',3548,3974,-1),('P',3582,3971,1)]
    for label,lo,hi,side in follow:
        r=routes[label]
        s=np.arange(lo,hi,.21)
        n=len(s)
        s+=rng.uniform(-.097,.097,n)
        edge=r.rail(s,side)
        w=r.w(s)
        d0=np.maximum(edge+3.2,w+5.96)
        # Trunks stay behind the fences and service routes.
        extra=rng.uniform(.17,23.,n)
        d=side*(d0+extra)
        xy=r.xy(s,d)
        di=bases.query(xy,workers=3)[0]
        h=grid(height,xy)
        dz=grid(ground,xy)
        dr,idx,lat,bar=distance(xy)
        ok=(dr>bar+2.47)&(di>2.68)&(h>6.18)
        if label=='K':ok&=(s>5.)|(extra>3.95)
        if side>0 and label=='B':ok&=(s>2377.)&(s<2463.)
        if side<0 and label=='B':ok&=(np.abs(s-2478)>10.)&((s<2343.)|(s>2392.))
        if side<0 and label=='P':ok&=(np.abs(s-3807.)>10.)
        if side>0 and label=='P':ok&=(np.abs(s-3807.)>12.)&(np.abs(s-3336.)>14.)
        for j in np.flatnonzero(ok):
            x,y=xy[j]
            if any((x-a)**2+(y-b)**2<delta**2 for a,b,delta in accepted[-66:]):continue
            high=h[j]
            z=dz[j]-.27
            if high>11.5 and rng.random()<.441:
                # The top of the return may already belong to the mature
                # tree immediately behind this younger tree.
                high*=rng.uniform(.59,.927)
            high=np.clip(high+rng.normal(.18,.83),5.4,34.6)
            width=np.clip(rng.uniform(.155,.213)*high,1.33,4.86)
            if rng.random()<.357:
                name=rng.choice(['fir_sapling_medium_a_LOD1','fir_sapling_medium_a_LOD2'])
                w0=np.clip(width*.467,.64,2.82)
                scale=(w0,w0*rng.uniform(.79,1.18),high/(10.879 if name.endswith('1')else 10.))
                place(name,x,y,z,scale,lean=.063)
            else:
                # The long axis of this broadleaf crown follows local -Y.
                # Occasional asymmetric branches reach toward the sun.
                w0=width*rng.uniform(.775,1.047)
                theta=np.arctan2(*r.u(s[j])[::-1])+(np.pi if side<0 else 0.)
                az=theta+rng.uniform(-1.41,1.41) if rng.random()<.73 else rng.uniform(-np.pi,np.pi)
                place('tree_small_02_LOD1',x,y,z,(w0,w0*rng.uniform(.863,1.11),high/5.23),ang=az,lean=.084)
            accepted.append((x,y,rng.uniform(2.63,5.01)))
    print('Supplementary stems',len(accepted))
    # Cones, scrub and clumps of uncut grass lapse into the shadow of the verge.
    for label,lo,hi,side in follow:
        r=routes[label]
        n=int((hi-lo)*1.45)
        s=rng.uniform(lo,hi,n)
        db=r.rail(s,side)+rng.uniform(1.81,10.92,n)
        xy=r.xy(s,db*side)
        ret=grid(height,xy)
        z=grid(ground,xy)
        near,ids,_,margin=distance(xy)
        for j in np.flatnonzero((ret>3.31)&(near>margin+1.82)):
            if label=='B' and side>0 and s[j]<2376:continue
            if label=='P' and abs(s[j]-3807)<15:continue
            if label=='B' and side<0 and 2340<s[j]<2394:continue
            if ret[j]>8.62 and rng.random()<.316:
                w=rng.uniform(.44,.84)
                name='fir_sapling_medium_a_LOD2'
                scale=w,w*.9,rng.uniform(.27,.713)
            else:
                name=rng.choice(['shrub_02_a_LOD2','shrub_02_b_LOD2','shrub_02_c_LOD2'])
                w=rng.uniform(1.13,3.09)
                scale=(w,.93*w,w*rng.uniform(.69,1.237))
            place(name,*xy[j],z[j]-.18,scale,lean=.133)
    np.savez_compressed(AS/'Survey/Boundary.npz',**{n:np.asarray(v,'f')for n,v in plants.items() if len(v)})
    print('Total',sum(len(q)for q in plants.values()))
if __name__=='__main__':fill()
