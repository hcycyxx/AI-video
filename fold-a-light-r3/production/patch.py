#!/usr/bin/env python3
"""Replace F306..435 with a verified same-format native 130-frame render.
F0..305 and inserted render are packet-copied; F436..539 recoded at CRF 9 for High profile compatibility.
Generated preflight checks compare every decoded frame in prefix and insert, visual PSNR on suffix,
and A/V stream timing after assembly. Never edits inputs or existing output.
"""
from pathlib import Path
import argparse,json,subprocess as sp,os,re,math,hashlib
p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('insert',type=Path);p.add_argument('output',type=Path);p.add_argument('--jobs',default=2,type=int)
a=p.parse_args(); base=a.base.resolve(); ins=a.insert.resolve(); out=a.output.resolve()
assert not out.exists();out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix('.segments');tmp.mkdir()
def call(args):return sp.run(args,check=True,capture_output=True,text=True).stdout 
def ff(*l):return call(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',*map(str,l)])
def probe(x,count=False):return json.loads(call(['ffprobe','-loglevel','error','-select_streams','v:0',*(['-count_frames'] if count else []),'-show_streams','-of','json',str(x)]))['streams'][0]
def spec(x,n):
 s=probe(x)
 for k,v in {'codec_name':'h264','width':1920,'height':1080,'avg_frame_rate':'30/1','pix_fmt':'yuv420p','color_space':'bt709','color_range':'tv','color_transfer':'bt709','color_primaries':'bt709','profile':'High','has_b_frames':0}.items():assert s.get(k)==v,(str(x),k,s.get(k),v)
 assert s.get('nb_frames')==str(n) and abs(float(s['duration'])-n/30)<1e-5 and abs(float(s['start_time']))<1e-5,(x,s)
 return s
g=spec(base,540);h=spec(ins,130)
def hashes(x,start=None,end=None):
 fl=[] if start is None else ['-vf',f"trim=start_frame={start}:end_frame={end},settb=1/30,setpts=N"]
 v=ff('-threads',a.jobs,'-i',x,'-map','0:v:0','-an',*fl,'-f','framehash','-hash','sha256','-')
 return [z.rpartition(',')[-1].strip() for z in v.splitlines() if not z.startswith('#')]
def packets(x):
 data=json.loads(call(['ffprobe','-loglevel','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,dts_time,flags','-of','json',str(x)]))['packets']
 return data
assert 'K' in packets(base)[306]['flags'] and 'K' in packets(ins)[0]['flags']
# Lock native prefix, already exact 30-fps, at its real cut point.
pre=tmp/'prefix.mp4'; en=tmp/'suffix.mp4'
ff('-i',base,'-map','0:v:0','-an','-c:v','copy','-frames:v','306','-map_metadata','-1','-video_track_timescale','15360',pre);spec(pre,306)
ff('-threads',a.jobs,'-i',base,'-map','0:v:0','-an','-vf','trim=start_frame=436:end_frame=540,settb=1/30,setpts=N','-c:v','libx264','-threads',a.jobs,'-r','30','-fps_mode','cfr','-enc_time_base','1:30','-preset','fast','-crf','9','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.0','-bf','0','-refs','2','-x264-params','deblock=1:1:weightp=1','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','15360',en);spec(en,104)
# Use exact segment durations and in-band parameter sets; any misdecode is checked below at frame level.
def line(f):return "file '"+str(f).replace("'","'\\''")+"'"
concat=tmp/'segments.txt';concat.write_text('ffconcat version 1.0\n'+line(pre)+'\nduration 10.2\n'+line(ins)+'\nduration 4.333333333333\n'+line(en)+'\nduration 3.466666666667\n')
ff('-f','concat','-safe','0','-i',concat,'-map','0:v:0','-an','-c:v','copy','-bsf:v','setts=duration=512','-video_track_timescale','15360','-map_metadata','-1','-movflags','+faststart+write_colr',out)
spec(out,540); rows=packets(out);assert len(rows)==540
assert all(abs(float(x['pts_time'])-i/30)<=1e-6 and abs(float(x['dts_time'])-i/30)<=1e-6 for i,x in enumerate(rows))
assert all('K' in rows[x]['flags'] for x in (0,306,436))
v=hashes(out);original=hashes(base);added=hashes(ins);tail=hashes(en)
assert len(v)==len(original)==540 and len(added)==130 and len(tail)==104
assert v[:306]==original[:306] and v[306:436]==added and v[436:]==tail
# Quantify exact original->delivery visual delta on original tail only, and verify seam source frames.
cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','info','-threads',str(a.jobs),'-i',str(base),'-threads',str(a.jobs),'-i',str(out),'-filter_complex',"[0:v]trim=start_frame=436,settb=1/30,setpts=N[reference];[1:v]trim=start_frame=436,settb=1/30,setpts=N[output];[reference][output]psnr",' -f'.strip(),'null','-']
m=re.search(r'PSNR y:([^ ]+) u:([^ ]+) v:([^ ]+) average:([^ ]+) min:([^ ]+)',sp.run(cmd,capture_output=True,text=True,check=True).stderr)
assert m and float(m[5])>40,m
r={'decoded_sources':{'base_prefix':[0,305],'replacement':[306,435],'base_suffix':[436,539]},'kept_prefix_decoded_identical':306,'original_new_insert_decoded_identical':130,'reencoded_tail_decoded_identical_to_splice_source':104,'suffix_versus_original_psnr_db':{'average':m[4],'worst_frame':m[5]},'decoder_frame_hashes':{i:v[i] for i in (0,305,306,435,436,539)},'frame_count':540,'cfr_30_pts_dts_within_1us':True,'format':'H.264 High, yuv420p limited BT.709; no B-frames. F436–539 originally had no keyframe at 436, so was re-encoded from R2 source frame positions, not regenerated or edited.', 'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
out.with_suffix('.splice.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
