"""Conform rendered RGB frames and the 48 kHz master to the final 1080p cut.
Use an MP4 output for the AVC copy or a MOV output for a clean ProRes 422 HQ master.
Requires Python, NumPy, FFmpeg with libx264 and prores_ks, and FFprobe. No online services.
"""
from pathlib import Path
import json,os,subprocess,tempfile,sys,struct
from negative import cube
ROOT=Path(__file__).resolve().parents[1]
CREDIT="F40 engine and exhaust • Car Trends, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ | Source https://commons.wikimedia.org/wiki/File:Ferrari_F40_-_engine_and_exhaust_sound_(YouTube_yfF5gtwxBzY).opus | Sampled, retimed, re-pitched and mixed with original foley. Music • Hi Fi Brutality by Jason Shaw https://audionautix.com/Music/HiFiBrutality.mp3 • https://audionautix.com • CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | Edited and mixed. Terrain, heights and aerial data • © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de | https://www.govdata.de/dl-de/by-2-0 • reconstructed. Track alignment • © OpenStreetMap contributors https://www.openstreetmap.org/copyright • ODbL. CC0 assets from Poly Haven. Unofficial CG film."
N=900
def aperture(path):
    # Do not use a filter that negotiates 8-bit RGB early in the pipeline.
    # Calculate the cos^4 corner rolloff in 16-bit RGB and scale the
    # original 16-bit scene before the final conversion to YCbCr.
    import numpy as np
    y,x=np.ogrid[-540:540,-960:960]
    radius=np.hypot(y,x)/np.hypot(540,960)
    value=np.rint(np.cos(np.pi*.125*radius)**4*65535)
    with path.open('wb') as stream:
        stream.write(b'P6\n1920 1080\n65535\n')
        stream.write(np.repeat(value[:,:,None],3,axis=2).astype('>u2').tobytes())
def print_graph(lut='Eifel.cube', mask_input=2):
    # Combine a tight lens core with a low-amplitude scatter skirt. Preserve
    # the paint surface and road texture but avoid razor-edged HUD-like trim.
    return ('[0:v]format=gbrp16le,lut3d=file='+lut+':interp=tetrahedral,'
            'scale=1920:1080:flags=lanczos+accurate_rnd,setsar=1,format=gbrp16le,split=3[core][soft][halo];'
            '[soft]gblur=sigma=.77:steps=2[softfocus];'
            '[halo]gblur=sigma=3.4:steps=2[skirts];'
            '[core][softfocus]blend=all_mode=normal:all_opacity=0.716[glass];'
            '[glass][skirts]blend=all_mode=normal:all_opacity=0.958[graded];'
            f'[{mask_input}:v]format=gbrp16le,setsar=1[mask];'
            '[graded][mask]blend=all_mode=multiply:repeatlast=1,format=gbrp16le')
def granulation(amount=.148):
    # An independent monochrome texture changes every frame. Overlay makes
    # grain most noticeable at middle densities and quiet at black and white.
    # Only the synthetic random field passes through gray8.
    return (',split=2[pic][clock];[clock]scale=1696:954:flags=fast_bilinear,format=gray,'
            'lut=y=128,noise=c0s=72:c0_seed=488691:c0f=t,scale=1920:1080:flags=bicubic+accurate_rnd:in_range=full:out_range=full,'
            'format=gbrp16le,gblur=sigma=.383:steps=1,setsar=1[emulsion];'
            '[pic][emulsion]blend=all_mode=overlay:all_opacity='+str(float(amount))+',format=gbrp16le')
def filters(master=False,lut='Eifel.cube',finish=True):
    common=print_graph(lut)
    if not master:common+=granulation()
    common+=',scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,'
    if master:common+='format=yuv422p10le'
    else:common+='format=yuv420p'
    if finish:common+=f',fade=type=out:start_frame={N-11}:nb_frames=10:color=black'
    return common+',setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[print]'
