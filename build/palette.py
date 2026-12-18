"""Film-specific surface shaders. Metallic rails use rolled zinc;
asphalt and grass use UV scales in metres with independent local paint masks."""
from cinema import *
from ringspec import tile_name
mat={}
def principled(name,col,rough=.62,metal=0,spec=.43,em=0,coat=0):
    m=bpy.data.materials.new('NS • '+name)
    m.use_nodes=True;m.diffuse_color=(*col,1)
    p=m.node_tree.nodes['Principled BSDF']
    for k,v in [('Base Color',(*col,1.)),('Roughness',rough),('Specular IOR Level',spec),('Metallic',metal),('Coat Weight',coat),('Emission Color',(*col,1.)),('Emission Strength',em)]:
        p.inputs[k].default_value=v
    mat[name]=m
    return m
class Graph:
    def __init__(self,m):
        self.t=m.node_tree;self.p=self.t.nodes['Principled BSDF']
    def n(self,kind,x,y):
        q=self.t.nodes.new('ShaderNode'+kind);q.location=(x,y);return q
    def put(self,x,y):
        if hasattr(x,'is_output'):self.t.links.new(x,y)
        else:y.default_value=x
    def img(self,imgfile,coord,x,y,color=True):
        a=self.n('TexImage',x,y)
        a.image=img(imgfile,color)
        self.put(coord,a.inputs['Vector'])
        return a.outputs[0]
    def mix(self,a,b,op='MULTIPLY',fac=1.,x=-445,y=188):
        m=self.n('MixRGB',x,y);m.blend_type=op
        self.put(fac,m.inputs[0]);self.put(a,m.inputs[1]);self.put(b,m.inputs[2])
        return m.outputs[0]
    def scale(self,a,b,x=-1180,y=20):
        m=self.n('VectorMath',x,y);m.operation='MULTIPLY'
        self.put(a,m.inputs[0]);self.put(b,m.inputs[1]);return m.outputs[0]
    def ma(self,u,k,b,x=-570,y=-500):
        m=self.n('Math',x,y);m.operation='MULTIPLY_ADD'
        self.put(u,m.inputs[0]);self.put(k,m.inputs[1]);self.put(b,m.inputs[2]);return m.outputs[0]
    def rand(self,coord,f,detail=3,x=-862,y=-365):
        a=self.n('TexNoise',x,y);self.put(coord,a.inputs['Vector'])
        a.inputs['Scale'].default_value=f;a.inputs['Detail'].default_value=detail
        return a.outputs['Fac']
    def normal(self,im,strength=.7):
        node=self.n('NormalMap',-341,-375)
        self.put(im,node.inputs['Color'])
        node.inputs[0].default_value=strength
        self.put(node.outputs[0],self.p.inputs['Normal'])
    def bump(self,h,d=.0004,k=.38):
        a=self.n('Bump',-269,-210)
        self.put(h,a.inputs['Height']);a.inputs['Distance'].default_value=d
        a.inputs['Strength'].default_value=k
        self.put(a.outputs[0],self.p.inputs['Normal'])
def mapped(name,source,spatial,scale=(1.,1.,1.),rough=.82,spec=.27,intensity=.64,world=False):
    surf=principled(name,(.09,.12,.08),rough,0,spec)
    g=Graph(surf)
    u=g.n('TexCoord',-1480,-12).outputs['Object' if world else 'UV']
    uv=g.scale(u,spatial)
    texture=g.img(AS/'Surface'/(source+'_Diffuse.jpg'),uv,-920,390)
    nor=g.img(AS/'Surface'/(source+'_nor_gl.jpg'),uv,-892,-160,False)
    diffuse=g.mix(texture,(*scale,1.),x=-565,y=266)
    g.put(diffuse,g.p.inputs[0])
    g.normal(nor,intensity)
    return surf
