"""White cards and floor relationship for the four inspection sets.
Grazing sources shape the silhouette without burning out the floor at low elevations.
The animation has independent daylight, exposure and paint.
"""
import bpy

def install(root):
    body=bpy.data.collections['Light links   /   F40 body and fittings']
    levels={'01 ':.821, '04 ':.897, '05 ':.836, 'Wheel softbox':.81,
            '02 ':.862, '03 ':.918, '09 ':.743, '10 ':.85, 'Cabin':.728,
            'Sill':.77, 'Cockpit':.79, 'Cluster':.81, 'Dash':.812,
            'Side window':1.22, '11 ':.815, 'Front return':.811, 'Rear return':.71}
    start=('06 ','07 ','Rear glass •','11 ','12 ','13 ','Side window scrim')
    for ob in root.objects:
        if ob.type!='LIGHT':continue
        if ob.name.startswith(start):ob.light_linking.receiver_collection=body
        scale=next((ratio for prefix,ratio in levels.items() if ob.name.startswith(prefix)),1.)
        ob.data.energy*=scale
    for mat in bpy.data.materials:
        if not mat.name.startswith('Silk •'):continue
        glow=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
        glow.inputs[1].default_value*=.84 if 'low' in mat.name else .672
    red=bpy.data.materials['red'].node_tree.nodes['Principled BSDF']
    red.inputs[0].default_value=(.54,.00335,.0051,1)
    red.inputs['Coat Weight'].default_value=.776
    red.inputs['Coat Roughness'].default_value=.066
    graph=bpy.data.materials['floor'].node_tree
    floor=graph.nodes['Principled BSDF']
    tint=(.637,.619,.598,1)
    if floor.inputs[0].is_linked:
        src=floor.inputs[0].links[0].from_socket
        mul=graph.nodes.new('ShaderNodeMixRGB')
        mul.label='Dark matte cove'
        mul.location=floor.location.x-206,floor.location.y+182
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1.
        mul.inputs[2].default_value=tint
        graph.links.new(src,mul.inputs[1])
        graph.links.new(mul.outputs[0],floor.inputs[0])
    else:
        floor.inputs[0].default_value=tuple(v*k for v,k in zip(floor.inputs[0].default_value,tint))
    floor.inputs['Specular IOR Level'].default_value=.301
    rf=floor.inputs['Roughness'].links[0].from_node
    rf.inputs['To Min'].default_value=.151
    rf.inputs['To Max'].default_value=.503
    root.view_settings.exposure=-1.115

