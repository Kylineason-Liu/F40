"""Cut list in 30 fps frames. Separate physical cameras remove interpolation through edits."""
from cinema import *
def beat(n):return int(round((n+3)*30*60/140))
CUTS=[
 (0,'01  /  Speedline','K','rig'),
 (beat(0),'02a  /  Caracciola','K','establish'),
 (beat(4),'02b  /  Banking','K','crane'),
 (beat(8),'03  /  Out of the bowl','K','track'),
 (beat(16),'04  /  Brünnchen I','B','long'),
 (beat(24),'05  /  Five speed','B','cabin'),
 (beat(28),'06  /  Down the chute','B','lead'),
 (beat(34),'07  /  Brünnchen II','B','apex'),
 (beat(40),'08  /  Into the trees','P','pace'),
 (beat(46),'09  /  Crest','P','onboard'),
 (beat(49),'10  /  Compression','P','tele'),
 (beat(53),'11  /  Sprunghügel','P','fly'),
 (beat(59),'12  /  To Bellof','P','finish')]
def shots():
    for n,(b,title,sector,mode) in enumerate(CUTS):
        yield n,b,CUTS[n+1][0] if n<len(CUTS)-1 else 900,title,sector,mode
def cfg(mode,u,frame,t,d,car,R,r):
    rel=lambda x,y,z:car+R@np.array([x,y,z])
    def track(station,lat,h):
        return r.xyz(station,lat,h,ground=True)
    def angle(x,y,z):return np.r_[x,y,z]
    sec=frame/30
    # Small natural shake, rigidly mounted on the body for close shots.
    def jitter(a):
        return a*np.array([sin(sec*17.14)*.67+.21*sin(sec*46.3),sin(sec*13.6+.2)*.58+sin(sec*47.1)*.18,sin(sec*23.3)*.79+sin(sec*57.8)*.27])
    look=rel(.12,0,.024)
    roll=0
    if mode=='rig':
        # A rigid front-left mount gives the tyre a fixed visual reference.
        c=rel(2.449,1.29,-.138)
        look=rel(1.315,.845,-.139)
        lens,stop=41.3,6.3
    if mode=='establish':
        # The open interior of the Karussell is a recognisable aerial landmark.
        c=np.array([-720.-15.1*u,347.+12.2*u,79.-6.1*u])
        look=np.array([-707.75-10.54*u,427.2-1.88*u,8.3])
        lens,stop=25.6+.34*u,6.3
    if mode=='crane':
        c=track(t+9.71-2.92*u,7.34+2.48*u,2.48-1.47*u)
        lens,stop=55.-1.4*u,5.6
        look=rel(.33,0,.068)
        roll=-.036
    if mode=='track':
        c=track(t-6.45-1.91*u,d-2.95+3.05*u,1.27-.52*u)+jitter(.008)
        look=rel(-.54,.01,.074)+jitter(.004)
        lens,stop=49+8*u,5.6
        roll=-.21*math.asin(R[2,1])
    if mode=='long':
        c=track(2291.3,15.9,13.83)+jitter(.002)
        lens,stop=242-174*(u**1.22),7.1
        look=rel(.4-.19*u,.078,.069)+jitter(.009)
    if mode=='cabin':
        pan=smooth(.16,.841,u)
        c=rel(-.067+.027*u,-.193-.119*u,.388+.038*u)+jitter(.00235)
        look=rel(.546-.12*pan,.286-.258*pan,.181-.229*pan)+jitter(.0023)
        lens,stop=25.15+3.57*pan,3.22
        roll=-math.asin(R[2,1])
    if mode=='lead':
        c=track(t+8.19-2.742*u,d-2.61+.14*u,.308+.153*u)+jitter(.0075)
        look=rel(.49,.073,.057)+jitter(.0044)
        lens,stop=57.1-19.13*u,4.35
        roll=-.19*math.asin(R[2,1])
    if mode=='apex':
        c=track(2478.1,-7.26,1.015)+jitter(.0016)
        look=rel(.18,0,-.04)+jitter(.006)
        lens,stop=27.8+16.5*(2*u-1)**2,7.1
    if mode=='pace':
        c=track(t-2.4-7.85*u,d-4.95+.71*u,.66+2.75*u)+jitter(.011)
        look=rel(-.23+.76*u,.04,.075)+jitter(.007)
        lens,stop=35+21*u,5.6
        roll=.014*math.sin(u*pi)
    if mode=='onboard':
        c=rel(.202,.341,.433)+jitter(.0017)
        look=rel(7.0,.359,.205)+jitter(.0162)
        lens,stop=20.3,6.7
        roll=-math.asin(R[2,1])
    if mode=='tele':
        c=track(3336.4,8.3,2.72)+jitter(.0017)
        look=rel(.36,.10,.1)+jitter(.014)
        lens,stop=260.-158.*(u**1.54),7.5
    if mode=='fly':
        # Low tracking arm opens on the driver side, crossing the centreline
        # as the nose comes up on the approach to the second jump.
        slide=3.925-5.606*u+.159*math.sin(tau*u)
        c=track(t+6.514+1.354*u,d+slide,.766-.329*u+.318*smooth(.64,1.01,u))+jitter(.0092)
        look=rel(.474,-.02*slide,.063)+jitter(.0047)
        lens,stop=39.64+18.85*u,4.91
        roll=-.28*math.asin(R[2,1])
    if mode=='finish':
        lift=smooth(836.,904.,frame)
        c=track(3807.1+2.21*lift,6.27,1.18+6.60*lift)+jitter(.001)
        delta=abs(t-3807.1)
        lens,stop=32.6+(1.79-.665*lift)*(np.sqrt(delta**2+7**2)-7),6.3
        look=rel(.38-.93*u+1.5*lift,-.98*lift,.067+.816*lift)+jitter(.0032)
    return c,look,lens,stop,roll
