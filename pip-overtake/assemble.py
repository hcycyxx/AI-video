"""Reassemble verified 120-frame reels losslessly at video level, encode the 48 kHz soundtrack."""
from pathlib import Path
import subprocess as sp,json,os,wave
root=Path(os.getenv('WORK','work')).resolve()
name='PIP_OVERTAKE_60s_1080p60.mp4'
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,start_time,duration,channels,sample_rate:format=size,duration','-of','json',str(f)]))
if __name__=='__main__':
 files=[root/('reel-%02d.mp4'%i) for i in range(30)]
 for f in files:
  v=probe(f)['streams'][0]
  assert (int(v['nb_frames']),v['width'],v['height'],v['avg_frame_rate'],float(v['duration']))==(120,1920,1080,'60/1',2.),f.name
 wav=root/'overtake.wav'
 with wave.open(str(wav),'rb') as a:assert (a.getframerate(),a.getnchannels(),a.getnframes())==(48000,2,2880000)
 txt=root/'reels.txt';txt.write_text("".join("file '%s'\nduration 2.000000\n"%f.name for f in files))
 final=root/name
 tmp=final.with_suffix('.part.mp4')
 sp.run(['ffmpeg','-v','warning','-f','concat','-safe','1','-i',str(txt),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-ac','2','-metadata','title=鹈鹕飞车手：超越时间 | PIP • OVERTAKE','-metadata','comment=Original 60 Hz animation. Music: Stars Under My Wheels.','-movflags','+faststart','-y',str(tmp)],check=True)
 q=probe(tmp)
 print('Video track: ',q['streams'][0])
 assert float(q['format']['duration'])==float(q['streams'][0]['duration'])==60.0 and q['streams'][0]['avg_frame_rate']=='60/1'
 pts=sorted(int(p) for p in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',str(tmp)]).split())
 assert pts==[256*i for i in range(3600)]
 tmp.replace(final)
 print(json.dumps(probe(final),ensure_ascii=False,indent=2))