def check_sources(folder):
    dims=set()
    for j in range(1,N+1):
        path=folder/f'NS_{j:04d}.png'
        with path.open('rb')as f:
            header=f.read(32)
            assert header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR',path
            dims.add(struct.unpack('>IIBB',header[16:26]))
            f.seek(-12,2)
            assert f.read(12)[4:8]==b'IEND',path
    assert len(dims)==1,dims
    w,h,depth,rgb=dims.pop()
    assert w>=1920 and 16*h==9*w and depth in (8,16) and rgb==2,(w,h,depth,rgb)
    print('Input',w,h,depth,'bit RGB',flush=True)
def inspect(path):
    master=Path(path).suffix.lower()=='.mov'
    args=['ffprobe','-v','error','-of','json','-count_frames','-show_streams','-show_format',str(path)]
    data=json.loads(subprocess.check_output(args))
    v,a=data['streams']
    assert (int(v['nb_read_frames']),v['width'],v['height'],v['r_frame_rate'])==(N,1920,1080,'30/1')
    assert v['color_space']=='bt709' and v['color_transfer']=='bt709' and v['color_primaries']=='bt709',str({k:v.get(k) for k in ('color_space','color_transfer','color_primaries')})
    assert a['channels']==2 and a['sample_rate']=='48000'
    if master:
        assert (v['codec_name'],v['pix_fmt'],v['codec_tag_string'],a['codec_name'])==('prores','yuv422p10le','apch','pcm_s24le')
    else:
        assert (v['codec_name'],v['pix_fmt'],a['codec_name'])==('h264','yuv420p','aac')
    assert all(abs(float(s['duration'])-N/30)<.0001 for s in (v,a,data['format'])),[s.get('duration')for s in (v,a,data['format'])]
    assert data['format']['tags']['comment']==CREDIT
    return data
def conform(folder,output):
    folder=Path(folder).resolve();output=Path(output).resolve()
    assert output.suffix.lower() in ('.mov','.mp4')
    output.parent.mkdir(parents=True,exist_ok=True)
    master=output.suffix.lower()=='.mov'
    check_sources(folder)
    with tempfile.TemporaryDirectory(dir=output.parent,prefix='.conform-')as tmp:
        temp=Path(tmp)
        cube(temp/'Eifel.cube',.72)
        aperture(temp/'Aperture.ppm')
        filename='cut'+output.suffix.lower()
        if master:
            encode=['-c:v','prores_ks','-profile:v','hq','-threads:v','7','-quant_mat','hq','-c:a','pcm_s24le']
        else:
            encode=['-c:v','libx264','-crf','14','-preset','slow','-threads:v','7','-profile:v','high','-level:v','4.1',
                    '-x264-params','keyint=60:min-keyint=8:ref=4:aq-mode=3:aq-strength=0.87:deblock=-1,-1',
                    '-c:a','aac','-b:a','320k']
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-stats','-threads','3','-filter_complex_threads','5',
            '-framerate','30','-start_number','1','-i',str(folder/'NS_%04d.png'),'-i',str(ROOT/'assets/Audio'/'Mix.wav'),
            '-framerate','30','-i','Aperture.ppm','-filter_complex',filters(master),'-map','[print]','-map','1:a:0',
            '-t',str(N/30),*encode,
            '-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','30000',
            '-ar','48000','-ac','2','-movflags','+faststart',
            '-metadata','title=F40  /  Nordschleife','-metadata','artist=F40 Atelier','-metadata','comment='+CREDIT,
            '-metadata:s:v:0','handler_name=Nordschleife / Cycles','-metadata:s:a:0','handler_name=F40 / Stereo master',filename]
        subprocess.run(cmd,check=True,cwd=tmp)
        data=inspect(temp/filename)
        (temp/filename).replace(output)
        print(output,data['format']['size'],'bytes,',N,'pictures at 30 fps')
if __name__=='__main__':
    conform(sys.argv[1] if len(sys.argv)>1 else ROOT/'render/Nordschleife/Frames',sys.argv[2] if len(sys.argv)>2 else ROOT/'output/F40_Nordschleife.mp4')

