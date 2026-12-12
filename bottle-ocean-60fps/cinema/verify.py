import subprocess as sp,sys,json,pathlib,hashlib,io
from PIL import Image,ImageDraw
import numpy as np
p=pathlib.Path(sys.argv[1])
def run(*cmd):return sp.check_output(cmd)
meta=json.loads(run('ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)))
v=next(s for s in meta['streams'] if s['codec_type']=='video')
a=next(s for s in meta['streams'] if s['codec_type']=='audio')
print({k:v[k] for k in ['codec_name','width','height','pix_fmt','color_space','color_transfer','color_primaries','r_frame_rate','avg_frame_rate','duration','nb_frames']})
print({k:a[k] for k in ['codec_name','sample_rate','channels','duration']})
assert v['r_frame_rate']==v['avg_frame_rate']=='60/1' and v['nb_frames']=='3600'
assert v['width']==1920 and v['height']==1080 and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert float(v['duration'])==60 and abs(float(a['duration'])-60)<.01
assert a['channels']==2 and a['codec_name']=='aac'
print('Bytes',p.stat().st_size,'sha256',hashlib.sha256(p.read_bytes()).hexdigest())
pts=list(map(float,run('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(p)).decode().strip().splitlines()))
assert len(pts)==3600 and np.max(np.abs(np.sort(pts)-np.arange(3600)/60))<1.1e-5
print('all PTS on 1/60 s boundaries')
d=sp.Popen(['ffmpeg','-v','error','-xerror','-i',str(p),'-map','0:v:0','-vf','scale=384:216:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
n=0;previous=None;digests=set();delta=[];means=[];timeline=[0,3.1,5.3,10,13.2,19,22.9,25.6,28.2,30.9,34,35.25,37,40.2,42.4,46.8,49.8,53,58,59.983]
frames={int(round(t*60)):i for i,t in enumerate(timeline)}
sheet=Image.new('RGB',(4*384,len(frames)//4*238),'#101728');pen=ImageDraw.Draw(sheet)
while True:
 b=d.stdout.read(384*216*3)
 if not b:break
 assert len(b)==384*216*3, (len(b),n)
 arr=np.frombuffer(b,dtype=np.uint8).reshape(216,384,3)
 means.append(float(arr.mean()))
 digests.add(hashlib.blake2b(b,digest_size=12).digest())
 if previous is not None:delta.append(float(np.mean(np.abs(arr[::4,::4,:].astype(np.int16)-previous[::4,::4,:]))))
 previous=arr
 if n in frames:
  i=frames[n];x,y=(i%4)*384,(i//4)*238
  sheet.paste(Image.fromarray(arr),(x,y));pen.text((x+6,y+217),f'{n/60:05.2f}s',fill='#f2dfa6')
 n+=1
assert d.wait()==0
print('Decoded',n,'frames,',len(digests),'unique. Subsampled mean interframe deltas: min, p10, median, max',np.percentile(delta,[0,10,50,100]))
print('Mean luma range',min(means),max(means))
assert len(digests)==n==3600
sheet.save('verified-contact.jpg',quality=94,subsampling=0)
audio=np.frombuffer(run('ffmpeg','-loglevel','error','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'),np.float32).reshape(-1,2)
print('Audio duration samples',audio.shape,'peak dB',20*np.log10(np.max(abs(audio))),'rms',20*np.log10(np.sqrt(np.mean(audio**2))))
assert audio.shape[0]>=48000*60 and .1<np.max(abs(audio))<1
open('verify.json','w').write(json.dumps(meta,indent=2))