def colorvar(name,base,variability,rough,metal=0,spec=.45,micro=0,dist=.00013):
    m=principled(name,base,rough,metal,spec)
    g=Graph(m)
    coord=g.n('TexCoord',-1449,29).outputs['Object']
    n=g.rand(coord,5.3,3,-1076,344)
    per=g.ma(n,variability,1-variability*.5,-856,265)
    rgb=g.mix((*base,1),per)
    if micro:
        b=g.rand(coord,micro,2,-1090,-244)
        rgb=g.mix(rgb,g.ma(b,.72,.64,-780,-170),fac=.57,x=-264,y=227)
        g.bump(b,dist)
    g.put(rgb,g.p.inputs[0])
    return m
def asphalt(key,lo,hi):
    name=f'Asphalt {key}  {lo} → {hi}'
    m=principled(name,(.086,.089,.09),.684,0,.34)
    g=Graph(m)
    q=g.n('TexCoord',-1596,20).outputs['UV']
    uv=g.scale(q,((hi-lo)/2.27,14/2.27,1),-1375,74)
    p=g.img(AS/'Surface'/tile_name(key,lo),q,-1026,625)
    grains=g.img(AS/'Surface/asphalt_track_Diffuse.jpg',uv,-1079,288,False)
    n=g.img(AS/'Surface/asphalt_track_nor_gl.jpg',uv,-1035,-251,False)
    factor=g.mix(grains,(7.34,8.25,8.98,1),x=-716,y=268)
    albedo=g.mix(p,factor,fac=.845,x=-382,y=328)
    g.put(albedo,g.p.inputs[0])
    g.normal(n,.86)
    g.put(g.ma(grains,.72,.625,-675,-104),g.p.inputs['Roughness'])
    # Dry porous aggregate with bright, coated binder between the stones.
    # A single grazing microfacet lobe would turn the back straight white.
    aggregate=g.n('BsdfDiffuse',-53,-497)
    g.put(albedo,aggregate.inputs['Color'])
    g.put(.49,aggregate.inputs['Roughness'])
    g.put(g.p.inputs['Normal'].links[0].from_socket,aggregate.inputs['Normal'])
    surface=g.n('MixShader',365,80)
    g.put(g.ma(grains,.29,.204,85,-437),surface.inputs[0])
    g.put(aggregate.outputs[0],surface.inputs[1])
    g.put(g.p.outputs[0],surface.inputs[2])
    out=g.t.nodes.get('Material Output');out.location=(607,80)
    g.put(surface.outputs[0],out.inputs['Surface'])
    return m
