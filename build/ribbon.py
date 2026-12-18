"""Pavement, cast slabs and painted rumble strips in measured cross-sections."""
from cinema import *
import palette as pa
from palette import mat
from landcover import masks
from ringspec import *
def landscape():
    g=collection('11  /  Eifel • 1 m source terrain')
    for file,name,material in [('Landscape','Bare earth • road relief','Terrain'),('Distance','Eifel • distant crowns','Terrain')]:
        raw=np.load(AS/'Survey'/(file+'.npz'))
        xx=raw['x']
        x,y=np.meshgrid(xx,xx,indexing='ij')
        m=raw['elevation'].T.astype('f')*.01
        if file=='Distance':
            # Avoid intersecting the real canopy on the K approach. In
            # the distance break up the silhouette, not the albedo.
            s=smooth(1240,843,np.hypot(x+645,y-503))
            m=m-s*21.
        v=np.stack([x,y,m],axis=-1)
        uv=np.stack([x/3000+.5,y/3000+.5],axis=-1)
        if file=='Landscape':
            # Blend spatially continuous grass into clearings. The same
            # coordinate system drives both the road edge and the DTM.
            c=masks(x,y)
            grid(name,v,mat[material],g,uv,colors=c)
        else:
            grid(name,v,mat['Wooded background'],g,uv)
    log('Valley surface')
