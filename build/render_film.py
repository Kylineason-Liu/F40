"""Headless renderer. The saved .blend already includes the timeline."""
import sys,os
from pathlib import Path
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from cinema import *
import light
def peak_resident():
    try:
        import resource
        # ru_maxrss is bytes on macOS and KiB on Linux.
        units=2**20 if sys.platform=='darwin' else 1024.
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/units)
    except (AttributeError, ImportError, OSError):
        return None

def main():
    sc=bpy.context.scene
    if os.getenv('REGION'):
        xmin,ymin,xmax,ymax=map(float,os.environ['REGION'].split())
        sc.render.use_border=True
        sc.render.use_crop_to_border=True
        sc.render.border_min_x=xmin;sc.render.border_max_x=xmax
        sc.render.border_min_y=ymin;sc.render.border_max_y=ymax
    n=int(os.getenv('SPP',str(sc.cycles.samples)))
    width=int(os.getenv('W',str(sc.render.resolution_x)))
    oldev=sc.view_settings.exposure
    oldgrade=sc.view_settings.view_transform
    oldblur=sc.render.motion_blur_shutter
    oldthreshold=sc.cycles.adaptive_threshold
    oldmin=sc.cycles.adaptive_min_samples
    light.quality(sc,n,width)
    if 'SENSITIVITY' not in os.environ:sc.cycles.adaptive_threshold=oldthreshold
    if 'MINSAMPLE' not in os.environ:sc.cycles.adaptive_min_samples=min(oldmin,n)
    if 'EXPOSURE' not in os.environ:sc.view_settings.exposure=oldev
    if 'GRADE' not in os.environ:sc.view_settings.view_transform=oldgrade
    if 'BLUR' not in os.environ:sc.render.motion_blur_shutter=oldblur
    if 'LOOK' in os.environ:sc.view_settings.look=os.environ['LOOK']
    if 'GAIN' in os.environ:bpy.data.lights['Sun • Eifel'].energy=float(os.getenv('GAIN'))
    if 'BG' in os.environ:next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value=float(os.getenv('BG'))
    if os.getenv('FAST'):
        sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=1
        sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=6
    if 'BUDGET' in os.environ:sc.cycles.time_limit=float(os.environ['BUDGET'])
    if 'DEPTH' in os.environ:sc.render.image_settings.color_depth=os.environ['DEPTH']
    if os.getenv('NODOF'):
        for o in sc.objects:
            if o.type=='CAMERA':o.data.dof.use_dof=False
    light.metal(sc)
    out=Path(os.getenv('OUT',str(ROOT/'render/Nordschleife/Frames'))).resolve()
    out.mkdir(parents=True,exist_ok=True)
    frames=os.getenv('FRAMES','').split()
    if frames:frames=[int(k) for k in frames]
    else:frames=range(int(os.getenv('START','1')),int(os.getenv('END','900'))+1,int(os.getenv('STEP','1')))
    assert min(frames)>=1 and max(frames)<=900
    marker=sorted((m.frame,m.camera.name) for m in sc.timeline_markers if m.camera)
    assert len(marker)==13
    sc.render.use_sequencer=False
    log('Frames',len(frames),'x',width,sc.render.resolution_y,n,sc.view_settings.view_transform,sc.view_settings.exposure)
    start=time.time();count=0
    for fr in frames:
        p=out/f'NS_{fr:04d}.png'
        if p.exists() and p.stat().st_size>3500 and not os.getenv('REPLACE'):
            import struct
            with p.open('rb') as file:
                head=file.read(26)
                file.seek(-12,2)
                done=file.read(12)[4:8]==b'IEND'
            if done and head.startswith(b'\x89PNG\r\n\x1a\n'):
                if not sc.render.use_border:
                    check=struct.unpack('>IIBB',head[16:26])
                    spec=(width,sc.render.resolution_y,int(sc.render.image_settings.color_depth),2)
                    if check!=spec:raise ValueError(f'{p.name} {check} vs {spec}: choose a new output directory or set REPLACE=1')
                continue
        sc.frame_set(fr)
        if 'BLUR' in os.environ:sc.render.motion_blur_shutter=float(os.environ['BLUR'])
        assert sc.camera.name==[v for t,v in marker if t<=fr][-1],(fr,sc.camera.name)
        sc.render.filepath=str(p.with_suffix('.tmp.png'))
        t=time.time()
        bpy.ops.render.render(write_still=True)
        Path(sc.render.filepath).replace(p)
        count+=1
        log('SHOT',fr,sc.camera.name,'shutter',round(sc.render.motion_blur_shutter,3),'time',round(time.time()-t,2),'avg',round((time.time()-start)/count,2),'maxMiB',peak_resident())
        if (out/'STOP_AFTER_FRAME').exists():break
    log('Finished',count)
if __name__=='__main__':main()

