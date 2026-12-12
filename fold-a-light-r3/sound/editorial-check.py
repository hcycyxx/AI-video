"""Delivery preflight: inspect entire finished stream, conservative tech checks. NOT aesthetic acceptance."""
import argparse,json,subprocess,sys,hashlib
from pathlib import Path
q=argparse.ArgumentParser();q.add_argument('movie',type=Path);q.add_argument('output',type=Path);a=q.parse_args()
def run(v):return subprocess.run(v,capture_output=True,check=True).stdout.decode('utf8','replace')
def probe(p):return json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
p=probe(a.movie);v=next(x for x in p['streams'] if x['codec_type']=='video');au=next(x for x in p['streams'] if x['codec_type']=='audio');r={'file':a.movie.name,'sha256':hashlib.sha256(a.movie.read_bytes()).hexdigest(),'bytes':a.movie.stat().st_size,'video':{i:v.get(i) for i in ('codec_name','width','height','pix_fmt','avg_frame_rate','color_space','color_range','color_transfer','color_primaries','duration','nb_read_frames')},'audio':{i:au.get(i) for i in ['codec_name','sample_rate','channels','duration','start_time','bit_rate']},'purpose':'Delivery technical preflight only. Aesthetic and commercial review is performed independently.'}
with a.movie.open('rb') as f:early=f.read(2**15)
r['mp4_seekable_faststart']=early.find(b'moov')>=0 and (early.find(b'mdat')<0 or early.find(b'moov')<early.find(b'mdat'))
t=str(a.movie)
h=run(['ffmpeg','-v','error','-xerror','-i',t,'-map','0:a','-c','copy','-f','streamhash','-hash','sha256','-']).strip()
r['aac_packet_hash']=h
# Track exact frame presentation granularity using presentation order, not coded packet order.
lines=run(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',t]).splitlines()
ts=[float(s.split(',')[0]) for s in lines if s.split(',')[0].strip()]
r['cfr_30_pts_within_1us']=len(ts)==540 and all(abs(t-i/30)<=1.01e-6 for i,t in enumerate(ts))
r['duration_18_and_synced']=abs(float(v['duration'])-18)<.001 and abs(float(au['duration'])-18)<.001 and min(float(v['start_time']),float(au['start_time']))>=-.001
r['full_decode']=True # fail loudly if decoding returns an error
run(['ffmpeg','-hide_banner','-v','error','-xerror','-i',t,'-map','0:v','-map','0:a','-f','null','-'])
a.output.write_text(json.dumps(r,indent=2))
print(json.dumps(r,indent=2))
assert r['duration_18_and_synced'] and r['cfr_30_pts_within_1us'] and r['mp4_seekable_faststart']
