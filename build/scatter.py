"""Place full 3D crowns from the one-metre height returns in the LVermGeoRP data.
This preprocessing step uses SciPy. Blender consumes the prepared stand table.
"""
from roads import *
from ringspec import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,maximum_filter,map_coordinates
from collections import defaultdict
rng=np.random.default_rng(25084169)
plants=defaultdict(list)
q=np.load(AS/'Survey'/'Terrain.npz')
ground=q['floor']*.01
height=q['height']*.2
routes=load()
def grid(field,points):
    return map_coordinates(field,[1499.5-points[:,1],1499.5+points[:,0]],order=1,mode='nearest',prefilter=False)
def guide():
    pt=[];ts=[];bounds=[];sign=[];comp=[];ris=[];centre=[]
    for k,r in routes.items():
        s=np.arange(*BUILT[k],.75)
        sign.append(np.full(len(s),ord(k)))
        ts.append(s)
        pt.append(r.xy(s))
        ris.append(r.u(s))
        bounds.append(np.stack([r.rail(s,1),r.rail(s,-1)],axis=1))
        centre.append(r.w(s))
        a,b=FILM[k]
        comp.append(r.xy(np.arange(a,b,1.7)))
    return cKDTree(np.concatenate(pt)),np.concatenate(bounds),np.concatenate(ris),np.concatenate(ts),np.concatenate(sign),np.concatenate(centre),cKDTree(np.concatenate(comp))
allroad,rails,tangent,station,kid,width,froad=guide()
def distance(q):
    near,j=allroad.query(q,workers=4)
    direction=(q-allroad.data[j])*tangent[j,::-1]*[-1,1]
    d=direction.sum(1)
    return near,j,d,rails[j,(d<0).astype('i')]
def place(name,x,y,z,scale,ang=None,lean=0):
    if ang is None:ang=rng.uniform(0,6.283185)
    plants[name].append((x,y,z,*scale,rng.uniform(-lean,lean),rng.uniform(-lean,lean),ang))
def canopy():
    H=gaussian_filter(np.minimum(height,41),.9)
    mask=(H==maximum_filter(H,size=7))&(H>4.4)
    j,i=np.where(mask)
    xy=np.c_[i-1499.5,1499.5-j]
    dr=froad.query(xy,workers=4)[0]
    # Infill in even-age stands without overpopulating the far field.
    sel=dr<240.
    xy=xy[sel];i,j=i[sel],j[sel];dr=dr[sel]
    size=np.clip(.44*H[j,i]+.56*height[j,i],4.7,37.7)
    base=grid(ground,xy)
    grad=(H[j+3,i]+H[j-3,i]+H[j,i+3]+H[j,i-3])/(4*size)
    ds,ids,lateral,safe=distance(xy)
    for k,(x,y) in enumerate(xy):
        h=size[k];z=base[k]
        s=station[ids[k]]
        margin=safe[k]+.98
        if kid[ids[k]]==ord('K') and lateral[k]>0 and -130<s<236:margin=width[ids[k]]+1.7
        if ds[k]<margin:continue
        if kid[ids[k]]==ord('B') and lateral[k]>0 and ds[k]<59 and 2190<s<2440 and h<8:continue
        if dr[k]>208 and rng.random()<.33:continue
        # Steep, narrow density peaks suggest conifers. The wider crowns
        # are deciduous estimates. The survey does not include tree species.
        needle=grad[k]<.738+rng.uniform(-.12,.14)
        radius=np.clip(h*rng.uniform(.154,.256),1.3,6.1)
        if needle:
            name=rng.choice(['fir_sapling_medium_a_LOD1','fir_sapling_medium_a_LOD2'])
            shape=10.86 if name.endswith('1') else 10.0
            w=np.clip(radius*.44,.565,2.68)
        else:
            name='tree_small_02_LOD1'
            shape=5.24
            w=np.clip(radius*.712,1.,4.68)
        scale=(w*rng.uniform(.83,1.13),w*rng.uniform(.82,1.12),(h+.83)/shape)
        place(name,x,y,z-.49,scale,lean=.061)
        if dr[k]<90 and h>10 and rng.random()<.63:
            # Uneven second-storey growth and natural crown gaps.
            offset=rng.uniform(-2.86,2.86,2)
            sz=rng.uniform(.42,.79)
            place(name,x+offset[0],y+offset[1],z-.85,(scale[0]*.75,scale[1]*.86,scale[2]*sz),lean=.093)
    print('Canopy',sum(len(v)for v in plants.values()),flush=True)
