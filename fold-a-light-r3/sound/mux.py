#!/usr/bin/env python3
import argparse,json,subprocess,hashlib
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument("picture",type=Path);a.add_argument("destination",type=Path);a.add_argument("--audio",type=Path,default=Path(__file__).resolve().parent/"shared-audio.m4a");v=a.parse_args()
def cmd(args):
 r=subprocess.run(args,capture_output=True,check=True);return r.stdout.decode('utf-8','replace')
def probe(p):return json.loads(cmd(["ffprobe","-v","error","-show_streams","-of","json",str(p)]))['streams']
p=next(s for s in probe(v.picture) if s['codec_type']=='video')
assert (p['codec_name'],p['width'],p['height'],p['avg_frame_rate'],p.get('nb_frames')) == ('h264',1920,1080,'30/1','540'),p
assert abs(float(p['duration'])-18)<.001 and p["pix_fmt"]=="yuv420p",p
args=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-i',str(v.picture),'-i',str(v.audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-c','copy','-metadata:s:v:0','handler_name=Picture','-metadata:s:a:0','handler_name=Sound','-movflags','+faststart',str(v.destination)]
cmd(args); streams=probe(v.destination); video,audio=streams
assert len(streams)==2 and audio['codec_name']=='aac' and abs(float(audio['duration'])-18)<.001 and audio['sample_rate']=='48000' and audio['channels']==2,streams
cmd(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-i',str(v.destination),'-map','0:v','-map','0:a','-f','null','-'])
def audiohash(path):return cmd(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a','-c:a','copy','-f','streamhash','-hash','sha256','-']).strip()
assert audiohash(v.destination)==audiohash(v.audio)
print(json.dumps({'file':v.destination.name,'bytes':v.destination.stat().st_size,'sha256':hashlib.sha256(v.destination.read_bytes()).hexdigest(),'frame_count':video['nb_frames'],'fps':video['r_frame_rate'],'picture':video['codec_name'],'pixel_fmt':video['pix_fmt'],'audio_sha256':audiohash(v.audio),'verified_full_decode':True},indent=2))
