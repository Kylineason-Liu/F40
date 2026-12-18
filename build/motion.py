"""Bake road-following, suspension, braking and gear cues at 120 Hz.
These functions generate the timeline data consumed by the DCC and mix stages.
"""
from drive import *
from scipy.signal import cont2discrete
import math
OFFSETS=np.array([[1.225,.797,.306],[1.225,-.797,.306],[-1.225,.803,.325],[-1.225,-.803,.325]])
# Gear speeds from the Car and Driver 1991 US road test, mph per 1000 rpm.
STEP=np.array([0,7.,11.3,15.8,20.2,25.4])*1.609344
FRAME_PAD=.46667
IDS=['FL','FR','RL','RR']
h=1/(FPS*4.)
def spring(force,frequency=2.35,damp=.655):
    w=2*math.pi*frequency
    b,a,_=cont2discrete(([w*w],[1.,2*damp*w,w*w]),h,method='bilinear')
    impulse=np.asarray(force)
    return lfilter(b.ravel(),a,np.pad(impulse,(250,0),mode='edge'))[250:]
def xy_curve(road,q,tt,dd):
    # Project contact stations back onto the centreline, then recover
    # the horizontal normal offset. Two iterations suffice at wheel scale.
    for _ in (0,1,2):
        tangent=road.u(tt)
        diff=q-road.xy(tt)
        dd=(diff*tangent[...,::-1]*[-1,1]).sum(-1)
        tt=tt+(diff*tangent).sum(-1)/np.maximum(.45,1.-road.k(tt)*dd)
    return tt,dd
def chassis(road,t,d,direction,k):
    xy=road.xy(t,d)
    v=norm(direction-k[:,None]*1.225*direction[:,::-1]*[-1,1])
    normal=v[:,::-1]*[-1,1]
    vx=OFFSETS[:,0];vy=OFFSETS[:,1];R=OFFSETS[:,2]
    xx,yy=np.zeros_like(t),road.bank(t,d)
    for i in range(3):
        # Pitch about the left axle and bank about the forward axis.
        cp,sp=np.cos(xx)[:,None],np.sin(xx)[:,None]
        cb,sb=np.cos(yy)[:,None],np.sin(yy)[:,None]
        F=np.c_[v*cp,sp]
        L=np.c_[normal*cb-v*sp*sb,cp*sb]
        U=np.cross(F,L)
        patches=xy[:,None,:]+F[:,None,:2]*vx[None,:,None]+L[:,None,:2]*vy[None,:,None]
        ss,dd=xy_curve(road,patches,t[:,None]+vx[None,:],d[:,None]+vy[None,:])
        heights=roadheight(road,ss,dd)
        zz=heights.mean(1)
        xx=np.arcsin(np.clip(((heights[:,0]+heights[:,1])-(heights[:,2]+heights[:,3]))/4.9,-.3,.3))
        bank=((heights[:,0]-heights[:,1])/(2*.797)+(heights[:,2]-heights[:,3])/(2*.803))*.5
        yy=np.arcsin(np.clip(bank/np.cos(xx),-.47,.47))
    residual=(heights-zz[:,None]-sp*vx[None,:]-cp*sb*vy[None,:])/U[:,2,None]
    bodybase=np.c_[xy,zz]+.470*U
    matrices=np.stack([F,L,U],axis=-1)
    # Quaternion interpolation remains continuous through the hairpin.
    quat=Rotation.from_matrix(matrices).as_quat()[:,[3,0,1,2]]
    signs=np.r_[1,np.cumprod(np.where((quat[1:]*quat[:-1]).sum(1)<0,-1,1))]
    quat*=signs[:,None]
    return bodybase,quat,residual,ss,dd,xx,yy,matrices