def wood():
    # Small topographic returns and natural regeneration screen trunks at
    # the edge of the forest; the grass median and paved areas stay open.
    for k,r in routes.items():
        a,b=FILM[k]
        for h in (1,-1):
            n=round((b-a)*5.05)
            t=rng.uniform(a,b,n)
            x=r.rail(t,h)
            d=(x+1.27+np.minimum(rng.exponential(6.5,n),19))*h
            pts=r.xy(t,d)
            hp=grid(height,pts)
            base=grid(ground,pts)
            limit=distance(pts)
            for i,(X,Y) in enumerate(pts):
                if limit[0][i]<limit[3][i]+.8:continue
                if k=='K' and h>0 and -172<t[i]<240:continue
                if k=='B' and h>0 and 2195<t[i]<2645:continue
                if k=='P' and h>0 and 3286<t[i]<3495 and abs(d[i])<24:continue
                if hp[i]<1.5 and rng.random()<.85:continue
                p=rng.random()
                if p<.12:
                    q=rng.uniform(.21,.91)
                    spec=rng.choice(['shrub_01_c_LOD3','shrub_04_a_LOD2','fern_02_a','fern_02_d'])
                    scale=(q*2.3,q*2.3,q*2.46)
                elif p<.33:
                    spec='tree_small_02_LOD1'
                    q=rng.uniform(.54,1.51)
                    scale=(q,q*rng.uniform(.82,1.08),q*.84)
                elif p<.59:
                    q=rng.uniform(.21,.64)
                    spec='fir_sapling_medium_a_LOD2'
                    scale=(q,q,q*.79)
                else:
                    spec=rng.choice(['shrub_02_a_LOD2','shrub_02_b_LOD2','shrub_02_c_LOD2'])
                    q=rng.uniform(.72,2.5)
                    scale=(q,q*rng.uniform(.76,1.13),q*rng.uniform(.71,1.29))
                zz=base[i]
                if abs(d[i])<r.w(t[i])+10:zz=min(zz,float(r.ground(t[i],d[i])))
                place(spec,X,Y,zz-.115,scale,lean=.13)
    print('Tree line',sum(len(v)for v in plants.values()),flush=True)
def trim():
    count=0
    for k,r in routes.items():
        a,b=FILM[k]
        for h in (1,-1):
            # Sparse and dense tussocks with sloping bases. Match the edge
            # of the concrete strip and the white paint without crossing it.
            n=int((b-a)*32)
            s=rng.uniform(a,b,n)
            w=r.w(s)
            cb=kerb(s,k,h)
            skirt=1.70 if k=='P' else 2.18
            if k=='B' and h==1:skirt=2.6
            d0=w+np.maximum(.69,cb*skirt+.17)
            end=np.minimum(w+7.75,r.rail(s,h)+1.58)
            radius=rng.random(len(s))**1.42
            d=d0+np.maximum(end-d0,.1)*radius
            a0=np.maximum(.04,d-d0)
            density=.51+.26*np.sin(.119*s+2*d)+.16*np.sin(.57*s-d*6)+.09*np.sin(7*d+1.74*s)
            visible=(d<end)&(rng.random(n)<np.clip(.68+density*.58,.36,1))
            visible&=~((d>r.rail(s,h)+.53)&(d<r.rail(s,h)+1.27))
            if k=='B' and h>0:
                visible&=~((s>2228)&(s<2389)&(d>r.rail(s,h)-3.9))
                visible&=~((s>2480)&(s<2612)&(d<w+5.13))
            if k=='B' and h<0:visible&=~((s>2310)&(s<2375)&(d>w+3.26)&(d<w+6.37))
            if k=='P' and h>0:visible&=~((s>3283)&(s<3453)&(d>r.rail(s,h)+.6))
            d*=h
            q=r.xyz(s,d,ground=True)
            slope=(r.ground(s,d+.28)-r.ground(s,d-.28))/.56
            tx=r.u(s)
            pitch=(r.ground(s+.3,d)-r.ground(s-.3,d))/.6
            for i in np.where(visible)[0]:
                n0=rng.random()
                X,Y,Z=q[i];count+=1
                if n0<.76:
                    name='Fescue'+str(rng.integers(0,5))
                    z0=.58+density[i]*.68+.29*rng.random()
                    w0=rng.uniform(1.28,2.32)
                    scale=(w0,w0*.84,z0)
                elif n0<.93 or abs(d[i])<w[i]+1.5:
                    name=rng.choice(['grass_medium_02_a','grass_medium_02_d','grass_medium_02_b','grass_medium_02_e'])
                    w0=.29+1.04*rng.random()
                    scale=(w0,w0,rng.uniform(.17,.43))
                else:
                    name=rng.choice(['fern_02_d','shrub_01_d_LOD3','shrub_04_a_LOD2'])
                    w0=.48+.71*rng.random()
                    scale=(w0,w0,.23+.63*rng.random())
                pz=Z-.029
                ang=np.arctan2(tx[i,1],tx[i,0])
                fwd=np.arctan(pitch[i])
                direction=1 if rng.random()<.5 else -1
                plants[name].append((X,Y,pz,*scale,np.arctan(slope[i])*direction,-fwd*direction,ang+(np.pi if direction<0 else 0.)))
    print('Verge',count,flush=True)
if __name__=='__main__':
    canopy();wood();trim()
    np.savez_compressed(AS/'Survey/Stand.npz',**{k:np.asarray(v,'f') for k,v in plants.items() if len(v)})
    print({k:len(v)for k,v in plants.items()})