def run(r):
    k=r.name
    lo,hi=BUILT[k]
    col=collection('12'+k+'  /  '+r.labels+' • paving')
    for a,b in zip(TILES[k],TILES[k][1:]):
        s=np.linspace(a,b,3*(b-a)+1)[:,None]
        w=r.w(s)
        d=np.linspace(-1.,1.,48 if k=='K' else 24)[None,:]*(w+.127)
        v=r.xyz(s,d)
        uv=np.stack(np.broadcast_arrays((s-a)/(b-a),.5+d/14),axis=-1)
        surf=pa.asphalt(k,a,b)
        import pavement
        pavement.roadbed(surf,k,a,b)
        grid(f'{k}   |   Asphalt  {a} m',v,surf,col,uv)
    # Shoulder and gutter. The extra lip extends beneath every raised block.
    for side,label in [(1,'left'),(-1,'right')]:
        s=np.linspace(lo,hi,(hi-lo)*2+1)[:,None]
        w=r.w(s)
        z=w+.124
        u=np.array([0,.028,.063,.13,.21,.38,.55,.74,1.,1.17,1.38,1.67,2,2.4,2.95,3.55,4.15,4.87,5.78,6.49,7.35,8.41,9.48,10.73,11.91,13.2,14.8,16.6])[None,:]
        d=side*(z+u)
        v=r.xyz(s,d,ground=True)
        v[...,2]+=((r.z(s,side*z)-r.ground(s,side*z))*smooth(3.2,0.,u))-.012*smooth(.021,.14,u)-smooth(9.,16.,u)*1.38
        v[...,2]+=.0072*np.sin(s*1.33+d*26.)*smooth(.36,1.,u)
        uv=np.stack(np.broadcast_arrays(s,d),axis=-1)
        sa=.5*(s[:-1]+s[1:]);ua=.5*(u[:,1:]+u[:,:-1])
        ra=r.rail(sa,side);wa=r.w(sa)
        cob=kerb(sa,k,side)
        ids=np.zeros((len(sa),u.shape[1]-1),dtype='i')
        ids[(ua<.19) & (cob<.59)]=1
        ids[(ua>=.19)&(ua<.56)&(cob<.35)]=2
        ids[(ua+wa>ra+.58)&(ua+wa<ra+1.07)]=3
        ids[(ua+wa>ra+1.12) & (ua>6.6)]=4
        if k=='K':ids[(sa>-147)&(sa<278)&(ua>2.4)]=0
        if k=='K' and side==1:
            ids[(sa>2)&(sa<153)&(ua<.47)]=1
            ids[(sa>1)&(sa<155)&(ua>=.47)]=0
        if k=='B':
            if side>0:
                ids[(sa>2230)&(sa<2383)&(ua>(r.rail(sa,side)-wa-3.82))&(ua<ra-wa-.6)]=3
                ids[(sa>2483)&(sa<2607)&(ua<4.85)]=3
                ids[(sa>2187)&(sa<2603)&(ua+wa>ra+1.06)]=0
            else:
                ids[(sa>2310)&(sa<2375)&(ua>3.1)&(ua<6.3)]=2
        if k=='P':
            ids[(ua>1.125)&(ua<1.63)&(cob>.21)]=1
            if side>0:ids[(sa>3290)&(sa<3440)&(ua+wa>ra+.74)]=3
        grid(k+'   |   '+label+' • graded verge',v,[mat[n]for n in ['Verge','Drain pavers','Concrete','Gravel','Needles']],col,uv,ids=ids,flip=side<0,colors=masks(v[...,0],v[...,1],True))
        # Hairline drain beside white paint. Intervals include natural
        # red-to-white transitions as separate blocks, with shallow returns.
        for h,a,b in KERBS[k]:
            if h!=side or b<lo or a>hi:continue
            a=max(lo,a);b=min(hi,b)
            total=max(1,round((b-a)/2.02))
            ticks=np.linspace(a,b,6*total+1)
            seg=(b-a)/total
            ticks=np.sort(np.r_[ticks,ticks[6:-5:6]+.018,ticks[6:-5:6]-.018])
            s=ticks[:,None]
            peak=smooth(a,a+3.46,s)*smooth(b,b-3.46,s)
            q=np.array([.0,.038,.08,.125,.234,.47,.689,.79,.867,.935,.985,1.0,1.05])[None,:]
            d=(r.w(s)+.113+(.21+.835*peak)*q)*h
            v=r.xyz(s,d)
            prof=np.array([-.012,-.001,.004,.009,.021,.044,.067,.073,.081,.079,.058,.033,-.054])
            atJoint=np.abs(np.round((s-a)/seg)-(s-a)/seg)<.001
            v[...,2]+=peak*prof[None,:]+.0035-.011*atJoint-.036*(1-peak)
            uv=np.stack(np.broadcast_arrays(s,d),axis=-1)
            u=.5*(s[:-1]+s[1:])
            ids=((np.floor((u-a)/seg).astype('i')+int(a))%2)*np.ones((1,len(prof)-1),dtype='i')
            ids[:,-1]=2
            ids[np.diff(ticks)<.024,:]=2
            tint=np.ones((*d.shape,4),'f')
            tint[...,0]=q
            tint[...,1]=.47+.29*np.sin(4.31*s+.62*q)+.149*np.cos(.6355*s+1.69*q)+.054*np.cos(.071*s+34.2*q)
            tint[...,1]=np.maximum(.042,tint[...,1])
            grid(k+'   |   Kerb '+label+' • '+str(a),v,[mat[n]for n in ['Kerb red','Kerb chalk','Edge wear']],col,uv,ids=ids,flip=h<0,colors=tint)
            # Grey concrete grass-block apron behind the kerb.
            am=.58 if k=='P' else 1.04
            if k=='B' and side==1 and a>2460:am=1.43
            uvD=np.linspace(0,1,7)[None,:]
            d=(r.w(s)+.113+(.202+.835*peak)*1.003+uvD*(.15+peak*am))*side
            v=r.xyz(s,d,ground=True)
            v[...,2]+=(.031+.015*uvD-.106*(uvD**7))*peak-.016*(1.-peak)
            uv=np.stack(np.broadcast_arrays(s,d),axis=-1)
            grid(k+'   |   Kerb apron • '+str(a),v,mat['Drain pavers'],col,uv,flip=h<0)
    if k=='K':joints(r,col)
    log('Mapped asphalt',k)
def joints(r,col):
    # Expansion seals between the cambered concrete slabs.
    for i in range(43):
        s0=3.62*i-.13
        a,b=r.slabs(s0)
        d=np.linspace(float(a),float(b),21)[None,:]
        s=s0-np.deg2rad(6)*np.cos((s0-1)*.073)*d+np.array([-.009,.009])[:,None]
        v=r.xyz(s,d,.0031)
        grid('Karussell • transverse seam',v,mat['Joint'],col)
    s=np.linspace(-.62,152.33,541)[:,None]
    for d in r.slabs(s):
        sd=d+np.array([-.013,.013])[None,:]
        v=r.xyz(s,sd,.0036)
        grid('Karussell • bitumen transition',v,mat['Road black'],col)
def install(roads):
    landscape()
    for r in roads.values():run(r)

