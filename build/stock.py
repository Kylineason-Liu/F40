"""Shared Cycles shader construction. All authored scales are in metres.
In particular texture coordinates never slide over animated surfaces.
"""
from cinema import *
from palette import Graph,mat,principled
from tailor import coat
FILM=AS/'Stock'
def simple(m,col,r=.46,metal=0.,spec=.42,clear=0.,gloss=.09,sheen=0.,br=0.):
    if isinstance(m,str):m=bpy.data.materials[m]
    m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    p=t.nodes.new('ShaderNodeBsdfPrincipled');p.location=73,124
    out=t.nodes.new('ShaderNodeOutputMaterial');out.location=507,112
    t.links.new(p.outputs[0],out.inputs[0])
    rgb=(*col,1.)
    for name,value in [('Base Color',rgb),('Roughness',r),('Metallic',metal),('Specular IOR Level',spec),
        ('Coat Weight',clear),('Coat Roughness',gloss),('Sheen Weight',sheen),('Sheen Tint',(*np.sqrt(col),1.)),
        ('Emission Color',rgb),('Emission Strength',br)]:
        p.inputs[name].default_value=value
    m.diffuse_color=rgb
    return Film(m)
def create(name,*args,**kw):
    return simple(bpy.data.materials.new(name),*args,**kw)
class Film(Graph):
    def __init__(self,m):
        super().__init__(m)
        self.m=m
        self.out=self.t.nodes['Material Output']
        self.out.location=(532,87)
        self.slots=self.p.inputs
        self.c=self.n('TexCoord',-2263,127)
        self.pos=self.c.outputs['Object']
        self.base=tuple(self.slots[0].default_value)
        self.ii=0
    def set(self,**kwargs):
        for name,v in kwargs.items():self.put(v,self.slots[name.replace('_',' ')])
    def bind(self,c,scale,x,y):
        return self.scale(c if c is not None else self.pos,scale if np.ndim(scale) else (scale,scale,scale),x,y)
    def noise(self,f,detail=3.,r=.61,distort=.0,c=None,x=-1732,y=None):
        y=self.ii if y is None else y;self.ii-=311
        n=self.n('TexNoise',x,y)
        self.put(self.pos if c is None else c,n.inputs['Vector'])
        for w,a in [('Scale',f),('Detail',detail),('Roughness',r),('Distortion',distort)]:n.inputs[w].default_value=a
        return n.outputs['Fac']
    def range(self,h,lo,hi,start=0.,end=1.,x=-1034,y=None):
        if y is None:y=self.ii+271
        a=self.n('MapRange',x,y)
        for j,v in enumerate([h,start,end,lo,hi]):self.put(v,a.inputs[j])
        return a.outputs[0]
    def math(self,kind,a,b,x=-697,y=402):
        op=self.n('Math',x,y)
        op.operation=kind
        self.put(a,op.inputs[0]);self.put(b,op.inputs[1])
        return op.outputs[0]
    def boxes(self,path,repeat,color=False,pos=None,x=-1584,y=None):
        if y is None:y=self.ii;self.ii-=326
        co=self.bind(pos,repeat,x-293,y-25)
        n=self.n('TexImage',x,y)
        n.image=img(path,color);n.projection='BOX';n.projection_blend=.318
        n.interpolation='Linear'
        self.put(co,n.inputs[0])
        return n.outputs[0]
    def weave(self,k,side,typ='Displacement',color=False):
        p=FILM/(k+'_'+typ+'.jpg')
        if not p.is_file():raise FileNotFoundError(p)
        return self.boxes(p,1./side,color)
    def emboss(self,h,depth,strength=.5,normal=None,x=-357,y=-241):
        a=self.n('Bump',x,y)
        self.put(h,a.inputs['Height'])
        self.put(depth,a.inputs['Distance']);self.put(strength,a.inputs['Strength'])
        if normal is not None:self.put(normal,a.inputs['Normal'])
        return a.outputs['Normal']
    def coloration(self,h,low=.6,high=1.39,r0=.25,r1=.76,src=None,x=-477,y=355):
        if src is None:src=self.base
        tone=self.range(h,low,high,r0,r1,x-278,y)
        return self.mix(src,tone,x=x,y=y)
    def component(self,k,vector=None,x=-1232,y=501):
        n=self.n('SeparateXYZ',x,y);self.put(self.pos if vector is None else vector,n.inputs[0])
        return n.outputs[k]
    def ao(self,base,d=.04,weight=.39,samples=3):
        a=self.n('AmbientOcclusion',-616,766)
        a.samples=samples
        self.put(d,a.inputs['Distance'])
        return self.mix(base,a.outputs['AO'],fac=weight,x=-184,y=487)
