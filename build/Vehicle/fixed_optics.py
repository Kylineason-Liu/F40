"""Fixed auxiliary lamps under the clear cover. Dimensions are visual estimates in mm.
The lens face is the datum. From above the silver face runs across the car.
The indicator is a separate lens with a wedge of exposed amber at its crown."""
from forge import *
from materials import shader, pane

#                         x       y      z     width   height  yaw   upward tilt
SILVER =                 (270.0, 607.5, 409.45,  94.4,  82.2,   .26,  .48)
AMBER =                  (296.9, 730.7, 405.67, 128.4,  55.2,   7.71,    .17)


def finishes():
    shader('Lamp • black moulding', (.013,.014,.015), .012,.57,.229, .04,.31, noise=2360,grain=.000011)
    shader('Lamp • silver flange', (.50,.52,.54), .945,.174,.41, .17,.15,.045)
    shader('Lamp • silver bowl', (.69,.71,.72), .938,.206,.41, .28,.14,.084)
    shader('Lamp • amber well', (.74,.301,.031), .72,.225,.409,.24,.143,.118)
    shader('Lamp • amber return', (.46,.184,.037), .248,.243,.41,.37,.177,.081)
    shader('Lamp • pressed amber', (.424,.174,.024), .364,.27,.43,.55,.12,.132)
    shader('Lamp • prism return',(.76,.367,.052),.728,.123,.43,.34,.093,.163)
    shader('Lamp • prism stop',(.171,.058,.009),.382,.246,.327,.32,.137,.036)
    pane('Lamp • amber prismatic lens', (.979,.834,.438), .94, .028)
    pane('Lamp • clear pressed glass', (.958,.982,.986), 1.13, .025)
    pane('Lamp • clear rolled edge', (.796,.866,.891), 1.16, .047)


def local(h, design):
    x, y, z, w, t, yaw, pitch = design
    a,b = radians(yaw), radians(pitch)
    ctr = V((x,h*y,z))
    across = V((sin(a),h*cos(a),0))
    rise = V((cos(a)*sin(b),-h*sin(a)*sin(b),cos(b)))
    ahead = V((-cos(a)*cos(b),h*sin(a)*cos(b),sin(b)))
    def on(u, v, d=0):
        return ctr + across*u + rise*v + ahead*d
    return on, (across,rise,ahead), w, t


def part(label,h,fn,mat,rings,**kwargs):
    """Lathe a rounded rectangle from aligned quarters so its bevel doesn't shear."""
    rrings=[]
    for w,t,r,z in rings:
        row=[]
        perimeter=rr(0,0,w,t,r,11)
        # Subdivide the long sides to follow the actual lens crown. Keep
        # point counts identical on every row, even at the small aperture.
        for i,(a,b) in enumerate(perimeter):
            c,d=perimeter[(i+1)%len(perimeter)]
            steps=(42 if i in (11,35) else 20) if i%12==11 else 1
            for j in range(steps):
                x,y=lerp(a,c,j/steps),lerp(b,d,j/steps)
                row.append(fn(x,y,z(x,y) if callable(z) else z))
        rrings.append(row)
    return rows(label,rrings,mat,close=True,flip=h<0,**kwargs)


