"""Verify the two delivered movies by decoding them. Run after conform.
No Blender session is needed. The inspection report is written in Checks.
"""
from pathlib import Path
import hashlib,json,csv,subprocess,sys,re
import numpy as np
from finish import inspect,ROOT,N
CHECK=ROOT/'output/Checks'
RATE=48000
CUTS={int(x['First frame']) for x in csv.DictReader((CHECK/'Shots.csv').open())}
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for c in iter(lambda:f.read(1024*1024*8),b''):h.update(c)
    return h.hexdigest()
def samples(path):
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:a:0','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)
def sound(path,mix):
    a=samples(path)
    # Decoders may expose up to one padded AAC frame after the edit list.
    excess=len(a)-len(mix)
    assert 0<=excess<1024,excess
    a=a[:len(mix)]
    assert np.all(np.isfinite(a))
    match=[float(np.corrcoef(x,y)[1,0])for x,y in zip(a.T,mix.T)]
    minimum=min(match)
    assert minimum>.945,(path,match)
    fullscale=float(np.max(np.abs(a)))
    assert .1<fullscale<1.,fullscale
    db=20*np.log10(np.max(1e-10+np.abs(a)))
    info=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-threads','2','-i',str(path),
        '-map','0:a:0','-filter_threads','2','-af','ebur128=peak=true','-f','null','-'],check=True,capture_output=True)
    stat=info.stderr.decode('utf8','replace').rsplit('Summary:',1)[-1]
    loud=float(re.search(r'I:\s*(-?[0-9.]+) LUFS',stat)[1])
    pk=float(re.search(r'Peak:\s*(-?[0-9.]+) dBFS',stat)[1])
    assert -16<loud<-13 and pk<0,(loud,pk)
    if path.suffix=='.mov':assert np.array_equal(a,mix)
    return dict(sample_rate=RATE,samples_per_channel=len(mix),decoder_end_padding=excess,correlation_to_mix=match,
        identical_to_mix=bool(np.array_equal(a,mix)),peak_dBFS=round(float(db),3),integrated_LUFS=loud,true_peak_dBTP=pk)
def frameinfo(path):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries',
        'frame=best_effort_timestamp_time','-of','json',str(path)])
    frames=json.loads(raw)['frames']
    pts=np.array([float(f['best_effort_timestamp_time'])for f in frames])
    assert len(pts)==N and np.max(abs(pts-np.arange(N)/30))<1.e-6
    return dict(count=len(pts),fps=30,first_sec=pts[0],last_sec=pts[-1],timing_error_s=float(np.max(abs(pts-np.arange(N)/30.))))
def scan(path):
    # Compare diffuse colour and motion of each pair at the same scale.
    h,w=180,320
    proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-filter_threads','4','-i',str(path),
            '-map','0:v:0','-vf','scale=320:180:flags=area:in_color_matrix=bt709,format=rgb24','-fps_mode','passthrough','-f','rawvideo','-'],
            stdout=subprocess.PIPE)
    last=None;rows=[];duplicates=[];black=[]
    i=0
    with proc.stdout as stream:
        while True:
            data=stream.read(h*w*3)
            if not data:break
            im=np.frombuffer(data,'uint8').reshape(h,w,3).astype('f')
            i+=1
            y=im[:,:,0]*.2126+im[:,:,1]*.7152+im[:,:,2]*.0722
            diff=0 if last is None else float(np.mean(abs(im-last)))
            if i>1 and diff<=.07:duplicates.append(i)
            if np.max(y)<12:black.append(i)
            last=im
            red=((im[:,:,0]-im[:,:,1]>40)&(im[:,:,0]-im[:,:,2]>43)&(im[:,:,0]>77))
            rows.append([i,int(i in CUTS),float(y.mean()),float(y.std()),float(y.max()),float(red.mean()),diff])
    assert proc.wait()==0 and i==N
    a=np.array(rows)
    assert np.isfinite(a).all()
    assert not duplicates,duplicates
    assert all(f>=N-1 for f in black),black
    assert rows[-1][2]<3.0,rows[-1]
    assert min(a[:N-10,3])>4.
    low=sorted(tuple((r[6],int(r[0]))) for r in rows if r[0]>1 and r[1]==0)
    report=dict(pre_fade_luma_mean=[round(float(k),3)for k in (a[:N-10,2].min(),a[:N-10,2].max())],
            dark_frames=black,near_duplicates=duplicates,minimum_in_shot_rgb_change=round(low[0][0],4),
            strongest_in_shot_changes_frames=[j for score,j in low[-7:][::-1]],cut_frames=sorted(CUTS))
    return a,report
def review(path,mix):
    data=inspect(path);v,a=data['streams']
    item={'file':str(path.relative_to(ROOT)), 'bytes':path.stat().st_size, 'sha256':sha(path),
        'frame_size':[v['width'],v['height']],'picture':v['codec_name'],'profile':v.get('profile',''),'pixel_format':v['pix_fmt'],
        'transfer':v['color_transfer'],'sound':a['codec_name'],'duration_s':float(data['format']['duration'])}
    item['pts']=frameinfo(path)
    item['audio']=sound(path,mix)
    matrix,item['scan']=scan(path)
    print(item['file'],item['audio'],item['scan'],flush=True)
    return item,matrix
def main():
    paths=[ROOT/'output/F40_Nordschleife.mp4',ROOT/'output/F40_Nordschleife_ProRes.mov']
    mix=samples(ROOT/'assets/Audio/Mix.wav')
    assert mix.shape==(1440000,2)
    report={'method':'Decoded timestamps and 320 × 180 frame statistics. RGB change is mean absolute difference, including camera cuts. Audio measured over the 30 second edit against Audio/Mix.wav.','files':[]}
    stats=[]
    for p in paths:
        item,frames=review(p,mix)
        report['files'].append(item);stats.append(frames)
    diff=np.abs(stats[0][:,2]-stats[1][:,2])
    report['max_difference_in_frame_mean_luma_between_encodes']=float(diff.max())
    assert diff.max()<3
    np.savetxt(CHECK/'FrameLevels.csv',stats[0],delimiter=',',fmt=['%d','%d','%.3f','%.3f','%.3f','%.6f','%.4f'],
        header='Frame,Start of shot,Luma mean,Luma sd,Luma peak,Red share,RGB change',comments='')
    (CHECK/'Playback.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
