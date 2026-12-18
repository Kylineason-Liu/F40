"""Dashboard inserts, measured against close views of the red road car.
Construction coordinates in mm. These are solids, scales and paint strokes,
not a photograph projected onto the dashboard.
"""
from forge import *

def setup():
    from materials import shader
    shader('Dial warm white',(.827,.824,.729),0.,.51,.34,glow=.058)
    shader('HVAC • moulding',(.018,.0168,.017),.047,.419,.291,.055,.274,noise=1310,grain=.000082)
    shader('HVAC • index yellow',(.482,.205,.018),.02,.426,.263,.041)
    shader('HVAC • silk blue',(.018,.097,.361),.012,.46,.261,.048)
    shader('HVAC • silk scarlet',(.393,.0088,.011),.007,.452,.262,.049)
    shader('Switch • bakelite',(.0112,.011,.0119),.044,.278,.387,.32,.251,noise=1308,grain=.000021)
    shader('Vent • pivot lip',(.031,.030,.031),.107,.417,.449,.163,.311,noise=1900,grain=.000018)
    shader('Duct • cavity',(.0086,.0085,.0093),.032,.568,.274,noise=1578,grain=.000134)
    shader('Dash • cap head',(.039,.0355,.0339),.595,.316,.462,.1,.18,noise=1943,grain=.000078)

def icon(c,code):
    # Relative to centre of face, positive local y is towards screen right.
    anchor=c+X*15.09-Z*10.7
    def pt(u,v):return anchor-Y*u+Z*v
    def marks(*strokes,r=.448):
        wire('Scale • key',[[pt(*p) for p in l]for l in strokes],r,'white',res=1)
    if code=='FUEL':
        marks([(-5.,-3.7),(2.7,-3.7)],[(-4.,-3.7),(-4.,3.),(-3.5,3.65),(.74,3.65),(1.35,3.),(1.35,-3.7)],
              [(-4.,.678),(1.33,.678)],[(1.3,1.5),(2.5,.94),(2.8,-1.94),(3.5,-2.77),(4.5,-2.51),(4.85,-1.31),(4.7,1.7),(3.4,3.11)])
        block('Instrument • scale pumphouse',pt(-1.36,-1.464),(.21,4.66,3.75),'white',.076)
    else:
        marks([(-7.,1.78),(-3.07,1.78),(-2.14,2.53),(2.15,2.53),(3.15,1.55),(6.15,2.81),(8.,1.4),(6.21,1.54),(3.36,-1.91),(-5.05,-1.91),(-7.,1.78)],
              [(-5.55,1.13),(-3.71,-.46),(-3.04,1.75)],[(0,2.35),(0,3.88)],[(-1.42,3.92),(1.42,3.92)],r=.429)
        if code=='TEMP':
            marks([(0,1.1),(0,-3.42)],[(.4,.65),(1.65,.65)],[(.42,-.68),(1.36,-.68)],r=.317)
            cyl('Scale • key bulb',pt(0,-3.7),X,.981,.52,'white',.104,16)
        else:
            marks([(7.7,.41),(7.,-.88),(7.21,-1.47),(7.85,-1.48),(8.28,-.86),(7.7,.41)],r=.335)

