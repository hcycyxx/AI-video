"""Audit every video segment against the EDL and assemble, without recompression."""
import subprocess as sp, os, json, hashlib, shutil
from pathlib import Path
cuts=[0,540,930,1560,2400,2700,3000,3480,4140,4920,5295,5670,6360,6960,7440,8040,8760,9360,9960,10530,10920,11400,11880,12540,13320,13635,13950,14265,14580,15300,16080,16680,17280,17880,18540,19080,19620,19890,20175,20460,20790,21120,21510,21900,22470,23040,23370,23700,24030,24300,24630,24960,25260,25560,25860,26100,26340,26580,26820,27060,27300,27630,27870,28080,28440,28800]
master=Path('deliver/模拟世界_The_Simulation_1080p60.mp4')
def check_file(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
def run():
    entries=[]
    for f,g in zip(cuts,cuts[1:]):
        p=Path('parts/%05d.mp4'%f)
        a=check_file(p)['streams'][0]
        assert int(a['nb_frames'])==g-f and a['codec_name']=='h264'
        assert float(a['duration'])==(g-f)/60 and a['r_frame_rate']==a['avg_frame_rate']=='60/1'
        assert a['width']==1920 and a['height']==1080 and a['pix_fmt']=='yuv420p'
        entries.append("file '../%s'\nduration %.6f\n"%(p,(g-f)/60))
    assert cuts[0]==0 and cuts[-1]==480*60
    assert shutil.disk_usage('deliver').free>362e6
    conform=Path('work/list.ffconcat')
    conform.write_text('ffconcat version 1.0\n'+''.join(entries))
    staging=Path('work/conform.mp4')
    sp.run(['ffmpeg','-nostdin','-v','warning','-y','-f','concat','-safe','0','-i',str(conform),'-i','work/score.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-metadata','title=模拟世界 | THE SIMULATION','-metadata','comment=Original animated short · 60 fps · stereo','-metadata:s:a:0','title=地球上的雨 / Rain on Earth','-video_track_timescale','60000','-movflags','+faststart',str(staging)],check=True)
    details=check_file(staging)
    v,a=details['streams']
    assert int(v['nb_frames'])==28800 and v['r_frame_rate']==v['avg_frame_rate']=='60/1'
    assert v['width']==1920 and v['height']==1080 and v['pix_fmt']=='yuv420p'
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
    assert float(a['duration'])==float(v['duration'])==480.0
    assert float(v['start_time'])==float(a['start_time'])==0
    os.replace(staging,master)
    details['format']['filename']=master.name
    Path('review/metadata.json').write_text(json.dumps(details,indent=2,ensure_ascii=False))
    print(master,master.stat().st_size,hashlib.file_digest(open(master,'rb'),'sha256').hexdigest(),flush=True)
if __name__=='__main__':run()

