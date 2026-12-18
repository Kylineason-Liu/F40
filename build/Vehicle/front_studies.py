"""Registered detail cameras. The same cameras can also be installed temporarily
in a previous build. All aim coordinates are design mm, spans are in metres."""
from forge import *


# azimuth, elevation, roll, distance and horizontal field at the target,
# Blender shift, focus. Registration is local to the nose, not a whole-car fit.
studies={
    'OpticsPlan': (0,90,0,4.0,.531,0,0,(252,684,451)),
    'OpticsHigh': (.221,69.531,.674,2.22342,.632,(1514-986.725)/(.790*632),-(1064-940.368)/(.790*632),(360,0,513)),
    'OpticsLeft': (-17.68,20.907,-.191,2.92606,.522,(1024-1030.229)/(1.524*522),-(686-508.874)/(1.524*522),(340,680,510)),
    'OpticsRight': (2.61,22.022,9.08,3.26253,.532,(966-969.759)/(1.588*532),-(696-508.256)/(1.588*532),(340,-680,510)),
    'IntakeFace': (-.03,-.91,.091,24.320,.74,(1390-979.083)/(.649*740),-(633-503.654)/(.649*740),(360,0,513)),
    'IntakeRake': (37.872,14.054,-1.808,4.7816,.762,(966-1163.543)/(1.717*762),-(739-409.19)/(1.717*762),(340,680,510)),
    'IntakeNear': (47.426,9.1,-.436,8.96596,.794,(1214-830.371)/(1.194*794),-(935-593.18)/(1.194*794),(360,0,513)),
    'IntakeProfile': (88.93072015947872, 1.1868949521904797, 0.07268320737436525, 22.0, 0.79340063006656, -0.7993660909567089, -0.05505615726687767, (970, 788, 388)),
    'IntakeSide': (86.2,.3,0,9.2,.823,0,0,(248,588,337)),
    'IntakeSweep': (62,2.2,0,3.75,.91,0,0,(134,575,324)),
    'IntakePair': (0,0,0,12.9,2.158,0,0,(190,0,328)),
}


def install(scene, cameras, studio_group):
    for key, (az, el, roll, d, span, dx, dy, ctr) in studies.items():
        if key in scene.objects:
            cameras[key] = scene.objects[key]
            continue
        lens = bpy.data.cameras.new(key)
        lens.sensor_width = 36
        lens.lens = 36 * d / span
        lens.clip_start = .01
        lens.clip_end = 250
        lens.shift_x = dx
        lens.shift_y = dy
        c = bpy.data.objects.new(key, lens)
        studio_group.objects.link(c)
        a, b = radians(az), radians(el)
        axis = V((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
        c.location = position(ctr) + axis * d
        if el == 90:
            c.rotation_euler = (0, 0, radians(90))
            lens.type = 'ORTHO'
            lens.ortho_scale = span
        else:
            c.rotation_euler = (-axis).to_track_quat('-Z', 'Y').to_euler()
            c.rotation_euler.rotate_axis('Z', radians(roll))
        cameras[key] = c