def drivetrain(block,time,vel,ax):
    initial,events=[(2,[]),(3,[(.58,2),(4.68,3),(7.69,2)]),(3,[(2.11,4),(4.34,3)]),(3,[(1.48,4)])][block]
    speed=vel*3.6
    gear=np.full_like(time,initial,dtype=int)
    ratio=np.full_like(time,1/STEP[initial])
    blip=np.zeros_like(time);lever=np.zeros_like(time);hand=np.zeros_like(time);curl=np.zeros_like(time)
    def gate(n):
        return np.array((-.0306,0.)) if n==3 else np.array((.0306,0.)) if n==2 else np.array((.0306,-.02105))
    g0=initial
    motion=np.tile(gate(initial),(len(time),1))
    for moment,g1 in events:
        up=g1>g0
        dt=time-moment
        gear[dt>=0]=g1
        ratio+=(1/STEP[g1]-1/STEP[g0])*smooth(-.12,.115,dt)
        blip+=(-154. if up else 313.)*np.exp(-((dt-.045)/.091)**2)
        press=smooth(-.19,-.055,dt)*smooth(.196,.078,dt)
        lever+=press
        hand+=smooth(-.47,-.184,dt)*smooth(.507,.211,dt)
        # Gated dogleg. Two strokes separated by the neutral plane.
        x0,x1=gate(g0),gate(g1)
        # Release starts before the arm moves. The sphere is secure
        # for both strokes of the lever, including the lateral movement.
        curl+=np.interp(dt*30.,[-17.16,-14.01,-12.16,-9.82,-7.09,-5.03,5.63,7.86,10.32,13.06,14.96,17.52],
                        [0.,1.,2.,3.,4.,5.,5.,4.,3.,2.,1.,0.])
        # The 10.43 mm inclined stem passes the 13.16 mm neutral lane.
        neutral=np.array([.0001,x0[1]])
        neutral2=np.array([.0001,x1[1]])
        motion+=smooth(-.16,-.047,dt)[:,None]*(neutral-x0)
        motion+=smooth(-.06,.056,dt)[:,None]*(neutral2-neutral)
        motion+=smooth(.04,.16,dt)[:,None]*(x1-neutral2)
        g0=g1
    rpm=1000*speed*ratio+blip
    pedal=np.clip(.285+(ax*.72)*.178,0,1)*(1-lever*.95)
    return gear,rpm,pedal,lever,hand,curl,motion
