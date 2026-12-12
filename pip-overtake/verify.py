"""Verify the finished MP4 by decoding every single video and audio frame."""
from assemble import *
import numpy as np
import hashlib
source=root/name; info=probe(source); v,a=info['streams']
assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'],v['r_frame_rate'],int(v['nb_frames']))==('h264',1920,1080,'yuv420p','60/1','60/1',3600)
assert (a['codec_name'],int(a['sample_rate']),a['channels'])==('aac',48000,2)
assert float(info['format']['duration'])==float(v['duration'])==float(a['duration'])==60.
assert float(v['start_time'])==float(a['start_time'])==0.
info['sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
p=sp.Popen(['ffmpeg','-nostdin','-xerror','-threads','3','-loglevel','error','-i',str(source),'-filter_complex_threads','1','-filter_complex','[0:v]split[x][y];[y]scale=192:108:flags=area,format=gray[g]','-map','[x]','-threads','1','-f','framemd5','-y',str(root/'frames.txt'),'-map','[g]','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE)
lumas=[];peak=[];dif=[]
for i in range(3600):
 data=p.stdout.read(192*108)
 assert len(data)==192*108, i
 x=np.frombuffer(data,np.uint8).astype(np.int16)
 lumas.append(x.mean());peak.append(int(x.max()))
 dif.append(np.abs(x-prev).mean() if i else 0)
 prev=x
 if not i%600:print('decoded',i,flush=True)
assert p.stdout.read()==b'' and p.wait()==0
md5s=(root/'frames.txt').read_text().splitlines();assert '#tb 0: 1/60' in md5s
records=[s.split(',') for s in md5s if not s.startswith('#')]
assert [int(r[2]) for r in records]==list(range(3600))
hashes=[r[-1].strip() for r in records]
deltas=np.asarray(dif);luma=np.asarray(lumas)
info['frames']={'decoded':len(hashes),'distinct_yuv_hashes':len(set(hashes)),'duplicate_neighbors':[j for j in range(1,len(hashes)) if hashes[j]==hashes[j-1]],'first_pts':0,'last_pts':3599,'timebase':'1/60','black_frames':[i for i,m in enumerate(peak) if m<12],'mean_luma_minmax':[min(lumas),max(lumas)],'largest_changes':{str(i):round(dif[i],2) for i in deltas.argsort()[::-1][:15]},'cut_threshold_8bit':37,'change_frames':[int(i) for i in np.where(deltas>37)[0]],'every_2s_boundary_difference':[round(dif[j],3) for j in range(120,3600,120)]}
if (root/'frames.json').exists():
 cuts=[round(60*i)for i in json.loads((root/'frames.json').read_text())['cuts']]
 info['frames']['out_of_cut_changes_over_37']=[i for i in info['frames']['change_frames'] if i not in cuts]
 info['frames']['max_whole_second_difference_excluding_edits']=round(max(dif[i] for i in range(60,3600,60) if i not in cuts),3)
with wave.open(str(root/'overtake.wav'),'rb') as s:
 ref=np.frombuffer(s.readframes(2880000),'<i2').astype('float64').reshape(-1,2)
aud=sp.check_output(['ffmpeg','-xerror','-loglevel','error','-i',str(source),'-map','0:a','-ac','2','-ar','48000','-f','f32le','-'])
out=np.frombuffer(aud,'<f4').reshape(-1,2)
assert len(out)>=2880000
info['audio_check']={'samples_per_channel_before_end_trim':len(out),'peak_after_decode':float(np.abs(out).max()),'zero_lag_correlation_with_master_each_5s':[round(float(np.corrcoef(ref[j:j+240000].ravel(),out[j:j+240000].ravel())[0,1]),5) for j in range(0,2880000,240000)]}
print(json.dumps(info,indent=2,ensure_ascii=False))
(root/'master-QA.json').write_text(json.dumps(info,indent=2,ensure_ascii=False))
assert not info['frames']['black_frames'] and len(set(hashes))==3600
assert min(info['audio_check']['zero_lag_correlation_with_master_each_5s'])>.95