def make():
    for name,base,variation,rough,metal,spec,detail,h in [
        ('Armco zinc',(.397,.415,.431),.43,.419,.766,.51,46,.000118),
        ('Rails recessed',(.187,.203,.213),.53,.53,.775,.42,58,.000152),
        ('Concrete lip',(.245,.243,.211),.47,.86,0,.23,104,.0016),
        ('Rust',(.105,.075,.052),.89,.695,.57,.28,67,.00031),
        ('Kerb red',(.366,.018,.015),.58,.72,0,.38,159,.00084),
        ('Kerb chalk',(.608,.572,.524),.39,.76,0,.31,152,.00084),
        ('Edge wear',(.166,.157,.128),.45,.812,0,.27,171,.00061),
        ('Fence green',(.061,.111,.073),.335,.496,.318,.45,0,0),
        ('Galvanized',(.287,.311,.317),.576,.48,.694,.5,0,0)]:
        colorvar(name,base,variation,rough,metal,spec,detail,h)
    for name,rgb,rough,metal in [
        ('Joint',(.024,.024,.021),.82,0.),('Anchor',(.218,.237,.251),.306,.95),('Drilled steel',(.077,.085,.082),.58,.59),
        ('Chainlink',(.101,.111,.107),.55,.77),('Paint W',(.72,.752,.747),.569,.175),('Paint R',(.51,.014,.008),.478,.26),
        ('Post black',(.014,.016,.017),.457,.122),('Road black',(.021,.022,.023),.814,.032),('Post white',(.769,.753,.716),.421,.084),
        ('Signal amber',(.926,.239,.015),.244,.14),('Earth',(.123,.081,.031),.941,0.),('Access',(.28,.26,.221),.81,.026)]:
        principled(name,rgb,rough,metal)
    for source,name,spatial,scale in [
        ('grass_ground','Verge',(.318,.318,1),(.715,.965,.58)),
        ('grass_concrete_pavement','Drain pavers',(.496,.496,1),(.79,.816,.776)),
        ('forest_leaves_04','Needles',(.441,.441,1),(.389,.609,.635)),
        ('gravel','Gravel',(.398,.398,1),(2.8,3.31,4.17)),
        ('asphalt_04','Concrete',(.24,.24,1),(.91,.906,.925))]:
        mapped(name,source,spatial,scale)
    def open_grass(g,coord):
        a=g.img(AS/'Surface'/'grass_ground_Diffuse.jpg',g.scale(coord,(.338,.338,1.),-1315,-176),-1050,-152)
        color=g.mix(a,(.606,.878,.592,1),x=-712,y=-88)
        tone=g.ma(g.rand(coord,.174,4,-1033,-546),1.326,.38,-753,-419)
        tint=g.mix(color,tone,fac=.8,x=-583,y=-179)
        return tint
    def lay(g,pos,source=None):
        run=open_grass(g,pos)
        mask=g.n('Attribute',-2282,-321)
        mask.attribute_name='Tint'
        rgb=g.n('SeparateXYZ',-2048,-391)
        g.put(mask.outputs[0],rgb.inputs[0])
        # Deliberately use the same texture on the inner island and the shoulders.
        soil=g.img(AS/'Surface'/'gravel_Diffuse.jpg',g.scale(pos,(.289,.289,1.),-1730,-817),-1390,-789)
        m=g.ma(g.rand(pos,.352,4,-1564,-1114),1.33,.43,-1131,-1086)
        soil=g.mix(soil,m,fac=.76,x=-842,y=-965)
        path=g.mix(soil,(2.72,2.51,2.27,1),x=-603,y=-761)
        pit=g.mix(soil,(1.37,1.48,1.79,1),x=-539,y=-1004)
        cur=g.mix(source,run,op='MIX',fac=rgb.outputs[0],x=-293,y=246) if source is not None else run
        cur=g.mix(cur,path,op='MIX',fac=rgb.outputs[1],x=-84,y=-99)
        return g.mix(cur,pit,op='MIX',fac=rgb.outputs[2],x=131,y=-151)
    m=mat['Verge']
    g=Graph(m)
    pos=g.n('NewGeometry',-1581,120).outputs['Position']
    g.put(lay(g,pos),g.p.inputs[0])
    for name in ['Verge','Needles','Concrete','Drain pavers','Gravel','Kerb chalk','Kerb red']:
        g=Graph(mat[name])
        # Broken, dusty surfaces also exhibit less directional reflection.
        diffuse=g.n('BsdfDiffuse',88,-931)
        for k in ['Base Color','Normal']:
            socket=g.p.inputs[k]
            if socket.is_linked:g.put(socket.links[0].from_socket,diffuse.inputs[0 if k=='Base Color'else 'Normal'])
            elif k=='Base Color':g.put(socket.default_value,diffuse.inputs[0])
        g.put(.41,diffuse.inputs['Roughness'])
        mix=g.n('MixShader',462,57)
        g.put(.274 if name in ['Kerb chalk','Kerb red'] else .151,mix.inputs[0])
        g.put(diffuse.outputs[0],mix.inputs[1]);g.put(g.p.outputs[0],mix.inputs[2])
        out=g.t.nodes.get('Material Output');out.location=(737,80)
        g.put(mix.outputs[0],out.inputs[0])
    for name in ['Terrain','Wooded background']:
        m=principled(name,(.12,.15,.052),.918,0,.219)
        g=Graph(m)
        p=g.n('TexCoord',-1611,588).outputs['UV']
        pos=g.n('NewGeometry',-1581,-140).outputs['Position']
        a=g.img(AS/'Survey/Eifel.jpg',p,-1127,648)
        factor=g.mix(a,(.938,1.034,.86,1),x=-782,y=532)
        if name=='Terrain':
            factor=lay(g,pos,factor)
        else:
            n=g.rand(pos,.331,4,-1095,-50)
            factor=g.mix(factor,g.ma(n,1.05,.42,-712,-114),fac=.87,x=-360,y=255)
            g.bump(n,.146,.24)
        g.put(factor,g.p.inputs[0])
