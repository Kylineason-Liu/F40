"""A helmeted pilot, seated in the production bucket. Driver controls
are calculated from the same samples as the actual wheel and gear lever.
Coordinates of all tailoring patterns are local millimetres.
"""
from tailor import *
def new(name,ref=None):
    a=obj('Pilot | '+name,None,col)
    a.empty_display_size=.035
    return affix(a,ref or base)
def shell(title,p,mat,owner,closed=True,flip=False):
    o=grid('Pilot | '+title,np.array(p)*.001,mat,col,wrap=closed,flip=not flip)
    return affix(o,owner)
def seam(title,p,r,mat,owner,closed=False):
    return affix(tube('Pilot | '+title,np.asarray(p)*.001,.001*r,mat,col,closed,1),owner)
def patch(title,box,center,owner,axis,mat,bevelw=.002):
    a=Batch('Pilot | '+title,col)
    a.box(np.array(center)*.001,np.array(box)*.001,mat,np.asarray(axis))
    return affix(a.finish(b=bevelw),owner)
def hinge(c,u,r,h,owner,mat):
    a=Batch('Pilot | Buckle cap',col)
    a.tubes((np.array(c)-np.array(u)*h*.5)*.001,(np.array(c)+np.array(u)*h*.5)*.001,r*.001,mat,24)
    return affix(a.finish(b=.0007),owner)
def ball(t,c,r,m,own,p=1):return shell(t,sphere(c,r,32,21,p),m,own)
def helmet():
    h=new('Head')
    # Moulded shell with extended chin piece and a low rear gasket.
    landmark=[(-138,67,0,1,1),(-137,63,0,49,61),(-128,47,0,92,100),(-116,36,0,117,113),(-94,23,0,133,121),(-68,12,0,145,129),(-49,8,0,143,132),(-35,4,0,134,133),(-6,-3,0,135,134),(33,-9,0,128,131),(62,-11,0,124,123),(98,-9,0,103,101),(121,-8,0,71,72),(135,-6,0,28,29),(137,-6,0,0,0)]
    def gasket(x,y,z,t):return x,y,z+np.maximum(0,1.-(z+138.)/90.)*np.maximum(0,-x+76)*.24
    a=loft(landmark,92,4,.944,warp=gasket)
    shell('Shell • Ivory',a,ivory,h)
    seam('Helmet • lower bead',a[13],4.35,trim,h,True)
    seam('Helmet • accent',a[16],2.92,tomato,h,True)
    # Wrap the smoke lens all round to the real pivot axes, not a horizontal band.
    def panel(extra,surplus,owner,m):
        theta=np.linspace(-1.30,1.30,87)
        u=np.linspace(-1.,1.,16)[:,None]
        v=np.sin(theta)**2
        z=(8.1+5.*v)+u*(46.6+extra-14.4*v)*np.clip(1-abs(theta/1.302)**7,0,1)**.35
        r=1.+surplus*.0066
        xx=(145+.077*(z-48)**2/16.)*np.cos(theta)*r-6
        yy=(137.7+0*z)*np.sin(theta)*r
        a=np.stack([xx,yy,z],axis=2)
        shell('Visor',a,m,owner,False)
        return a
    panel(6.7,2.,h,trim)
    lens=panel(0,5.,h,shield)
    for i in [0,-1]:seam('Visor • seal',lens[i],2.,trim,h)
    seam('Visor • glint',lens[-2],.71,nickel,h)
    for i in [-1,1]:
        ax=(.218,i*.976,.0)
        hinge((33.,i*132,12),ax,13,9,h,trim)
        hinge((33.,i*137,12),ax,8.6,4,h,nickel)
        hinge((33.2,i*139,12),ax,4.3,2,h,trim)
        for j in (-1,0,1):
            x=156.3-(j+1)**1.82*.53
            y=i*(11+12*j)
            ball('Chin vent',(x,y,-78.),(2.6,3.37,10),trim,h,.73)
    # Swept stripe around the back below the visor.
    for j,color,thick in [(20,tomato,3.5),(21,ink,2.2)]:
        line=loft(landmark,128,4,.944,warp=gasket)[j]
        seam('Helmet • side stripe',line[29:100],thick,color,h)
    patch('Brow badge',(2.5,57,12),(108.,0,72.),h,[(.89,0,.46),(0,1,0),(-.46,0,.89)],ink)
    return h
