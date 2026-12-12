"""Full-stream QA; independent of the renderer. Invoke after assemble.sh."""
import hashlib, subprocess, wave, json
from pathlib import Path
import numpy as np
M=Path('work/dist/GPT-6.3_Astra_Beyond_Imagination_1080p60.mp4')
Q=Path('work/decoded.framemd5')
def run(*argv):return subprocess.check_output(list(map(str,argv)))
info=json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',M))
V,A=info['streams']
assert [V[k] for k in ['width','height','codec_name','pix_fmt','r_frame_rate','avg_frame_rate','nb_frames','duration']]==[1920,1080,'h264','yuv420p','60/1','60/1','3600','60.000000']
assert [A[k] for k in ['codec_name','sample_rate','channels','duration']]==['aac','48000',2,'60.000000']
assert float(info['format']['duration'])==60
assert V['start_time']==A['start_time']=='0.000000'
print('Decoding and checking every frame',flush=True)
small=run('ffmpeg','-nostdin','-loglevel','error','-xerror','-y','-threads','4','-i',M,'-filter_threads','1','-map','0:v','-fps_mode','passthrough','-f','framemd5',Q,'-map','0:v','-fps_mode','passthrough','-vf','scale=160:90:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','-')
frames=np.frombuffer(small,np.uint8).reshape(-1,90,160)
assert len(frames)==3600
black=np.where((frames<6).sum((1,2))/14400>.995)[0].tolist()
assert not black
h=[];bad=[]
for s in Q.read_text().splitlines():
    if s.startswith('#'):continue
    a=[q.strip() for q in s.split(',')]
    if int(a[2])!=len(h) or int(a[3])!=1:bad.append(a)
    h.append(a[-1])
assert len(h)==len(set(h))==3600 and not bad
delta=np.array([np.abs(frames[i].astype('i2')-frames[i-1]).mean() for i in range(1,3600)])
with wave.open('work/score.wav','rb') as f:
    assert f.getnframes()==2880000 and f.getframerate()==48000
    ref=np.frombuffer(f.readframes(2880000),'<i2').reshape(-1,2)
snd=run('ffmpeg','-v','error','-xerror','-i',M,'-map','0:a','-f','s16le','-acodec','pcm_s16le','-')
raw=np.frombuffer(snd,'<i2').reshape(-1,2)
assert len(raw)>=len(ref)
sync={}
for t in (0,.622,4.78,5,9.99,12.5,17.74,20,24.95,29.825,30.1,35,40,45,49.85,50,54.92,55,57.5,59.5):
    n=int(t*48000);sync[str(t)]=round(np.corrcoef(raw[n:n+18000].ravel(),ref[n:n+18000].ravel())[0,1],7)
assert min(sync.values())>=.95
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for d in iter(lambda:f.read(1048576),b''):h.update(d)
    return h.hexdigest()
res={'master':M.name,'bytes':M.stat().st_size,'sha256':digest(M),'file_seconds':info['format']['duration'],
'video':{k:V[k] for k in ['codec_name','width','height','pix_fmt','r_frame_rate','avg_frame_rate','nb_frames','start_time','duration','color_range','color_space','color_transfer','color_primaries']},
'checks':{'decoded_unique_frames':len(set(h)),'black_frames':black,'black_threshold':'99.5% of 160x90 luminance <6 per image','pts_gaps':bad,'frame_change_min_median_max':[float(delta.min()),float(np.median(delta)),float(delta.max())],'largest_changes_seconds':[(round((i+1)/60,4),round(float(delta[i]),4)) for i in delta.argsort()[:-13:-1]]},
'audio':{k:A[k] for k in ['codec_name','channels','sample_rate','start_time','duration','duration_ts']},'score_zero_lag_correlations':sync}
print(json.dumps(res,indent=2))
Path('work/qa.json').write_text(json.dumps(res,indent=2))

