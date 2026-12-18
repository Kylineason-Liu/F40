"""Distant woodland and summer colour at the field margins.
This standalone preprocessing step extends the crown points beyond the near forest.
It may be repeated. All data is read from the prepacked local relief.
"""
from scatter import *
def ridges():
    H=gaussian_filter(np.minimum(height,44.),1.1)
    mask=(H==maximum_filter(H,size=8))&(H>3.)
    j,i=np.where(mask);p=np.c_[i-1499.5,1499.5-j]
    dx=p[:,0]+687;dy=p[:,1]-410
    r=np.hypot(dx,dy)
    ok=((dy>94)&(np.abs(dx-.29*dy)<dy*.94+63)&(r<1125))|(r<367)
    ok|=(np.hypot(p[:,0]-650,p[:,1]-150)<361)|(np.hypot(p[:,0]-620,p[:,1]+64)<234)
    ok|=(np.hypot(p[:,0]-237,p[:,1]+375)<399)|(np.hypot(p[:,0]+113,p[:,1]+819)<438)
    i=i[ok];j=j[ok];p=p[ok]
    dr=froad.query(p,workers=4)[0]
    ds,ids,side,limit=distance(p)
    hh=np.clip(.43*H[j,i]+.57*height[j,i],4.2,39.6)
    part=(dr>=239.)&(ds>limit+2.5)
    pts=p[part];hh=hh[part]
    alt=grid(ground,pts)
    for (x,y),z,h in zip(pts,alt,hh):
        if rng.random()<.40:
            name='fir_sapling_medium_a_LOD2'
            w=np.clip(h*rng.uniform(.076,.12),.68,2.7)
            scale=(w,w*rng.uniform(.73,1.13),.1*h)
        else:
            name='tree_small_02_LOD1'
            w=np.clip(h*rng.uniform(.103,.175),1.,4.6)
            scale=(w,w*rng.uniform(.79,1.13),h/5.24)
        place(name,x,y,z-.23,scale,lean=.064)
    print('Valley trees',len(pts))
def cluster():
    # Two canopy accents in the double-fenced island, visible on the aerial.
    for x,y,r,z in [(-701.32,456.13,2.43,2.34),(-703.29,455.51,1.26,1.57),(-664,487,1.41,1.53)]:
        place('tree_small_02_LOD1',x,y,grid(ground,np.array([[x,y]]))[0]-.30,(r,r,z),lean=.037)
    for key,a,b,h,n in [('K',-9,197,-1,336),('K',169,296,1,54),('B',1967,2261,-1,197),
                        ('B',2379,2601,1,131),('P',3126,3256,-1,119),('P',3788,3962,1,189),('P',3805,4009,-1,164)]:
        r=routes[key]
        s=rng.uniform(a,b,n)
        d=h*(r.rail(s,h)+rng.uniform(1.84,9.64,n))
        pts=r.xy(s,d)
        hp=grid(height,pts)
        base=grid(ground,pts)
        for j,((x,y),z) in enumerate(zip(pts,base)):
            q=rng.random()
            # Low-level infill, preserving clear lines across grass fields.
            sz=np.clip(hp[j],1.2,18)
            if hp[j]>4 and abs(d[j])>r.rail(s[j],h)+3.29 and q<.34:
                w=np.clip(.109*sz,.55,1.92)
                place('tree_small_02_LOD1',x,y,z-.34,(w,w,sz/6.45),lean=.12)
            else:
                sp=rng.choice(['shrub_02_b_LOD2','shrub_02_c_LOD2'])
                w=rng.uniform(.84,2.21)
                place(sp,x,y,min(z,r.ground(s[j],d[j]))-.22,(w,w*.78,w*rng.uniform(.83,1.27)),lean=.187)
    # Fine patchy blades and occasional seed heads. No straw on the kerbs.
    for key,lo,hi,h0 in [('K',-3,172,1),('B',2207,2262,-1),('B',2205,2411,1),('B',2430,2541,-1),
                        ('P',3101,3347,1),('P',3470,3605,-1),('P',3770,3972,-1),('P',3770,3968,1)]:
        r=routes[key]
        n=int((hi-lo)*(19 if key=='K' else 39))
        s=rng.uniform(lo,hi,n);w=r.w(s);ra=r.rail(s,h0)
        initial=w+.65+kerb(s,key,h0)*1.11
        limit=ra-.16
        if key=='B' and h0>0:limit-=3.82*(s<2386)
        if key=='K':limit=np.minimum(limit,w+8.3)
        d=initial+np.maximum(.07,limit-initial)*rng.random(n)
        p=r.xyz(s,d*h0,ground=True)
        tilt=np.arctan((r.ground(s,d*h0+.4)-r.ground(s,d*h0-.4))/.8)
        along=np.arctan((r.ground(s+.38,d*h0)-r.ground(s-.38,d*h0))/.76)
        angle=np.arctan2(r.u(s)[:,1],r.u(s)[:,0])
        for j in np.where(d<limit)[0]:
            k0=.79+.57*np.sin(.431*s[j]+d[j]*1.43)+.26*np.sin(s[j]*2.47-d[j])
            x,y,z=p[j]
            if not key=='K' and rng.random()<.107:
                name=rng.choice(['grass_medium_02_a','grass_medium_02_d','grass_medium_02_b','grass_medium_02_e'])
                w0=rng.uniform(.38,.98)
                z0=rng.uniform(.163,.573)*max(.8,k0)
            else:
                name='Fescue'+str(rng.integers(0,5));w0=rng.uniform(1.4,2.5)
                z0=(.57 if key=='K' else 1.)*(.91+.67*k0)
            v=rng.choice([-1.,1.])
            plants[name].append((x,y,z-.022,w0,w0*.813,z0,tilt[j]*v,-along[j]*v,angle[j]+(np.pi if v<0 else 0.)))
def main():
    ridges()
    cluster()
    print('Extra plants',sum(len(v)for v in plants.values()))
    np.savez_compressed(AS/'Survey/Ridge.npz',**{k:np.asarray(v,'f') for k,v in plants.items() if len(v)})
if __name__=='__main__':main()

