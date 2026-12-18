"""Optional in-camera treatment and the film's gloss set-up.
Effects are left editable in the compositor. No composited backplate is used.
"""
from cinema import *
def finish(sc):
    red=bpy.data.materials['red'].node_tree.nodes['Principled BSDF']
    red.inputs['Coat Weight'].default_value=.905
    red.inputs['Coat Roughness'].default_value=.073
    red.inputs['Coat IOR'].default_value=1.522
    red.inputs['Base Color'].default_value=(.514,.0057,.0042,1)
    for m,ft in [('windscreen',1.69),('lexan',1.472)]:
        p=bpy.data.materials[m].node_tree
        for a in p.nodes:
            if a.type=='MATH' and a.operation=='MULTIPLY':a.inputs[1].default_value=ft
    for part in ['Satin • rear heat shield','Nickel • screen fasteners','Black nickel • grille backplates']:
        bpy.data.materials[part].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0.

def grade(sc):
    sc.view_layers[0].use_pass_mist=True
    mist=sc.world.mist_settings
    mist.start=1.8;mist.depth=1080.;mist.falloff='LINEAR'
    scene=bpy.data.node_groups.new('16:9 • Daylight negative','CompositorNodeTree')
    sc.compositing_node_group=scene
    sc.render.use_compositing=True
    sc.render.compositor_device='CPU'
    scene.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    l=scene.links.new
    def add(name,label,x,y):
        n=scene.nodes.new(name)
        n.name=n.label=label;n.location=(x,y)
        return n
    src=add('CompositorNodeRLayers','Full CG negative',-821,161)
    fade=add('ShaderNodeMath','Aerial perspective',-563,-156)
    fade.operation='MULTIPLY'
    fade.inputs[1].default_value=.341
    l(src.outputs['Mist'],fade.inputs[0])
    mix=add('ShaderNodeMix','Eifel daylight',-336,179)
    mix.data_type='RGBA'
    mix.inputs[7].default_value=(.369,.468,.63,1)
    l(fade.outputs[0],mix.inputs[0])
    l(src.outputs['Image'],mix.inputs[6])
    soften=add('CompositorNodeGlare','Sun glints',-84,206)
    for k,v in [('Type','Bloom'),('Quality','Medium'),('Threshold',1.46),('Smoothness',.44),('Strength',.078),('Saturation',.614),('Size',.265),('Clamp',True),('Maximum',14.)]:
        soften.inputs[k].default_value=v
    l(mix.outputs[2],soften.inputs['Image'])
    # The aperture on a shoulder-mounted interior camera opens up relative
    # to the exterior units. Keys are held through each cut, never interpolated.
    meter=add('CompositorNodeExposure','Camera metering',217,191)
    level=meter.inputs['Exposure']
    levels={1:.13,40:.0,91:.29,142:.0,245:0.,348:1.049,400:-.078,477:.0,554:.17,631:.812,670:.091,721:.031,798:.328}
    key(level,'default_value',list(levels),list(levels.values()),'CONSTANT')
    l(soften.outputs['Image'],meter.inputs['Image'])
    end=add('NodeGroupOutput','Filmed image',517,181)
    l(meter.outputs['Image'],end.inputs[0])
def install(sc):
    finish(sc)
    grade(sc)
    # Hold exposure length for a whole take. Short wheel-mounted exposures
    # limit five-spoke aliasing. Pan shots keep a longer streak in the trees.
    shutter={1:.208,40:.428,91:.307,142:.421,245:.407,348:.398,400:.422,
             477:.301,554:.277,631:.432,670:.389,721:.341,798:.382}
    key(sc.render,'motion_blur_shutter',list(shutter),list(shutter.values()),'CONSTANT')

