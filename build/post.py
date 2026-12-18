"""Four lossless tracks that line up with the 30 fps camera cuts.
Only sound strips are added. Leave picture rendering to the actual 3D scene.
"""
from cinema import *
stems=['01-Motor','02-Trackside','03-Road-and-gearbox','04-Guitars']
def mix(sc):
    seq=sc.sequence_editor_create()
    assert len(seq.strips)==0
    for j,name in enumerate(stems):
        p=ROOT/'assets/Audio'/(name+'.wav')
        x=seq.strips.new_sound(name,str(p),j+1,1)
        x.volume=1.
        x.show_waveform=True
        if not x.sound.packed_file and hasattr(x.sound,'pack'):x.sound.pack()
        log('STEM',x.name,x.frame_final_duration,x.sound.packed_file is not None)
        assert int(x.frame_final_duration)==900
    sc.render.use_sequencer=False
    sc.render.ffmpeg.audio_mixrate=48000
    sc.render.ffmpeg.audio_channels='STEREO'
    sc.sync_mode='AUDIO_SYNC'
    sc.use_audio=True
    sc['Master']='assets/Audio/Mix.wav | 30.000 seconds | 48 kHz stereo | four matched stems'
    sc['Music']='Hi Fi Brutality • Jason Shaw, Audionautix.com • creativecommons.org/licenses/by/4.0/ • edited'
    sc['F40 field recording']='Car Trends • via Wikimedia Commons • creativecommons.org/licenses/by/3.0/ • sampled, re-pitched and mixed'
    sc['Relief and aerial data']='© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de'
    sc['Alignment']='© OpenStreetMap contributors • openstreetmap.org/copyright'
def titles(sc):
    sc.name='F40  /  NORDSCHLEIFE'
    for name in ['README.md','SOURCES.md']:
        p=ROOT/name
        if p.is_file():
            blob=bpy.data.texts.new(name)
            blob.use_fake_user=True
            blob.write(p.read_text())
    for o in sc.objects:
        if o.type=='CAMERA': o.data.show_passepartout=True
    sc.render.filepath='//../render/Preview/NS_'
    sc['GPU render']='Cycles • 2368 × 1332 • min 22, adaptive .019, max 96 • 16-bit PNG • build/render_film.py'
    sc['Conform']='build/finish.py • 1920 × 1080 • 30 fps • assets/Audio/Mix.wav'
    sc['Readme']='README.md and SOURCES.md are included in the Text Editor.'


def portable():
    """Retain image bytes and provide useful relative paths for manual unpacking."""
    import hashlib
    # Appending the nursery can leave the now-unused source library
    # registered until the file is saved. Keep the motion scene local.
    linked=[x.name for x in bpy.data.user_map() if x.library is not None]
    assert not linked,linked[:12]
    for im in list(bpy.data.images)+list(bpy.data.sounds):
        if hasattr(im,'source') and im.source!='FILE':continue
        assert im.packed_file and im.packed_file.size>0,im.name
        name=Path(im.filepath).name
        if not name:
            name={'Carbon  /  twill 2x2':'Carbon-twill.png','Catch fence • wire cells':'Fence-wire.png'}.get(im.name,'Embedded-'+str(im.packed_file.size)+'.png')
        relative='assets/Embedded/'+name
        for folder in ('assets/Surface','assets/Stock','assets/Survey','assets/Audio'):
            f=ROOT/folder/name
            if f.is_file() and hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(im.packed_file.data).digest():
                relative=folder+'/'+name
                break
        if hasattr(im,'filepath_raw'):im.filepath_raw='//'+relative.removeprefix('assets/')
        else:im.filepath='//'+relative.removeprefix('assets/')
