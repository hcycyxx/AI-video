"""Encode the image sequence and the master soundtrack without resampling the timeline."""
import subprocess as sp
import json, hashlib, struct, sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
seq=root/'frames'
movie=root/'白鲸号_门的另一边_1080p60.mp4'
if movie.exists():raise FileExistsError(movie.name)
shots=[(0,0),(360,1),(480,3),(540,4),(600,0),(1320,5),(1440,6),(1560,0)]
unique=set()
for n in range(2160):
 p=seq/('%05d.png'%n)
 code,t,view,*rest=json.loads(p.with_suffix('.json').read_text(encoding='utf-8'))
 assert code==0 and abs(60*t-n)<.00001 and view==[v for a,v in shots if a<=n][-1]
 data=p.read_bytes()
 assert data[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',data[16:24])==(1920,1080)
 h=hashlib.sha256(data).hexdigest()
 assert h not in unique,n
 unique.add(h)
print(len(unique),'unique original frames. 1920x1080; all source frame indices & cameras verified.',flush=True)
sp.run(['ffmpeg','-v','warning','-stats_period','8','-stats','-n','-threads','4','-framerate','60','-start_number','0','-i','frames/%05d.png','-i','return.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','14','-maxrate','38M','-bufsize','76M','-threads','6','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.2','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120','-c:a','aac','-b:a','320k','-af','volume=-1.9dB','-ar','48000','-ac','2','-t','36','-map_metadata','-1','-movflags','+faststart',movie.name],check=True)
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',movie.name]))['streams']
vid,aud=streams
assert vid['codec_name']=='h264' and vid['pix_fmt']=='yuv420p' and vid['r_frame_rate']=='60/1' and vid['avg_frame_rate']=='60/1' and vid['nb_frames']=='2160' and vid['width']==1920 and vid['height']==1080
assert aud['codec_name']=='aac' and aud['sample_rate']=='48000' and aud['channels']==2
assert all(abs(float(s['start_time']))<.0001 and abs(float(s['duration'])-36)<.0001 for s in streams)
print(json.dumps(dict(size=movie.stat().st_size,sha=hashlib.sha256(movie.read_bytes()).hexdigest(),frames=vid['nb_frames'],fps=vid['avg_frame_rate'],seconds=vid['duration'],audio=aud['duration'])))