def sampleblock(i):
    key,b,e,entry=BLOCKS[i]
    road=Sector(key)
    line=np.load(AS/'Survey'/(key+'_line.npz'))
    # Uniform guard samples protect the shutter interval on both sides of a cut.
    idx=np.arange(-8*FPS,(e-b)*4+8*FPS+1)/4
    time=idx/FPS
    tt=time+np.interp(entry,line['s'],line['time'])
    t=PchipInterpolator(line['time'],line['s'])(tt)
    a=lambda name:CubicSpline(line['s'],line[name])(t)
    d=a('d')
    k=a('k')
    v=a('v')
    orientation=norm(a('tangent'))
    ax=gauss(different(v,time),3.4)
    base,quat,gap,ss,dd,pitch,bank,R=chassis(road,t,d,orientation,k)
    slope=np.sin(pitch)
    # Use the actual vertical path to drive a damped pitch and roll response.
    vz=different(gauss(base[:,2],3.9),time)
    az=gauss(different(vz,time),4.45)
    normal_force=(g+az)*np.cos(bank)-v**2*k*np.sin(bank)+.000215*v**2
    lat=(v**2*k*np.cos(bank)+np.sin(bank)*(g+az))
    roll=spring(.0187*np.clip(lat/g,-1.32,1.32),2.83,.63)
    squat=spring(-.0258*np.clip((ax+.88*g*slope)/g,-1,1),2.89,.66)
    load=np.clip(normal_force/g-1.,-.98,1.65)
    bounce=spring(-.023*load+np.clip(az*.00021,-.003,.003),3.06,.47)
    # Local, low-amplitude tyre / suspension response to slab joints.
    if key=='K':
        crossing=road.drain(t)
        marks=ss+.13+dd*np.deg2rad(6)*np.cos((ss-1)*.073)
        left,right=road.slabs(ss)
        wheels_on_slabs=(dd>left)&(dd<right)
        crossing_by_tyre=np.exp(-((np.mod(marks+1.81,3.62)-1.81)/.235)**2)
        joints=(wheels_on_slabs*crossing_by_tyre).mean(axis=1)*2.
        bounce+=spring(crossing*(joints-.16)*.0096,7.8,.38)
        squat+=spring(crossing*(joints-.16)*.004,8.6,.51)
    bounce+=.00074*np.sin(2*np.pi*7.2*time+.09*t)+.00042*np.sin(2*np.pi*13.1*time)
    shock=np.c_[bounce,roll,squat]
    # Ackermann steering and integrated rolling distance. Brake calipers
    # are children of the steered upright, never of the spinning rims.
    rack=np.arctan(2.45*k)+.0036*lat/g
    yaw=np.stack([np.arctan2(np.tan(rack),1.-y*k) for y in [.797,-.797]],axis=1)
    radius=np.array([.310,.310,.329,.329])
    tyre_v=v[:,None]*np.sqrt((1-k[:,None]*OFFSETS[:,1])**2+(k[:,None]*np.array([2.45,2.45,0,0]))**2)
    rollx=cumulative_trapezoid(tyre_v/radius,time,axis=0,initial=0)
    wheel=gauss(rack,5)*16.55
    gear,rpm,pedal,lift,hand,curl,gate=drivetrain(i,time,v,ax)
    brake=smooth(-1.85,-3.30,gauss(ax+g*slope,6))
    take=(idx>=-.5)&(idx<=e-b-.5)
    frames=idx[take]+b+1.
    frames[0]=b+1.-FRAME_PAD;frames[-1]=e-FRAME_PAD*(-1)
    data=dict(time=(idx+b)/FPS,chain=t,offset=d,dist=a('dist'),speed=v,bank=bank,pitch=pitch,accel=ax,
             vertical=az,lat=lat,load=normal_force/g,curvature=k,position=base,rotation=quat,chassis=shock,
             wheels=gap,spins=rollx,yaw=yaw,handwheel=wheel,gear=gear,rpm=rpm,pedal=pedal,clutch=lift,shifting=hand,curl=curl,
             lever=gate,brake=brake,tyre_s=ss,tyre_d=dd,body_matrix=R,part=idx*0+i)
    now={k:v[take] for k,v in data.items()}
    now['frame']=frames
    if np.isnan(base).any() or not np.all(np.diff(frames)>0):raise ValueError('invalid trajectory')
    w=road.w(ss)-abs(dd)
    clearance=road.rail(ss,1)-dd
    clearance=np.minimum(clearance,road.rail(ss,-1)+dd)
    print(key,b,e,'rpm',round(now['rpm'].min()),round(now['rpm'].max()),'max heave',round(abs(bounce[take]).max(),4),'attitude',round(np.degrees(abs(bank[take]).max()),2),'load range',*[round(x,2) for x in (now['load'].min(),now['load'].max())],'max lateral g',round(abs(now['lat']).max()/g,2),'contact variation mm',round(abs(now['wheels']).max()*1000,1),'to edge/rail',round(w[take].min(),2),round(clearance[take].min(),2))
    return now
def main():
    blocks=[sampleblock(i)for i in range(len(BLOCKS))]
    data={k:np.concatenate([b[k] for b in blocks])for k in blocks[0]}
    assert (np.diff(data['frame'])>0).all()
    np.savez_compressed(AS/'Run.npz',**data)
    report=ROOT/'output/Checks'/'Run.csv'
    with report.open('w',newline='')as f:
        w=csv.writer(f)
        w.writerow(['Frame','Time s','Route','Chainage m','Lateral m','Speed km/h','Gear','rpm','Brake','X east','Y north','Z up','Bank deg','Pitch deg','Handwheel deg','Acceleration m/s2','Side g','Normal g'])
        for i in np.where(abs(data['frame']-np.round(data['frame']))<1e-4)[0]:
            v={k:a[i] for k,a in data.items()}
            w.writerow([int(v['frame']),round(v['time'],6),BLOCKS[int(v['part'])][0],round(v['chain'],4),round(v['offset'],3),round(v['speed']*3.6,3),v['gear'],round(v['rpm']),round(v['brake'],3),*np.round(v['position'],4),*np.round(np.rad2deg([v['bank'],v['pitch'],v['handwheel']]),3),round(v['accel'],2),round(v['lat']/g,3),round(v['load'],3)])
if __name__=='__main__':main()
