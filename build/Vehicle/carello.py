"""Circular lamp and rectangular fog optics for the European rear panel.
The annular and central lenses have different tooling. The stop cups use
their own material so that the animated version can illuminate them.
"""
from forge import *
from materials import shader, pane

def lens_finishes():
    for label,c,glow in [
        ('Carello • red cups',(.235,.0013,.0032),.038),
        ('Carello • amber cups',(.553,.123,.007),.055),
        ('Carello • stop filament',(.361,.006,.005),.062),
        ('Carello • return silver',(.73,.695,.62),.036),
        ('Carello • fog cups',(.639,.005,.01),.185)]:
        mat=shader(label,c,.48,.206,.51,.34,.089,glow,noise=480,grain=.000051)
        p=mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat IOR'].default_value=1.50
    shader('Carello • shadow rim',(.008,.0085,.009),.074,.358,.37,noise=823,grain=.000016)
    shader('Carello • bright ribs',(.366,.004,.003),.346,.184,.476,.341,.127,.052)
    shader('Carello • bright ribs orange',(.635,.138,.013),.417,.206,.447,.361,.122,.028)
    shader('ANSA • brushed bronze',(.24,.221,.205),.823,.262,.4,noise=2144,grain=.000021)
    pane('Carello • reflex',(.933,.331,.325),1.72,.05)

def paired_support(h,rear):
    # The two lamps share one black mounting gasket. The holes around
    # each mounting flange are rolled along their full circumference.
    z=653.4
    cx=h*640.2
    loop=[]
    for j in range(2):
        sign=(-1)**j
        for a in lin(-.5*pi,.5*pi,91)[:-1]:
            loop.append((cx+sign*(91+94*cos(a)),z+sign*94*sin(a)))
        for u in lin(91,-91,96)[:-1]:
            # Cast saddle with a generous tool radius at the pinch.
            d=91-(u*u+9**2)**.5+0.444
            loop.append((cx+sign*u,z+sign*(94**2-.84*d*d)**.5))
    holes=[oval(cx+off,z,78,78,96)for off in (-91,91)]
    def at(y,t):return rear(y,t,14)
    # Split sheet below the narrow land.
    patch('Tail frame • bridge',loop,holes,at,'Carello • shadow rim',10,cn=True)
    for dy in (-91,91):
        q=V(rear(cx+dy,z,16.4))
        ring('Tail frame • body bead',q+X*3.4,X,87.6,2.21,'Carello • shadow rim',96,10)

