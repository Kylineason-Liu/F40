"""One physical sun direction for all stations. Split off the solar hot
spot for stable direct lighting through the moving tree canopy."""
from cinema import *
def light(sc):
    world=bpy.data.worlds.new('Nordschleife • late afternoon')
    sc.world=world
    world.use_nodes=True
    graph=world.node_tree
    graph.nodes.clear()
    l=graph.links.new
    def n(t,x,y):
        q=graph.nodes.new('ShaderNode'+t);q.location=x,y;return q
    angle=float(os.getenv('SUNAZ','-170.5'))
    elev=float(os.getenv('HEIGHT','34.1'))
    solar=float(os.getenv('DISCANGLE','-34.233'))
    true_height=float(os.getenv('ORIGINAL_HEIGHT','47.856'))
    coords=n('TexCoord',-1321,280)
    mapping=n('Mapping',-1064,265)
    l(coords.outputs['Generated'],mapping.inputs[0])
    mapping.inputs['Rotation'].default_value[2]=radians(solar-angle)
    env=n('TexEnvironment',-809,288)
    env.image=img(Path(os.getenv('PANORAMA',str(AS/'Surface/kloofendal_48d_partly_cloudy_puresky.hdr'))))
    mapping.inputs['Scale'].default_value[2]=math.tan(radians(true_height))/math.tan(radians(elev))
    l(mapping.outputs[0],env.inputs[0])
    # Clip only the compact sun for indirect illumination. Keep the full
    # dynamic range visible to the camera and the glossy clear coat.
    clip=n('VectorMath',-472,120);clip.operation='MINIMUM';clip.inputs[1].default_value=(5.4,5.4,5.4)
    l(env.outputs[0],clip.inputs[0])
    # Keep an extended crown of radiance in glossy rays, but let the
    # analytic sun represent the disc for high-quality moving shadows.
    path=n('LightPath',-967,634)
    glossy=n('Math',-755,697);glossy.operation='MAXIMUM'
    l(path.outputs['Is Camera Ray'],glossy.inputs[0])
    l(path.outputs['Is Glossy Ray'],glossy.inputs[1])
    dome=n('VectorMath',-485,671);dome.operation='MINIMUM'
    cap=float(os.getenv('LUMINANCE','81.'))
    dome.inputs[1].default_value=(cap,cap,cap)
    l(env.outputs[0],dome.inputs[0])
    view=n('VectorMath',-222,677);view.operation='SCALE'
    view.inputs['Scale'].default_value=float(os.getenv('LIGHTBOX','1.087'))
    l(dome.outputs[0],view.inputs[0])
    splitlight=n('MixRGB',64,571)
    l(glossy.outputs[0],splitlight.inputs[0]);l(clip.outputs[0],splitlight.inputs[1]);l(view.outputs[0],splitlight.inputs[2])
    # The pure sky is reflected below the horizon in the source panorama.
    split=n('SeparateXYZ',-811,-267)
    l(coords.outputs['Generated'],split.inputs[0])
    grad=n('MapRange',-569,-295)
    grad.inputs[1].default_value=-.084;grad.inputs[2].default_value=.047
    grad.inputs[3].default_value=.042;grad.inputs[4].default_value=1.
    l(split.outputs[2],grad.inputs[0])
    shade=n('VectorMath',314,243);shade.operation='SCALE'
    l(grad.outputs[0],shade.inputs['Scale']);l(splitlight.outputs[0],shade.inputs[0])
    bg=n('Background',589,188);bg.inputs[1].default_value=float(os.getenv('SKY','2.132'))
    l(shade.outputs[0],bg.inputs[0]);l(bg.outputs[0],n('OutputWorld',851,178).inputs[0])
    a=bpy.data.lights.new('Sun • Eifel','SUN')
    a.energy=float(os.getenv('SUN','5.62'))
    a.angle=radians(float(os.getenv('SOLAR_SIZE','.635')))
    a.color=(1.,.889,.765)
    obs=obj(a.name,a,collection('19  /  Daylight'))
    v=V([cos(radians(elev))*cos(radians(angle)),cos(radians(elev))*sin(radians(angle)),sin(radians(elev))])
    obs.location=v*90
    obs.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    return world
def quality(sc,spp=96,w=1920):
    sc.render.engine='CYCLES'
    sc.cycles.samples=spp
    sc.cycles.max_bounces=6
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=4
    sc.cycles.transmission_bounces=5
    sc.cycles.transparent_max_bounces=10
    sc.cycles.caustics_refractive=False;sc.cycles.caustics_reflective=False
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=float(os.getenv('SENSITIVITY','.018'))
    sc.cycles.adaptive_min_samples=min(int(os.getenv('MINSAMPLE','24')),spp)
    sc.cycles.sample_clamp_indirect=6.
    sc.cycles.use_denoising=True
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_prefilter='ACCURATE'
    sc.cycles.use_animated_seed=False
    sc.render.use_persistent_data=True
    sc.render.resolution_percentage=100
    sc.render.resolution_x=w;sc.render.resolution_y=round(w*.5625)
    sc.view_settings.view_transform=os.getenv('GRADE','AgX')
    if sc.view_settings.view_transform=='AgX':sc.view_settings.look=os.getenv('LOOK','AgX - Medium High Contrast')
    sc.view_settings.exposure=float(os.getenv('EXPOSURE','-.16'))
    sc.render.fps=30;sc.render.fps_base=1.
    sc.render.film_transparent=False
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth=os.getenv('DEPTH','16')
    sc.render.image_settings.compression=15
    sc.render.use_motion_blur=True
    sc.render.motion_blur_shutter=float(os.getenv('BLUR','.432'))
    sc.render.use_file_extension=True
    sc.render.filepath='//../render/Preview/NS_'
    sc.frame_start=1;sc.frame_end=900
def metal(sc):
    if os.getenv('DEVICE')=='CPU':
        sc.cycles.device='CPU';return
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='METAL'
    p.refresh_devices()
    avail=[d for d in p.devices if d.type=='METAL']
    if not avail:raise RuntimeError('Metal is not available in this rendering environment.')
    for d in p.devices:d.use=d.type=='METAL'
    sc.cycles.device='GPU'
    log('GPU',[d.name for d in avail])

