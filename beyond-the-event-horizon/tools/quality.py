"""Check frame continuity, decode every video frame and verify all subtitle cues."""
from pathlib import Path as P
import subprocess as sp,json
import numpy as np
master=P('delivery/BEYOND_THE_EVENT_HORIZON.mp4')
def get(*args):return sp.check_output([str(x) for x in args])
info=json.loads(get('ffprobe','-v','error','-show_streams','-show_format','-of','json',master))
v,a=info['streams']
assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'],v['color_space'])==('h264',1920,1080,'60/1','yuv420p','bt709')
assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000')
assert int(v['nb_frames'])==10920
assert abs(float(a['duration'])-182)<.021 and float(v['duration'])==182
pts=get('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',master)
assert sorted(map(int,pts.decode().splitlines()))==list(range(0,10920000,1000))
raw=get('ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',master,'-vf','scale=96:54:flags=fast_bilinear','-f','rawvideo','-pix_fmt','gray','-')
frames=np.frombuffer(raw,'uint8').reshape(-1,54,96)
assert len(frames)==10920
maxima=frames.max((1,2));dark=np.flatnonzero(maxima<12)
flat=(frames[1:]==frames[:-1]).all((1,2))
def intervals(indices):
 if not len(indices):return []
 return [(round(float(g[0])/60,3),round(float(g[-1]+1)/60,3)) for g in np.split(indices,np.where(np.diff(indices)!=1)[0]+1)]
silent=get('ffmpeg','-v','error','-xerror','-i',master,'-map','0:a:0','-f','s16le','-ac','1','-ar','16000','-')
pcm=np.frombuffer(silent,'<i2').astype('float32')/32768
assert 181.99<=len(pcm)/16000<182.10
def tm(s):
 h,m,r=s.split(':');return int(h)*3600+int(m)*60+float(r.replace(',','.'))
cues=P('delivery/事件视界之外.srt').read_text('utf-8-sig').strip().split('\n\n')
script=P('edit/dialog.tsv').read_text('utf-8').strip().splitlines()
assert len(cues)==len(script)==34
end=0;levels=[]
for i,cue in enumerate(cues):
 n,tc,s=cue.splitlines()
 a0,b0=map(tm,tc.split(' --> '))
 line_start,role,w=script[i].split('\t')
 assert int(n)==i+1 and s==w and end<=a0<b0<=182 and abs(float(line_start)-a0)<.061
 levels.append(round(float(20*np.log10(np.mean(pcm[round(a0*16000):round(b0*16000)]**2)**.5)),2))
 end=b0
assert min(levels)>-30
out={'format':'1920×1080 60fps BT.709 H.264 / AAC 48kHz stereo','duration_seconds':182,'frames_decoded':len(frames),'unique_presentation_timestamps':len(pts.splitlines()),'size_bytes':master.stat().st_size,'black_intervals':intervals(dark),'repeated_intervals_at_96px_over_0.1s':[p for p in intervals(np.where(flat)[0]) if p[1]-p[0]>.1],'subtitles':len(cues),'subtitle_mix_dbfs':levels}
print(json.dumps(out,ensure_ascii=False,indent=2))
P('work/quality.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
