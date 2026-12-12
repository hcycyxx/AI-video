"""Explicit numerical YUV conversion for the clean released scene; no title patch is necessary."""
import argparse,json,subprocess
from pathlib import Path
q=argparse.ArgumentParser();q.add_argument('src',type=Path);q.add_argument('dst',type=Path);a=q.parse_args()
def meta(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(p)]))['streams'][0]
if a.dst.exists():raise SystemExit('Choose a new output filename')
m=meta(a.src);f=m['pix_fmt'];mr=m.get('color_range');mat=m.get('color_space')
if mat in ['bt470bg','smpte170m']:im='bt601'
elif mat=='bt709':im='bt709'
elif f=='yuvj420p':im='bt601'
else:raise ValueError(f'Unknown input matrix {mat}. Do not silently re-label it.')
if mr=='pc' or f=='yuvj420p':ir='full'
elif mr=='tv':ir='limited'
else:raise ValueError(f'Unknown source range {mr}.')
if im=='bt709' and ir=='limited' and f=='yuv420p' and m.get('color_transfer')=='bt709' and m.get('color_primaries')=='bt709':
 c=['-c:v','copy']
else:
 c=['-vf',f'scale=iw:ih:in_color_matrix={im}:out_color_matrix=bt709:in_range={ir}:out_range=limited,format=yuv420p','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709']
subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(a.src),'-map','0:v:0','-an','-map_metadata','-1',*c,'-movflags','+faststart',str(a.dst)],check=True)
n=meta(a.dst);assert n['pix_fmt']=='yuv420p' and n['color_space']=='bt709' and n['color_range']=='tv'
print('Color transfer',f,mat,mr,'→',n['pix_fmt'],n['color_space'],n['color_range'],n.get('nb_frames'),'frames')
