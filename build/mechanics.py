"""Synchronise steering, suspended mass, gauges, contact wheels and brake optics."""
from cinema import *
def install(data):
    sc=bpy.context.scene
    o=lambda name:sc.objects['F40 | '+name]
    t=data['frame'];zeros=np.zeros_like(t)
    road=o('Road');sprung=o('Suspension')
    road.rotation_mode='QUATERNION'
    key(road,'location',t,data['position'])
    key(road,'rotation_quaternion',t,data['rotation'])
    heave,bank,pitch=data['chassis'].T
    key(sprung,'location',t,np.c_[zeros,zeros,heave])
    key(sprung,'rotation_euler',t,np.c_[bank,pitch,zeros])
    for j,w in enumerate(['FL','FR','RL','RR']):
        hub=o('Upright '+w);rim=o('Rim '+w)
        q=np.tile(np.array(hub.location),(len(t),1))
        q[:,2]+=data['wheels'][:,j]
        key(hub,'location',t,q)
        if j<2:key(hub,'rotation_euler',t,np.c_[zeros,zeros,data['yaw'][:,j]])
        key(rim,'rotation_euler',t,np.c_[zeros,data['spins'][:,j],zeros])
        sc.objects['Car • Rim '+w].cycles.motion_steps=3
    steer=o('Steering wheel')
    key(steer,'rotation_axis_angle',t,np.column_stack((data['handwheel'],np.tile(np.array(steer.rotation_axis_angle[1:]),(len(t),1)))))
    # The knob travels through the dog-leg. Positive X is forward.
    g=data['lever']
    key(o('Gear lever'),'location',t,np.asarray(o('Gear lever').location)+np.c_[g[:,0],g[:,1],zeros])
    key(o('Gear lever'),'rotation_euler',t,np.c_[-g[:,1]*.25,g[:,0]*.389,zeros])
    for part,angle in [('Tach',np.deg2rad(-5.+234*data['rpm']/10000)),('Speed',np.deg2rad(-5.+234*data['speed']*.01)),('Boost',np.deg2rad(-19+175*data['pedal']*.94))]:
        key(o(part),'rotation_euler',t,np.c_[angle,zeros,zeros])
    for name,glow in [('Carello • red cups',2.7),('Carello • stop filament',6.6),('Carello • bright ribs',4.2),('tail',1.58),('signal red',1.35)]:
        mat=bpy.data.materials[name]
        inp=mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
        key(inp,'default_value',t,inp.default_value+glow*data['brake'])
    # Rigid transformation blur only, with denser samples for the rotating wheels.
    for ob in sc.objects:
        if ob.type=='MESH':
            ob.cycles.use_deform_motion=False
    log('Vehicle animations: hubs, brakes, wheel, shift, instruments')

