"""Mux and verify the native frame count and exact audio edit of this film.
Usage: python finish.py [--check]. Requires ffmpeg / ffprobe on PATH.
"""
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import correlate,correlation_lags
import os, subprocess, json,sys,hashlib
p=Path(__file__).resolve().parent
os.chdir(p)
name='逐潮号_噬轨深渊_1080p60.mp4'
def inspect():
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',name],encoding='utf-8'))
    v,a=meta['streams']
    print('metadata', v['codec_name'],v['profile'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'],v['nb_frames'],v['duration'],a['codec_name'],a['sample_rate'],a['channels'],a['duration'],flush=True)
    assert v['codec_name']=='h264' and (v['width'],v['height'])==(1920,1080)
    assert v['nb_frames']=='3000' and float(v['duration'])==50 and v['pix_fmt']=='yuv420p'
    assert v['r_frame_rate']==v['avg_frame_rate']=='60/1'
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000' and float(a['duration'])==50
    assert float(a['start_time'])==float(v['start_time'])==0.
    proc=subprocess.run(['ffmpeg','-nostdin','-xerror','-v','info','-threads','4','-i',name,'-an',
       '-vf','blackdetect=d=0.01:pix_th=0.065:pic_th=0.98','-fps_mode','passthrough',
       '-c:v','rawvideo','-threads','2','-f','framehash','-hash','sha256','-'],capture_output=True,check=True)
    rows=[r.split(',') for r in proc.stdout.decode().splitlines() if r.strip() and not r.startswith('#')]
    hashes=set(row[-1] for row in rows)
    dark=[r for r in proc.stderr.decode(errors='replace').splitlines() if 'black_start:' in r]
    print('Decoded video:',len(rows),'unique',len(hashes),'black',dark,flush=True)
    assert all(int(r[2])==i and int(r[3])==1 for i,r in enumerate(rows)) and len(hashes)==len(rows)==3000 and not dark
    src,sr=sf.read('undertow.wav',dtype='float32')
    data=subprocess.check_output(['ffmpeg','-nostdin','-xerror','-v','error','-i',name,'-vn','-f','f32le','-'])
    audio=np.frombuffer(data,dtype='<f4').reshape(-1,2)[:sr*50]
    assert audio.shape==src.shape==(2400000,2) and np.max(np.abs(audio))<1.
    for moment in (1.52,2.94,4.25,10.58,10.98,11.91,17.45,24.52,27.7,32.11,36.48,46.16):
        i=round(sr*moment);x=src[i-7200:i+14400].mean(1);y=audio[i-7200:i+14400].mean(1)
        lag=correlation_lags(x.size,y.size)[correlate(x,y).argmax()]
        r=np.corrcoef(x,y)[0,1]
        print('Sync',moment,'s:',lag,'samples, r',round(r,5),flush=True)
        assert abs(lag)<=480 and r>.91
    print('size',Path(name).stat().st_size,hashlib.sha256(Path(name).read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    if '--check' not in sys.argv:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-i','picture.mov','-i','undertow.wav',
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
        '-map_metadata','-1','-metadata','title=逐潮号 · 噬轨深渊','-metadata','comment=潮声未绝 | Undertow',
        '-movflags','+faststart','-video_track_timescale','60000','-t','50.000000',name],check=True)
    inspect()