def sleeves(side):
    sh=new('Sleeve • upper')
    fore=new('Sleeve • forearm')
    # One unit along Z is one mm before the IK stretch factor.
    for m,profile in [(sh,[(-50,2),(-42,39),(-26,58),(8,70),(43,74),(90,66),(114,63),(138,64),(161,60),(200,55),(224,58),(245,52),(273,55),(296,47),(315,36),(321,2)]),
                     (fore,[(-40,2),(-31,33),(-16,49),(2,53),(32,56),(53,56),(76,54),(109,52),(163,47),(190,43),(227,40),(241,35),(248,5)])]:
        def crease(x,y,z,theta):
            w=np.clip((z-12)/18,0,1)*np.clip((260-z)/23,0,1)
            fold=.043*np.sin(.19*z+2.1*np.sin(theta-.006*z))+.019*np.sin(.306*z+theta*5)+.012*np.sin(.35*z+theta)
            wave=.0042*np.sin(theta*14+.072*z)
            # Bias the folds toward the inside of the elbow.
            bunch=np.exp(-((z-(54 if m==fore else 249))/56.)**2)
            taper=np.cos(.124*z+2.22*np.cos(theta+.04*z))
            tuck=-.088*(np.clip(taper,0.,1.)**5)*bunch
            crinkle=.028*np.sin(.088*z+2.82*np.sin(.016*z+3*theta))+.026*np.cos(.105*z+.081*z*np.cos(theta))
            scale=1+w*(fold*.823+crinkle+tuck+wave)
            return x*scale,y*scale,z
        profile=[(z,0,0,w,w*.94)for z,w in profile]
        cloth=loft(profile,54,8,.967,warp=crease)
        shell('Suit • sleeves',cloth,suit,m)
        for idx in [0,27]:seam('Suit • flatlock',cloth[7:-5,idx],.83,suede,m)
        if m==sh:
            for step,col0 in [(78,tomato),(88,pearl)]:
                z=np.arange(step-4,step+5)
                ring=loft([(ll,0,0,70-(ll-77)*.192,65-(ll-77)*.15)for ll in z],42,1,.97,warp=crease)
                shell('Suit • shoulder stripe',ring,col0,m)
        else:
            def wrist(x,y,z,a):
                w=np.exp(-((z-223)/23.)**2)
                b=.743*np.cos(4*a-.081*z)
                f=.64*np.sin(z*.316+3*np.cos(2*a-.012*z))
                gather=np.cos(.383*z+1.59*np.cos(a-.48)+.44*np.cos(5.*a+.07*z))
                gusset=-.059*np.exp(-((z-226.-2.7*np.cos(a))**2)/12)
                scale=1.+.022*b+.022*f+gusset+(.056*w+.012)*gather+.012*np.sin(9.*a+z*.025)
                return x*scale,y*scale,z+1.55*b+w*1.41*f
            cuff=loft([(145,0,0,51,49),(147,0,0,55,52),(151,0,0,56,53),
                       (168,0,0,52,50),(183,0,0,50,49),(207,0,0,46,44),(214,0,0,47,45),
                       (224,0,0,42,42),(236,0,0,42.5,41),(250,0,0,37,35),(259,0,0,34,34),(265,0,0,26,24)],64,9,.951,warp=wrist)
            shell('Glove • gauntlet',cuff,suede,m)
            for j,c,r in [(10,tomato,1.65),(16,ink,.93),(20,ivoryfabric,.57),(55,suede,2.),(57,ink,1.48),(62,tomato,.74),(65,ink,.95)]:
                seam('Glove • gauntlet binding',cuff[j],r,c,m,True)
            gusset=cuff[20:53,21:35].copy()
            gusset[:,:,:2]*=1.016
            shell('Glove • wrist patch',gusset,glovebase,m,False)
            for idx in (6,12,21,34,35,54):
                path=cuff[19:55,idx]*[1.016,1.016,1]
                seam('Glove • turned join',path,.778,ink,m)
                if idx in [21,34]:
                    for k in range(0,len(path)-2,2):
                        seam('Glove • lock stitch',path[k:k+2]*[1.014,1.014,1],.36,ivoryfabric,m)
            # Low relief applique as a separate piece of tinted fabric.
            for j in (30,34,38):
                fp=cuff[j:j+3,23:33].copy()
                fp[:,:,:2]*=1.028
                fp[:,:,2]+=6*np.exp(-((np.arange(10)-4.5)**2)/6.)
                shell('Glove • cuff chevron',fp,tomato if j==30 else pearl,m,False)
    return sh,fore
