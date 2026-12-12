import os,subprocess as sp, sys,json,time,shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
assert os.path.isdir('work') and os.path.isdir('parts')
os.environ['OPENBLAS_NUM_THREADS']='1'
def segment(pair):
    a,b=pair
    name='%05d'%a
    dest=Path(f'parts/{name}.mp4')
    tmp=Path(f'parts/{name}.stage.mp4')
    if dest.exists():return
    assert shutil.disk_usage('.').free>55e6
    with open(f'work/{name}.log','w') as log:
        t0=time.monotonic()
        prog=sp.Popen(['work/film',str(a),str(b)],stdout=sp.PIPE,stderr=log)
        enc=sp.Popen(('ffmpeg -y -nostdin -loglevel error -f rawvideo -pix_fmt rgb24 -video_size 1920x1080 -framerate 60 -i pipe:0 -an -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -threads 2 -c:v libx264 -profile:v high -level:v 4.2 -preset veryfast -crf 17.7 -maxrate 5850k -bufsize 7800k -g 120 -video_track_timescale 60000 -color_trc bt709 -colorspace bt709 -color_primaries bt709 -movflags +faststart').split()+[str(tmp)],stdin=prog.stdout,stderr=log)
        prog.stdout.close();status=enc.wait();ret=prog.wait()
        assert status==ret==0,(a,b,status,ret)
        s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(tmp)]))['streams'][0]
        assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p' and s['width']==1920 and s['height']==1080 and s['avg_frame_rate']=='60/1' and int(s['nb_frames'])==b-a
        tmp.rename(dest)
        print(f'{a}–{b-1} : {b-a} frames, {dest.stat().st_size/1e6:.2f} MB, {(b-a)/(time.monotonic()-t0):.2f} fps',flush=True)
if __name__=='__main__':
    ranges=[tuple(map(int,j.split(':'))) for j in sys.argv[1:]]
    with ThreadPoolExecutor(max_workers=int(os.environ.get('P','3'))) as pool:
        list(pool.map(segment,ranges))