def build(h,amber):
    fn,ax,w,t = local(h,AMBER if amber else SILVER)
    u,v,f = ax
    label = 'Direction indicator' if amber else 'Quad lamp'
    black = 'Lamp • black moulding'
    metal = 'Lamp • silver flange'
    # In plan the outer lens converges towards a straight backing flange.
    # Recessing the front in one constant-width frame makes the orange
    # line almost disappear when viewed straight down.
    def seat(a,b):
        return -(12.2-.131*a) if amber else -6.1
    def lip(a,b):
        return -.76-.97*(a/(w/2))**2-.46*(b/(t/2))**2
    r = 4.0 if amber else 10.1
    body=part(label+' • housing',h,fn,black,[
        (w-10,t-12,r,-37),(w+5,t+6,r+3,-28.2),(w+6.2,t+7.5,r+3,-24.7),
        (w+6.2,t+7.5,r+3,lambda a,b:seat(a,b)-1.5),
        (w+5.8,t+7.1,r+2.9,lambda a,b:seat(a,b)-.66),
        (w+4.6,t+6,r+2.2,seat),(w-.8,t-.8,r,seat),
        (w-2.2,t-2.2,r,lambda a,b:seat(a,b)-1.6)],cap=False)
    if not amber:
        # The bright glass return reads as a thin horizontal band in plan.
        part(label+' • sprung bezel',h,fn,'Lamp • silver flange',[
            (w+2.4,t+2.1,r+1.2,-5.52),(w+2.5,t+2.5,r+1.35,-4.63),
            (w+1.68,t+1.6,r+1,-3.41),(w+.52,t+.5,r+.48,-3.28)])
    body['Lens centre mm'] = list(fn(0,0))
    body['Horizontal axis'] = list(u)
    body['Up axis'] = list(v)
    body['Outward normal'] = list(f)
    body['Face width mm'] = w
    body['Face height mm'] = t
    # A three-dimensional rolled lip. The colour wraps over the upper
    # edge of the indicator, but not across the lamp next to it.
    edge = 'Lamp • amber return' if amber else 'Lamp • clear rolled edge'
    part(label+' • lens return',h,fn,edge,[
        (w-.9,t-1,r,lambda a,b:seat(a,b)-.5),
        (w+.46,t+.4,r,lambda a,b:seat(a,b)+.6),
        (w+.46,t+.4,r,lambda a,b:lip(a,b)-.72),
        (w,t,r,lip),(w-1.5,t-1.5,r-.5,lambda a,b:lip(a,b)+.79),
        (w-3,t-3,r-1,lambda a,b:lip(a,b)+1.02),
        (w-4.4,t-4.4,r-1.5,lambda a,b:lip(a,b)+.8)])
    if amber:
        # Press mark and fine tooling ribs on the visible upper return.
        # Follow the red-to-black taper without extending beyond the flange.
        ribs=[]
        for a in (-55,-51,-47,-43,-39,-35,-31,-27,-23,-19,-15,-11,-7,-3,1,5,9,13,17,21,25,29,33,37,41,45,49,53):
            b=t/2+.2
            lo,hi=seat(a,b)+1.17,lip(a,b)-1.05
            if hi-lo<1.2:continue
            ribs.append([fn(a,b+.002,d) for d in (lo,hi)])
        wire(label+' • crown ribs',ribs,.117,'Lamp • pressed amber',res=2)
        for a in (-29,26):
            b=t/2+.2
            wire(label+' • mould line',[fn(a,b+.018,d) for d in (seat(a,b)+.87,lip(a,b)-.95)],.293,'Lamp • prism stop',res=2)
    if not amber:
        part(label+' • crimped rim',h,fn,metal,[
            (w+1,t+1,r,-6.42),(w+1.1,t+1.1,r,-4.6),
            (w+.8,t+.8,r,-3.88),(w-.2,t-.2,r,-3.54),(w-3,t-3,r-1,-4.2)])
        part(label+' • polished edge',h,fn,metal,[
            (w-2.8,t-2.8,r-1,-4.9),(w-4.1,t-4.1,r-1.1,-2.9),
            (w-6.6,t-6.6,r-2,-2.03),(w-8.5,t-8.5,r-2,-3.12),(w-9.4,t-9.4,r-2,-7.1)])
    def rolled(a,b):
        return lip(a,b)+.84
    # The reflector continues backwards under the glazed edge. A thin
    # coloured wall surrounds the indicator, the silver insert has a bowl.
    col = 'Lamp • amber well' if amber else 'Lamp • silver bowl'
    part(label+' • reflector',h,fn,col,[
        (w-3.4,t-3.4,r-.6,lambda a,b:lip(a,b)-.95),
        (w-4,t-4,r-.74,lambda a,b:lip(a,b)-2.2),
        (w-6,t-6,r-1,-11.1),(w-8,t-8,r-2,-17.3),
        (w-16,t-16,r-2,-24),(w-33,t-24,r-3,-28.3),(16,14,3,-30.1)],cap=False)
    # Physical optics. Preserve a broad, unfluted lower mirror on the
    # auxiliary lamp and use a pressed, finer prismatic field on the signal.
    def bowl(a,b):
        if amber:
            sag = 7.3*a*a+4.4*b*b
            s = 2.9*a
            return fn((w/2-3.8)*a,(t/2-3.8)*b,
                      -22.5+sag+.15*cos(11*pi*a)+.11*cos(6*pi*b)+s)
        sag = 15.2*a*a+10.75*b*b
        s = fade(-.25,.24,b)
        return fn((w/2-4)*a,(t/2-4)*b,
                  -30.1+sag - 1.48*b-.78*a*b + s*(.13*cos(11*pi*a+.4*b)+.17*cos(5*pi*b))
                  +.15*cos(2.42*pi*a+1.8*b)+.122*cos(2.8*pi*b+1.46*a)-.137*cos(5*a-3.2*b))
    grid(label+' • formed bowl',lin(-1,1,92),lin(-1,1,58),bowl,col,flip=h<0)
    if not amber:
        # Small axial bulb, retaining flange and a horizontal shield.
        cyl('Lamp bulb',fn(0,2,-23),f,8.3,6.4,metal,1.2,42)
        ring('Lamp • bulb collar',fn(0,2,-19.6),f,8.5,.94,metal)
        ball('Lamp • capsule',fn(0,1.8,-15.2),(5.5,5.7,8.2),'clear',ax,32)
        ball('Lamp • cap',fn(0,1.8,-10.4),(4.75,4.9,3.1),'polish',ax,24)
        for b in (-6.6,6.8):
            wire('Lamp • shield edge',[fn(a,b+.00024*a*a,-11.5-.0031*a*a) for a in lin(-37,37,44)],.52,metal)
        strip('Lamp • beam shield',[fn(a,1.19,-9.5-.003*a*a) for a in lin(-34,34,38)],
              [fn(a,1.1,-15.6-.003*a*a) for a in lin(-34,34,38)],'chrome',solid=.58)
    else:
        ball(label+' • capsule',fn(0,-1.4,-13),(9.4,8.6,7.3),'Lamp • amber return',ax,n=24)
        for a in (-43,43):
            ring(label+' • fixing',fn(a,0,-9.1),f,3.2,.49,'Lamp • pressed amber',26)
            cyl(label+' • screw',fn(a,0,-9.1),f,1.56,2.63,'steel',.22,16)
    # Follow each corner; no projected rectangles through the fillets.
    def pressed(a,b):
        rr0=r-1.8
        dz=max(0,abs(b)-(t/2-r))
        half=w/2-r+sqrt(max(0,rr0**2-dz**2))
        q=half*a
        base=rolled(q,b)
        field=fade(.995,.88,abs(a))*fade(t/2-1.9,t/2-6,abs(b))
        if amber:
            # Steeper ribs at either end; finer check prisms in the centre.
            band=fade(19,24,abs(q))
            rib=.13*cos(q*2*pi/3.16)+.057*cos(2*pi*b/3.38)
            facet=.105*cos(q*2*pi/3.82)+.02*cos(b*pi)
            relief=lerp(rib,facet,band)+.077*cos(5*a)+.039*sin(.39*b)
        else:
            relief=(.043*cos(q*2*pi/7.15)+.071*cos(b*2*pi/6.74))*fade(-4,7,b)
            relief+=.013*cos(q*.371+b*.1)
        return fn(q,b,base+field*(relief+.54))
    grid(label+' • fluted glass',lin(-1,1,224 if amber else 109),
         lin(-t/2+1.8,t/2-1.8,95 if amber else 65),pressed,
         'Lamp • amber prismatic lens' if amber else 'Lamp • clear pressed glass',flip=h<0)
    if amber:
        # Fine castellated rear face of the lens, behind the glossy skin.
        def prism(a,b):
            zone=fade(17,25,abs(a))
            crown=.176*cos(2*pi*a/3.36)+.104*cos(2*pi*b/3.54)*(1-.74*zone)
            return fn(a,b,-2.94+crown)
        grid(label+' • diffusion matrix',lin(-59.,59.,238),lin(-22.,22.,102),prism,'indicator optic',flip=h<0)
        # Alternating small prismatic ribs. No painted texture on the cover.
        # The upright teeth are stronger at each shoulder. The central array
        # breaks the reflector into little rectangular glints as on the car.
        def tooth(a,b):
            half=.98+.48*fade(17,35,abs(a))
            return fn(a,b,-5.62+.56*cos(a*pi/1.91)*half+.44*cos(b*pi/1.87))
        grid(label+' • knurled centre',lin(-58,58,210),lin(-22.4,22.4,83),tooth,'Lamp • prism return',flip=h<0)
        ribs=[[fn(x,b,-3.67) for b in (-22.6,22.6)] for x in lin(-58,58,31)]
        bars=[[fn(a,z,-3.74) for a in (-58,58)] for z in lin(-22.3,22.3,12)]
        wire(label+' • prism ribs',ribs,.308,'Lamp • prism stop',res=1)
        wire(label+' • prism borders',bars,.22,'Lamp • prism stop',res=1)
        # Short plated ribs at the inner edges of each cell catch the lamp
        # at glancing angles rather than illuminating the whole insert.
        for n in range(7):
            lines=[]
            for a in lin(-29.,29.,15):
                b=3.7*(n-3)
                lines.append([fn(a-1.23,b-1.22,-2.2),fn(a+1.12,b-1.14,-2.2)])
            wire(label+' • catch teeth',lines,.279,'Lamp • amber well',res=1)
        # Clear amber edge flutes sit on a stepped pair of reflectors.
        for k in [-1,1]:
            ribs=[[fn(k*x,y,-2.33) for y in (-23.1,23.1)] for x in (32.,36.,40.,44.,48.,52.)]
            wire(label+' • shoulder ribs',ribs,.62,'Lamp • amber well',res=2)
        wire(label+' • edge piping',[fn(x,y,-1.8) for x,y in rr(0,0,w-6,t-6,3.2,8)],.55,'Lamp • pressed amber',True,res=1)
    else:
        # The seat flange and rim are visible at the sides of the pressed glass.
        for k in (-1,1):
            guides=[]
            for a in (38.6,39.7,41.1,42.,43.):
                guides.append([fn(k*a,z,-1.9) for z in (-29,28.)])
            wire(label+' • return flutes',guides,.46,'clear',res=2)
        wire(label+' • glaze highlight',[fn(a,b,-3.5) for a,b in rr(0,0,w-4.86,t-4.93,9,13)],.56,metal,True,res=2)
        # Subtle parallel cylinder lenses only over the top portion.
        for k in (10.8,20.3,29.6):
            wire(label+' • upper flute',[fn(a,k,-1.7-.00032*a*a) for a in lin(-40.,40.,32)],.186,'clear',res=1)
        for a in [-34,-26,-18,-10,10,18,26,34]:
            wire(label+' • optic',[fn(a,b,-1.32-.00055*b*b) for b in lin(6.3,32.7,26)],.132,'clear')
