"""Bake the CC0 nursery library with a single shader per botanical surface.
Sources are listed in SOURCES.md. No linked textures survive packaging.
"""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema import *
from palette import Graph,principled
base=Path(os.environ.get('NURSERY',AS/'Raw'))
def vegetation(prefix,tex,alpha=True,tone=(1.,1.,1.),attr='',trans=.15):
    tree=principled(prefix,(.065,.113,.026)if alpha else (.14,.099,.063),.755,0,.256)
    g=Graph(tree)
    def path(part):
        return next(x for x in (base/tex[0]/'textures').glob(tex[1]+'_'+part+'_1k.*') if x.is_file() and not x.name.endswith('.part'))
    q=g.n('TexCoord',-1280,40)
    uv=q.outputs['UV']
    if attr:
        a=g.n('Attribute',-1290,-255);a.attribute_name=attr
        uv=a.outputs['Vector']
    c=g.img(path('diff'),uv,-985,281)
    info=g.n('ObjectInfo',-1312,660)
    v=g.ma(info.outputs['Random'],.64,.72,-949,542)
    grade=g.mix(c,(*tone,1.),x=-611,y=357)
    g2=g.mix(grade,v,x=-374,y=304)
    g.put(g2,g.p.inputs[0])
    if alpha:
        f=g.n('MapRange',-608,-18)
        a=g.img(path('alpha'),uv,-977,-31,False)
        g.put(a,f.inputs[0]);f.inputs[1].default_value=.334;f.inputs[2].default_value=.552
        g.put(f.outputs[0],g.p.inputs['Alpha'])
        # Add broad leaf translucence, but keep shadow cutouts physical.
        if trans>0:
            x=g.n('BsdfTranslucent',-71,486);g.put(g2,x.inputs[0])
            a=g.n('MixShader',276,332)
            vis=g.ma(f.outputs[0],trans,0,-209,618)
            g.put(vis,a.inputs[0]);g.put(g.p.outputs[0],a.inputs[1]);g.put(x.outputs[0],a.inputs[2])
            out=tree.node_tree.nodes['Material Output'];out.location=(533,328)
            g.put(a.outputs[0],out.inputs[0])
    else:
        try:
            nor=g.img(path('nor_gl'),uv,-875,-281,False);g.normal(nor,.437)
        except StopIteration:pass
    return tree

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f='fir_sapling_medium';b='tree_small_02'
    dk=vegetation('Crown / fir bark',(f,f+'_branches'),False,(.80,.768,.73),'UVMap')
    bark=vegetation('Crown / bark',(b,b),False,(.587,.569,.48))
    twig=vegetation('Crown / wood',(b,b+'_branch'),False,(.72,.69,.57),'UV_map_01')
    conifer=vegetation('Crown / needles',(f,f+'_twigs'),True,(.847,1.21,.784),'UVMap',.18)
    decid=vegetation('Crown / leaves',(b,b+'_leaves'),True,(.891,.99,.731),'',.247)
    greens={}
    for name,c in [('fern_02',(.69,1.17,.77)),('shrub_01',(.738,.875,.58)),('shrub_02',(.75,1.13,.56)),('shrub_04',(.66,.92,.65)),('grass_medium_02',(.895,.98,.673))]:
        greens[name]=vegetation(name,(name,name),True,c,trans=.175)
    keep={b:['tree_small_02_LOD1'],f:['fir_sapling_medium_a_LOD2','fir_sapling_medium_a_LOD1'],
         'fern_02':['fern_02_d','fern_02_a'],
         'shrub_01':['shrub_01_'+q+'_LOD3' for q in 'acd'],
         'shrub_02':['shrub_02_'+q+'_LOD2' for q in 'abc'],
         'shrub_04':['shrub_04_'+q+'_LOD2' for q in 'ac'],
         'grass_medium_02':['grass_medium_02_'+q for q in 'abde']}
    col=collection('Nursery   /   botanical specimens')
    alltrees=[]
    for slug,names in keep.items():
        with bpy.data.libraries.load(str(base/slug/(slug+'.blend')),link=False) as (src,dest):
            dest.meshes=[s for s in src.meshes if s in []]
            dest.objects=[o for o in src.objects if o in names]
        for source in dest.objects:
            o=obj(source.name+'  /  local',source.data,col)
            name=source.name
            bpy.data.objects.remove(source,do_unlink=True)
            o.name=name
            log('Prepare',name,len(o.data.polygons))
            alltrees.append(o)
            h=np.array([q[:]for q in o.bound_box])[:,2].max()
            if slug==b:
                # A tall forest tree has a clear lower bole, wider crown high up.
                for j,m in enumerate(o.data.materials):
                    o.data.materials[j]=decid if 'leaves' in m.name else twig if 'branch' in m.name else bark
            elif slug==f:
                for j,m in enumerate(o.data.materials):
                    o.data.materials[j]=conifer if 'twigs' in m.name else dk
            else:
                for j,m in enumerate(o.data.materials):o.data.materials[j]=greens[slug]
            if slug in [b,f]:
                data=np.empty(len(o.data.vertices)*3,'f')
                o.data.vertices.foreach_get('co',data)
                q=data.reshape(-1,3)
                fraction=np.clip(q[:,2]/h,0,1)
                extra=.153 if slug==b else .239 if name.endswith('LOD1') else .139
                q[:,2]+=h*extra*(1-(1-fraction)**7)
                # Compress lower radial spread in the planted pine stands.
                q[:,:2]*=(.87+.13*smooth(.17,.48,fraction))[:,None]
                o.data.vertices.foreach_set('co',q.ravel())
                o.data.update()
            o['Plant_height']=float(max(v[2] for v in o.bound_box))
            o['Source']='https://polyhaven.com/a/'+slug
    for im in bpy.data.images:
        if im.users>0 and im.type=='IMAGE' and im.filepath and not im.packed_file:
            if '/textures/' in im.filepath and Path(im.filepath).exists():im.pack()
    for o in alltrees:
        for m in o.data.materials:
            for e in m.node_tree.nodes:
                if e.type=='TEX_IMAGE' and not e.image.packed_file:e.image.pack()
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(AS/'Woodland.blend'),compress=True)
if __name__=='__main__':build()