def auxiliary(c,values,needle,code):
    # The oil and petrol dials have a short upper arc; the tall running
    # instruments retain their much wider scales.
    c=V(c)-X*9.83
    turn('Dash • flocked shelf • pod',c,X,[(-7,37.5),(1.,37.4),(4.,36.6),(7.,34.95),(7.5,33.09),(5.,31.),(-7.,31.)],'alcantara',80,True)
    turn('Gauge • case',c,X,[(.1,32.42),(5.8,33.09),(9.5,32.71),(11.,32.),(11.,29.6),(10.1,29.27),(.1,29.)],'anodised',84,True)
    cyl('Dial • face',c+12*X,X,29.81,2.94,'black',.25,84)
    turn('Dial • bezel',c,X,[(9.,31.8),(13.,32.46),(17.6,32.14),(19.66,31.61),(20.52,30.36),(20.6,28.13),(20.02,27.46),(16.,27.26),(12.65,27.08),(10.,28.5)],'anodised',84,True)
    ring('Dial • seal',c+19.55*X,X,27.51,.782,'black',84,8)
    def at(a,r,x=14.95):
        a=radians(a)
        return c+V((x,-r*cos(a),r*sin(a)))
    arc=67.5 if code!='TEMP' else 62.
    divisions=10 if code!='TEMP' else 8
    marks=[]
    for i in range(divisions+1):
        angle=90+arc*(1.-2.*i/divisions)
        strong=(i%(divisions//2)==0)
        if strong:
            digit=values[2*i//divisions]
            badge('Instrument • scale',at(angle,16.6,15.04),-Y,Z,str(digit),6.26,'white',depth=.105,font='Arial Bold')
        roof=code!='FUEL' and i==divisions//2
        if not roof:marks.append([at(angle,24.9),at(angle,20.7 if strong else 22.2)])
    wire('Graduations',marks,.355,'white',res=1)
    if code!='FUEL':
        badge('Scale • key',at(90,23.7,15.13),-Y,Z,'°C' if code=='TEMP' else 'bar',4.53,'white',depth=.095)
    icon(c,code)
    wire('Pointer',[at(needle,-1.,16.61),at(needle,25.4,16.61)],.886,'white',res=2)
    cyl('Gauge centre',c+17*X,X,2.64,2.45,'anodised',.55,28)
    cyl('Dial • mineral glass',c+18.97*X,X,27.9,.728,'clear',0,80)

def hvac():
    for dy in (-63,12):
        fan=dy>0
        scar='HVAC • silk scarlet'
        ink='HVAC • index yellow' if fan else 'HVAC • silk blue'
        o=V((1678,dy,535))
        block('HVAC • base',o,(8.5,57.9,55.8),'HVAC • moulding',1.67)
        ctr=o+4.37*X-2.14*Z
        def pt(a,r,x=.08):
            return ctr+X*x+r*(Y*cos(a)+Z*sin(a))
        for end in ([1] if fan else [1,-1]):
            start,endangle=(.89,-1.72) if end==1 else (pi-.8,pi+1.32)
            # Ink is tapered like the moulded scale on the original panel.
            steps=lin(0,1,39)
            rows('HVAC • printed scale',[[pt(lerp(start,endangle,t),lerp(24.,19.56-2.9*t,u)) for t in steps] for u in (0.,1.)],ink if fan or end<0 else scar)
        cyl('HVAC • zero',ctr+X*.116+Z*23.36,X,1.46,.237,ink,.2,20)
        if fan:
            for a in np.arange(4)*pi*.5:
                p=ctr+X*.123+Z*22.+Y*19.
                u=Y*cos(a)+Z*sin(a);v=Z*cos(a)-Y*sin(a)
                ball('Heater • fan emblem',p+u*2.43,(.152,2.32,1.04),ink,axes=(X,u,v),n=10)
        turn('Heater bezel',ctr,X,[(0.,18.97),(1.,19.27),(2.27,19.21),(3.,18.6),(3.7,16.62),(3.74,0.4)],'Switch • bakelite',68)
        turn('Heater knob',ctr,X,[(3.3,14.78),(5.1,15.57),(14.,15.54),(15.4,14.46),(16.,13.91),(16.1,12.61),(15.8,12.2),(15.85,1.1)],'HVAC • moulding',72)
        ring('Heater knob • raised edge',ctr+15.713*X,X,12.4,.546,'Switch • bakelite',68,7)
        flutes=[[pt(a,15.46,5.67),pt(a,15.46,13.4)]for a in np.arange(44)*(TAU/44)]
        wire('Heater • serrations',flutes,.443,'HVAC • moulding',res=1)
        rad=1.29 if fan else 1.836
        wire('Knob index',[pt(rad,10.21,16.1),pt(rad,13.56,16.1),pt(rad,15.61,14.33),pt(rad,15.61,9.7)],.57,'Dial warm white',res=2)
    for k in (-1,0,1):
        c=V((1664,97*k-9,436))
        turn('Fresh air • surround',c,X,[(-70,43.),(-6,44.9),(-.65,45.5),(1.92,44.94),(3.67,43.4),(4.03,41.8),(3.55,40.1),(.69,38.72),(-7.,38.27),(-70,37.36)],'Vent • pivot lip',80,True)
        ring('Fresh air • seal',c-1.65*X,X,44.73,1.83,'rubber',86)
        cyl('Fresh air duct',c-67.13*X,X,38.4,2.71,'Duct • cavity',.74,66)
        u=Y*cos(k*.363+.112)+Z*sin(k*.363+.112)
        v=X.cross(u)
        # The two curved lips stand proud of a real recessed rotating drum.
        for j,y in enumerate(lin(-29,29,6)):
            a=sqrt(37.8**2-y*y)
            block('Fresh air • deep slat',c-32.*X+y*v,(17.,2.37,2*a),'HVAC • moulding',.617,(X,v,-u))
        wire('Fresh air • flap',[c+u*t+X*(5.72-.0046*t*t) for t in lin(-38,38,29)],3.138,'Switch • bakelite',res=3)
        for s in (-1,1):
            track=lin(-37.,37.,32)
            rows('Fresh air • blade',[[c+u*t+s*v*(2.42+2.82*q)+X*(5.63-.0046*t*t-15.9*q)for t in track]for q in (0.,.28,.73,1.)],'Vent • pivot lip',solid=.54)

