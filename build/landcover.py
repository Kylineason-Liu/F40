"""Surveyed openings and service areas, drawn in UTM relative to the scene origin.
Bake masks at mesh vertices. Surface detail always comes from albedo maps in metres.
"""
import numpy as np
from roads import smooth
def masks(x,y,for_verge=False):
    # R is the field, G is compacted earth, B is hardstanding.
    meadow=np.zeros_like(x,dtype='f')
    dirt=meadow.copy()
    asphalt=meadow.copy()
    if for_verge:meadow[:]=1.
    # At the track this mask is shared with the final rows of the shoulder.
    def region(limits,tracks):
        a,b,c,d=limits
        q=(x>a)&(x<b)&(y>c)&(y<d)
        if not np.any(q):return
        u=x[q];v=y[q]
        base,soil,pave=tracks(u,v)
        meadow[q]=np.maximum(meadow[q],base)
        dirt[q]=soil
        asphalt[q]=pave
    def trail(x,y,cp,feather=1.5):
        # Variable width centreline across the mound and along the spectator path.
        out=np.zeros_like(x)
        for (x0,y0,w0),(x1,y1,w1)in zip(cp,cp[1:]):
            dx=x1-x0;dy=y1-y0
            f=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1)
            d=np.hypot(x-(x0+f*dx),y-(y0+f*dy))-(w0+(w1-w0)*f)
            out=np.maximum(out,smooth(feather,-feather,d))
        return out
    def area(x,y,pts,w=1.55):
        # Interior of a convex polygon specified counterclockwise.
        mask=np.ones_like(x)
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
            d=((x1-x0)*(y-y0)-(y1-y0)*(x-x0))/np.hypot(x1-x0,y1-y0)
            mask*=smooth(-w,w,d)
        return mask
    def karussell(x,y):
        q=np.minimum(np.hypot(x+718,y-425),np.hypot(x+708,y-400))
        # Faded turf and twin ruts in the recessed infield.
        path=[(-715,432,1.8),(-710,435,4.8),(-703,440,6.5),(-690,451,6.5),(-680,461,3.8),(-661,477,2.6),(-642,495,2.5),(-625,515,2.4)]
        soil=trail(x,y,path)
        lane=trail(x,y,[(-704,443,1.55),(-700,447,2.5),(-697,451,2.1),(-697,455,2.6)])
        soil*=1-.79*lane
        soil=np.maximum(soil,.48*trail(x,y,[(-716,445,.25),(-714,438,.49),(-713,436,.96)]))
        return smooth(93,50,q),soil,0.
    def brun(x,y):
        q=smooth(84,60,np.hypot(x-673.,y-202.))
        q=np.maximum(q,smooth(82,60,np.hypot(x-674.,y-148.)))
        q=np.maximum(q,smooth(68,46,np.hypot(x-653.,y-260.)))
        hard=area(x,y,[(693,183),(864,153),(840,217),(698,254),(688,232)],2.4)
        hard=np.maximum(hard,area(x,y,[(694,142),(824,127),(826,155),(696,179)],2.45))
        hard=np.maximum(hard,area(x,y,[(690,229),(716,237),(690,272),(678,263)]))
        path=trail(x,y,[(680,149,1.75),(683,161,3.69),(682,199,4.95),(681,238,3.57),(675,257,3.76),(658,274,2.85),(641,283,1.9),(596,294,1.12)])
        path=np.maximum(path,trail(x,y,[(651,302,1.6),(669,292,1.73),(678,285,2.37),(685,269,3.18),(684,258,5.71)]))
        path=np.maximum(path,.92*trail(x,y,[(591,297,1.8),(638,294,1.64),(660,285,3.11),(686,268,4.1)]))
        return np.maximum(q,hard),path,hard
    def pfg(x,y):
        field=smooth(58,43,np.hypot(x-251,y+471))
        field=np.maximum(field,smooth(85,53,np.hypot(x-264,y+381)))
        path=trail(x,y,[(249,-318,1.6),(247,-344,2.5),(243,-372,1.35),(244,-421,1.65),(246,-489,2.15)])
        path=np.maximum(path,trail(x,y,[(277,-344,2.4),(262,-407,2.47),(250,-479,2.64),(244,-506,2.31)]))
        road=trail(x,y,[(270,-448,4.5),(254,-490,4.85),(231,-548,4.5)])
        road=np.maximum(road,area(x,y,[(237,-512),(258,-516),(257,-499),(239,-488)]))
        return field,path,road
    region((-827,-603,295,534),karussell)
    region((553,867,62,336),brun)
    region((181,332,-557,-278),pfg)
    return np.stack((meadow,dirt,asphalt,np.ones_like(x)),axis=-1)