def round_optic(q,orange):
    # Lens face is a shallow spherical crown with vertical optical prisms.
    cup='Carello • amber cups' if orange else 'Carello • red cups'
    tip='Carello • return silver' if orange else 'Carello • stop filament'
    ripple='Carello • bright ribs orange' if orange else 'Carello • bright ribs'
    def local(r,angle,d):
        return q+V((d,r*cos(angle),r*sin(angle)))
    turn('Tail lamp • returning seal',q,X,[(9.4,76.7),(12,84.7),(14.8,83.7),(17.9,81.9),(18.4,79.1),(17.6,76.7)],'Carello • shadow rim',128,True)
    ring('Tail lamp • wire retainer',q+X*19.1,X,74.2,1.18,'anodised',128,8)
    # Truncated 84-facet toroidal reflector. Discontinuities in the normal
    # across each moulded triangle break up reflections of the environment.
    points=[];faces=[]
    # Neighbouring prisms share mould lines, including the 0/360 seam.
    n=84
    for j in range(6):
        r=32.16+7.71*j
        for i in range(n):
            a=TAU*(i+.22*(j%2))/n
            points.append(local(r,a,18.96-.00037*r*r))
    for j in range(5):
        r=35.83+7.71*j
        for i in range(n):
            a=TAU*(i+.62)/n
            apex=len(points)
            points.append(local(r,a,21.37-.00039*r*r+.29*sin(5*a)))
            ids=(n*j+i,n*j+(i+1)%n,n*(j+1)+(i+1)%n,n*(j+1)+i)
            faces.extend((ids[k],ids[(k+1)%4],apex) for k in range(4))
    mesh('Tail lamp • moulded prisms',points,faces,cup,sm=False)
    def cap(x,y,centre=False):return q+V(((27.19 if centre else 25.72)-(.00252 if centre else .00089)*(x*x+y*y),x,y))
    for sign in (-1,1):
        ribs=[]
        for i in range(-30,31):
            x=i*2.262
            outer=sqrt(max(0,68.2**2-x*x))
            inner=sqrt(max(0,30.2**2-x*x))
            if outer-inner>.18:ribs.append([cap(x,y*sign) for y in lin(inner,outer,16)])
        wire('Carello • pressed lens flutes',ribs,.646,ripple,res=2)
    turn('Tail lamp • recessed index',q,X,[(19.1,29.7),(19.2,31.7),(23.2,32.36),(26.19,31.1),(25.1,29.1)],'amber' if orange else 'red return',96,True)
    # Round reversing optic inside the amber lens, otherwise a red brake cup.
    turn('Reversing • silver mirror' if orange else 'Stop • reflector',q,X,[(18.3,2),(18.6,11.6),(20.2,23.8),(22.3,29.89),(23.4,29.12),(20,18),(19.5,2.1)],tip,96,True)
    ball('Carello • filament',q+20.8*X,(3.2,7.8,7.8),tip,n=24)
    for j in range(6):
        ring('Carello • centre diffuser',q+(24.7-j*.13)*X,X,5.75+3.65*j,.68,tip,68,6)
    ribs=[[cap(v,y,True) for y in lin(-sqrt(28.4**2-v*v),sqrt(28.4**2-v*v),12)] for v in range(-27,28,4)]
    wire('Carello • centre flutes',ribs,.581,tip,res=1)
    grid_ribs=[]
    for j in range(19):
        v=(j-9)*3.
        r=sqrt(28.6**2-v*v)
        grid_ribs.append([cap(y,v,True)-.865*X for y in lin(-r,r,16)])
    wire('Carello • horizontal prism',grid_ribs,.5,tip,res=1)
    ring('Carello • centre rim',q+X*26.3,X,30.5,1.07,tip,96,8)
    turn('Reversing lens' if orange else 'Tail • lens',q,X,[(24.78,29.4),(26.,29.6),(28.12,25.9),(29.,16.5),(30.1,3.2)],'clear' if orange else 'ruby',96)
    for th in (.11,pi+.11):
        p=local(83,th,16.75)
        cyl('Tail lamp • socket',p,X,2.04,1.44,'iron',.26,20)
        cyl('Tail lamp • keyway',p+X*.83,X,.84,.54,'black',0,6,sm=False)

def fog(h,rear):
    def part(y,z,d=0):return V(rear(718.4*h+y,357+z,-d))
    edge=poly(rr(0,0,148,70,4.1),4)
    rim('Fog • surround',edge,part,[(1,.30),(1,5.9),(.989,7.5),((.929,.837),7.5),((.917,.819),5.4)],'Carello • shadow rim')
    lens=scale2(edge,(.921,.826))
    patch('Fog • reflector',lens,[],lambda v,z:part(v,z,5.6),'iron',5,cn=True)
    patch('Fog • lens',lens,[],lambda v,z:part(v,z,15.0-2.1*(v/69)**2-1.31*(z/31)**2),'Carello • reflex',3.75,cn=True)
    rim('Fog • moulded edge',lens,part,[(1,5.5),(1,10.8),(.968,12.1)],'ruby')
    def prism(x,y):
        return part(x,y,6.7+2.65*(.56*(x/68)**2+.44*(y/29)**2)+.72*cos(.62*x)*sin(.91*y))
    grid('Fog • faceted cup',lin(-55,55,84),lin(-23,23,29),prism,'Carello • fog cups',sm=False)
    wire('Fog • outer flutes',[[part(x,z,11.86-1.87*(x/65)**2-.00107*z*z) for z in lin(-26,26,10)] for x in range(-65,66,2)],.43,'Carello • bright ribs',res=0)
    for j in (0,1):
        wire('Fog • prism bands',[[part(y,z,10.59-.00036*y*y) for y in lin(-51,51,18)] for z in lin(-21+j*33,-11+j*33,4)],.61,'Carello • red cups',res=1)
    for x in (-32,0,32):
        ball('Fog • capsule',part(x,0,9.3),(3.5,8.7,9.1),'Carello • stop filament',n=20)
        ring('Fog • ring',part(x,0,11.),X,11.69,1.36,'Carello • fog cups',48,7)
    for v in (-60,60):
        cyl('Screw',part(v,0,13.17),X,3.36,3.2,'polish',.61,18)
        wire('Fog • recess',[part(v+d,d,14.91) for d in (-1.8,1.8)],.67,'dark')
