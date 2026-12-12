"""Fill explicit SDR colorimetry in both H.264 VUI and MP4, never as substitute for numerical conversion."""
import json,subprocess as sp, pathlib,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]);dst=Path(sys.argv[2])
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
def streamhash(p,kind):
 args=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-i',str(p),'-map',f'0:{kind}']
 if kind=='v':args+=['-an','-pix_fmt','yuv420p','-threads','1','-c:v','rawvideo']
 else:args+=['-vn','-c:a','copy']
 return sp.check_output(args+['-f','streamhash','-hash','sha256','-']).decode().strip()
m=probe(src)
assert m.get('color_space')=='bt709' and m.get('color_range')=='tv' and m['pix_fmt']=='yuv420p','Numeric color conversion and range must already be verified'
sp.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(src),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-c','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart+write_colr',str(dst)],check=True)
n=probe(dst)
assert n.get('color_transfer')==n.get('color_primaries')==n.get('color_space')=='bt709' and n['color_range']=='tv',n
res={'picture_sha256':streamhash(src,'v'),'sound_sha256':streamhash(src,'a'),'master_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'VUI':[n['color_space'],n['color_primaries'],n['color_transfer'],n['color_range']]}
assert res['picture_sha256']==streamhash(dst,'v') and res['sound_sha256']==streamhash(dst,'a')
dst.with_suffix('.colorcheck.json').write_text(json.dumps(res,indent=2));print(dst,res)