def camera_samples(r,mode,b,e,x):
    # Supply endpoint padding so a rolling wheel or chase camera cannot
    # blur into the following shot.
    ids=np.where((x['frame']>=b+.51)&(x['frame']<=e+.49))[0]
    ts=x['frame'][ids]
    positions=[];quats=[];optics=[];target=[]
    for i,fr in zip(ids,ts):
        u=np.clip((fr-b-1.)/(e-b-1),0,1)
        c,look,lens,stop,tilt=cfg(mode,u,fr,float(x['chain'][i]),float(x['offset'][i]),x['position'][i],x['body_matrix'][i],r)
        direction=V(look-c)
        q=direction.to_track_quat('-Z','Y')@Q((0,0,1),tilt)
        if mode=='rig':
            # Attach to sprung mass, not the steering knuckle. This keeps
            # real suspension and steering motion visible against the fender.
            lift,bank,pitch=x['chassis'][i]
            R=M(x['body_matrix'][i].tolist())
            sprung=R@M.Rotation(float(pitch),3,'Y')@M.Rotation(float(bank),3,'X')
            origin=V(x['position'][i])+R@V((0,0,lift))
            c0=R.transposed()@V(c-x['position'][i]);q0=R.transposed()@V(look-x['position'][i])
            c=np.array(origin+sprung@c0);look=np.array(origin+sprung@q0)
            direction=V(look-c)
            q=sprung.to_quaternion()@(q0-c0).to_track_quat('-Z','Y')
        positions.append(c);quats.append(q[:]);target.append(look)
        focus=direction.length
        if mode=='cabin':
            # Pull off the leather rim to the knuckles at the gate as the
            # right hand sweeps in. Use distance along the optical axis.
            rack=smooth(.373,.71,u)
            ctr=np.array([.462,.319,.201])*(1.-rack)
            ctr+=np.array([.414+x['lever'][i,0],.014,.035])*rack
            center=x['position'][i]+x['body_matrix'][i]@ctr
            focus=float(np.dot(center-c,look-c)/direction.length)
        optics.append([lens,stop,focus])
    return ts,np.asarray(positions),coherent(quats),np.array(optics),np.asarray(target)
def install(sc,roads,x):
    col=collection('20  /  Action cameras')
    sc.timeline_markers.clear()
    trace=[]
    for n,b,e,title,k,mode in shots():
        ts,loc,q,o,target=camera_samples(roads[k],mode,b,e,x)
        cam=bpy.data.cameras.new(title)
        obs=obj(title,cam,col)
        obs.rotation_mode='QUATERNION'
        obs.data.clip_start=.025;obs.data.clip_end=2600
        cam.sensor_width=36.;cam.sensor_fit='HORIZONTAL';cam.display_size=.29
        cam.dof.use_dof=True
        cam.dof.aperture_blades=9;cam.dof.aperture_ratio=1.
        cam.passepartout_alpha=1.
        key(obs,'location',ts,loc)
        key(obs,'rotation_quaternion',ts,q)
        key(cam,'lens',ts,o[:,0])
        key(cam.dof,'aperture_fstop',ts,o[:,1])
        key(cam.dof,'focus_distance',ts,o[:,2])
        marker=sc.timeline_markers.new(title,frame=b+1)
        marker.camera=obs
        if not n:sc.camera=obs
        for j,t in enumerate(ts):
            if abs(t-round(t))<.0001:trace.append([int(t),n,*loc[j],*q[j],*o[j],*target[j]])
    sc.frame_set(1)
    return np.array(trace)