def lower_body(side):
    from posture import skin,bones,shoe,N
    name='Left' if side>0 else 'Right'
    rig=new(name+' • Hip to ankle')
    pts,_,dist=skin(side)
    bh=bones(side)
    for key,point in zip(['Hip','Knee','Ankle'],bh):
        rig[key+' mm']=point.tolist()
    leg=shell('Suit • side pockets',pts,suit,rig)
    leg['Pattern']='One continuous trouser leg over a rigid thigh and shin'
    leg['Side']=name
    # Cross stitch at the top of the boot. Two turned seams follow the
    # lateral panel without cutting horizontally across the quadriceps.
    for idx in ([4,8] if side>0 else [N//2-4,N//2-8]):
        path=pts[15:-11,idx]
        seam('Suit • trouser seam',path,.76,suede if idx in (4,N//2-4)else ink,rig)
    baseidx=4 if side>0 else N//2-4
    s=pts[18:-13,baseidx].copy()
    s[:,1]+=.63*side
    for p in range(0,len(s)-2,3):
        seam('Suit • topstitch',s[p:p+2],.317,suede,rig)
    for j,mat0,r in [(199,ink,1.1),(200,suede,.81),(202,ink,.7)]:
        seam('Suit • ankle finish',pts[j],r,mat0,rig,True)
    boot=shoe(side)
    # Small friction sole and the heel reinforcement are integral with
    # the upper. Keep the tread flush with the constrained pedal plane.
    shoe_mesh=shell('Boot',boot,[suede,ink,glovebase],rig)
    j,k=np.indices((99,50))
    a=np.minimum(k,49-k)
    slots=np.where((a<5)|(j<2)|((a<8)&(j<8)),1,0)
    slots=np.where(((a>4)&(a<16)&((j<31)|(j>83)))|(a==5),2,slots)
    slots=np.where((k>15)&(k<34)&(j>=47)&(j<83),2,slots)
    for sign_ in [1,-1]:
        span_=np.arange(6,20)
        u=27.5+.137*(span_-13.)**2
        i=np.floor(u).astype(int)
        path=boot[i,sign_*span_]*(1.-u[:,None]+i[:,None])+boot[i+1,sign_*span_]*(u[:,None]-i[:,None])
        path[:,1]+=.43*sign_
        seam('Boot • piping',path,.91,tomato,rig)
    shoe_mesh.data.polygons.foreach_set('material_index',np.ascontiguousarray(slots,'i').ravel())
    for endpoint in [0,-1]:
        arc=boot[endpoint]
        mean=arc.mean(0)
        shell('Boot • cap',np.stack([arc,mean+.31*(arc-mean),mean+.0001*(arc-mean)]),ink,rig,True,endpoint!=0)
    for k in [5,-5,16,-16]:
        seam('Boot • edge',boot[4:-3,k],.88,ink,rig)
    # A fine flat welt is visible where the colour changes on the toe.
    for k in [28,84]:
        seam('Boot • raised seam',boot[k,6:45],1.03,ink,rig)
    for k in range(48,79,5):
        for m in (-1,1):
            idx=np.arange(-6,7)
            path=boot[k+np.rint(1.85+idx*m*.333).astype(int),idx+25].copy()
            path[:,0]-=1.64+m*.53
            seam('Boot • lacing',path,1.66,ink if m==1 else suede,rig)
    for i in [18,32]:
        seam('Boot • facing',boot[45:83,i],1.19,suede,rig)

def driver():
    # Seated in a semi-reclining position with the head directly under the roof dome.
    torso=loft([(-199,100,367,22,42),(-172,91,367,91,139),(-115,69,367,115,164),(-60,50,367,112,152),(-12,28,367,105,146),(31,15,367,109,149),(107,-6,367,116,166),(169,-26,367,122,183),(217,-48,367,112,180),(244,-55,367,96,164),(269,-51,367,73,69),(279,-51,367,45,45),(281,-51,367,1,1)],54,4,.864,
        warp=lambda x,y,z,t:(x+np.sin(z*.108+np.cos(t)*3)*1.65,y+np.sin(z*.09+np.cos(t)*8)*3,z))
    shell('Suit • Nomex',torso,suit,base)
    seam('Suit • zip',torso[8:-4,0],2.3,ink,base)
    ball('Balaclava',(-42,367,296),(69,78,82),glovebase,base)
    for sign in (1,-1):
        lower_body(sign)
        # Shoulder straps loop behind the shell and meet the cam lock.
        path=blend([(-183,93,211),(-109,111,246),(-61,111,266),(15,102,234),(51,98,168),(88,86,101),(116,61,9),(144,39,-61),(173,16,-108)],5)
        path[:,1]=367+sign*path[:,1]
        axis=norm(np.gradient(path,axis=0))
        B0=norm(np.cross(np.cross(axis,[0.,1.,0.]),axis))
        ofs=np.array([-25.,-24.,-21.,0.,21.,24.,25.])
        strap=path[:,None,:]+B0[:,None,:]*ofs[None,:,None]
        shell('Harness • webbing',strap,harness,base,False)
        for j in (1,-2):seam('Harness • binding',strap[:,j],1.,tomato,base)
        for idx in (17,20):
            A=axis[idx];B0a=B0[idx];C=np.cross(A,B0a)
            patch('Strap • slider',(6,61,6),path[idx],base,(A,B0a,C),nickel)
        for sign2 in [-1,1]:
            seam('Strap • loop',strap[17:21,0 if sign2<0 else -1],3.,nickel,base)
        patch('Harness • white label',(37,36,3),path[23]+[3.,0,0],base,(axis[23],B0[23],np.cross(axis[23],B0[23])),pearl)
    hinge((186,367,-110),(.841,0,.54),34,18,base,nickel)
    hinge((195,367,-102),(.841,0,.54),26,9,base,ink)
    patch('Harness • release',(11,41,19),(203,367,-99),base,np.eye(3),tomato)
def lighting():
    for name,cen,to,dimensions,power,color in [
            ('Console fill',(.321,-.092,.247),(.549,.056,-.02),(.18,.137),.438,(1.,.931,.813)),
            ('Instrument bounce',(.488,.322,.26),(.607,.365,.239),(.22,.115),.156,(1.,.891,.758)),
            ('Roof fill',(.285,-.394,.424),(.37,.23,.119),(.631,.176),3.17,(.849,.933,1)),
            ('Door bounce',(.344,.676,.298),(.043,.32,.219),(.526,.16),1.85,(1.,.86,.702))]:
        a=bpy.data.lights.new('Car • '+name,'AREA')
        a.shape='RECTANGLE';a.size,a.size_y=dimensions
        a.energy=power
        a.color=color;a.specular_factor=.46
        o=affix(obj(name,a,col),base)
        o.location=cen
        o.rotation_euler=(V(to)-V(cen)).to_track_quat('-Z','Y').to_euler()
        o.visible_glossy=False;o.visible_transmission=False
        o.visible_camera=False
        o['Intention']='Interior photographic fill'
def ik(data):
    h=helmet()
    t=data['frame']
    import gauntlet
    g=data['lever']
    sm=data['shifting']
    strain=data['lat']/9.81
    a=data['accel']/9.81
    corner=data['handwheel']
    nod=(data['load']-1.)*.014
    # Scan the apex ahead. Anticipation is clamped at the block boundaries.
    yaw=np.array(corner)
    for k in np.unique(data['part']):
        ids=np.flatnonzero(data['part']==k)
        yaw[ids]=corner[np.minimum(ids+39,ids[-1])]
    key(h,'location',t,np.c_[.006-a*.012,.367-.016*strain,.423-nod-.003*a])
    key(h,'rotation_euler',t,np.c_[.061*strain,.038-.056*a+nod,.222*yaw+.015*strain])
    patterns,keys=gauntlet.prepare()
    for side in (1,-1):
        hand=new(('L' if side>0 else 'R')+' • Grip')
        gauntlet.dress(data,hand,col,side,patterns,keys)
        upper,fore=sleeves(side)
        origin=V((-.043,.367+side*.166,.183))
        shoulders=[]
        for part in (hand,upper,fore):part.rotation_mode='QUATERNION'
        handaxis=[];point=[];joint=[];qa=[];qb=[];l1=[];l2=[]
        for j,f in enumerate(t):
            contact,q=gauntlet.grip_positions(g[j],corner[j],sm[j],side)
            # Shoulder / elbow / wrist two-link solve with an outwards pole.
            wrist=contact+q@V((-.071,side*.014,-.005))
            reach=wrist-origin
            # Scapular protraction contributes the last 25 mm when a hand
            # crosses the top of the rim, keeping both bone lengths fixed.
            excess=reach.length-.520
            slide=.5*(excess+math.hypot(excess,.0077))
            shoulder=origin+reach.normalized()*slide
            shoulders.append(shoulder[:])
            delta=wrist-shoulder;L=delta.length;d=delta.normalized()
            pole=V((-.23,side*.53,-1.0))
            plane=(pole-d.dot(pole)*d).normalized()
            la,lb=.277,.255
            ll=np.clip((L**2+la**2-lb**2)/(2*L),0,L)
            elbow=shoulder+float(ll)*d+math.sqrt(max(.0001,la*la-ll*ll))*plane
            bone=(elbow-shoulder);bone2=wrist-elbow
            # Quaternion swing avoids roll flips while one arm crosses midline.
            qa.append(Z.rotation_difference(bone).copy()[:])
            qb.append(Z.rotation_difference(bone2).copy()[:])
            joint.append(elbow[:])
            l1.append((1.,1.,bone.length/.277))
            l2.append((1.,1.,bone2.length/.255))
            point.append(contact[:]);handaxis.append(q[:])
        key(hand,'location',t,point);key(hand,'rotation_quaternion',t,coherent(handaxis))
        key(upper,'location',t,shoulders)
        assert np.max(np.abs(np.array(l1)[:,2]-1.))<1.e-4
        assert np.max(np.abs(np.array(l2)[:,2]-1.))<1.e-4
        key(fore,'location',t,joint)
        for obj0,angle,length in [(fore,qb,l2),(upper,qa,l1)]:
            key(obj0,'rotation_quaternion',t,coherent(angle))
            key(obj0,'scale',t,length)
        log('Driver',side,'arm stretch',np.max(np.array(l1)[:,2]),np.max(np.array(l2)[:,2]))
def install(courses,data,trace):
    global base,col,ink,suit,glovebase,ivoryfabric,nickel,trim,ivory,tomato,shield,suede,pearl,harness
    base=bpy.context.scene.objects['F40 | Suspension']
    col=collection('14  /  Pilota • hands and head')
    ink=coat('P • Blue black',(.009,.014,.024),.43,.12)
    suit=coat('P • Nomex',(.01,.014,.022),.845,sh=.069,fuzz=.53)
    suede=coat('P • Suede',(.037,.04,.05),.784,sh=.064,fuzz=.36)
    glovebase=coat('P • Nappa graphite',(.019,.021,.034),.61,sh=.07,fuzz=.32)
    ivoryfabric=coat('P • Stitching',(.79,.736,.53),.612,sh=.2)
    pearl=coat('P • Shoulder details',(.705,.65,.54),.65,sh=.14,fuzz=.29)
    tomato=coat('P • Safety red',(.64,.025,.008),.46,sh=.09)
    harness=coat('P • Woven harness',(.218,.008,.005),.64,sh=.12,fuzz=.31)
    nickel=coat('P • Nickel',(.42,.40,.37),.26,.88)
    trim=coat('P • Gasket',(.006,.007,.009),.49)
    ivory=coat('P • Grigio perla',(.653,.652,.591),.238,.134,coat=.62)
    shield=coat('P • Visor',(.012,.024,.032),.084,.51,coat=.91,roughcoat=.04)
    for m in [glovebase,suit,suede,pearl,harness]:
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.18 if m!=glovebase else .28
        if m==glovebase:
            for node in m.node_tree.nodes:
                if node.type=='TEX_NOISE':node.inputs['Scale'].default_value=470
    for m in [glovebase,ivoryfabric,suit,suede,pearl,harness]:
        # Minute hue variation breaks up the broad highlight of a glove.
        t=m.node_tree;p=t.nodes.get('Principled BSDF')
        ns=next((n for n in t.nodes if n.type=='TEX_NOISE'),None)
        if ns is None:continue
        ns.inputs['Scale'].default_value=374. if m==glovebase else 579.
        n=t.nodes.new('ShaderNodeMixRGB');n.location=(-348,145)
        c=np.array(p.inputs[0].default_value[:3])
        n.inputs[1].default_value=(*list(c*.355),1)
        n.inputs[2].default_value=(*list(c*1.79),1)
        t.links.new(ns.outputs['Fac'],n.inputs[0])
        t.links.new(n.outputs[0],p.inputs[0])
    driver()
    ik(data)
    lighting()
