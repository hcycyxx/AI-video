#!/usr/bin/env python3
"""Normalize HD color/aspect metadata without touching a pixel or audio sample."""
from render import *
def add_tags(src,out):
    run('ffmpeg','-v','error','-nostdin','-y','-i',src,'-map','0','-c','copy',
      '-aspect','16:9','-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
      '-bsf:v','h264_metadata=sample_aspect_ratio=1/1:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
      '-video_track_timescale','60000','-movflags','+write_colr+faststart',out)
def tags(p):
    s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams'][0]
    print({k:s.get(k) for k in ['r_frame_rate','nb_frames','color_space','color_transfer','color_primaries','sample_aspect_ratio','display_aspect_ratio']})
    return s.get('sample_aspect_ratio')=='1:1' and s.get('display_aspect_ratio')=='16:9' and s.get('color_transfer')==s.get('color_primaries')==s.get('color_space')=='bt709'
if __name__=='__main__':
    if '--sample' in sys.argv:
        p=Path('build/metadata_test.mp4')
        add_tags(part(0),p);assert tags(p);sys.exit()
    if not tags(V):
        p=V.with_suffix('.tagged.mp4')
        add_tags(V,p)
        assert tags(p)
        p.replace(V)
