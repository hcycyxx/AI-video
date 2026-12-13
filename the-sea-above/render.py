#!/usr/bin/env python3
"""倒悬海 / THE SEA ABOVE. Rebuild original score, offline sound & frames; resume validated parts."""
from pathlib import Path
import argparse,hashlib,sys,os,json,time,subprocess as sp,concurrent.futures as futures
os.chdir(Path(__file__).resolve().parent)
for d in ['build','parts','tmp','dist','frames']: Path(d).mkdir(exist_ok=True)
os.environ['TMPDIR']=str(Path('tmp').resolve())
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
D=Path('dist'); W=D/'倒悬海_原创母带_48k24.wav'; V=D/'倒悬海_原创音乐短片_1080p60.mp4'
fps=60; total=120*fps; step=240
def run(*args): sp.run([str(a) for a in args],check=True)
def compile_all():
    run(sys.executable,'score/write.py')
    base=['g++','-O3','-std=c++17','-ffast-math','-march=native','-Wno-narrowing','--param','ggc-min-expand=10','--param','ggc-min-heapsize=8192']
    run(*base,'src/parallel.cpp','-o','build/film','-l:libcairo.so.2')
    run(*base,'src/sound.cpp','-o','build/sound')
    Path('build/cloud.atlas').unlink(missing_ok=True)
def audio():
    with open('build/score.txt','rb') as src,open('build/mix.f32','wb') as dst:
        sp.run(['build/sound'],stdin=src,stdout=dst,check=True)
    run('ffmpeg','-nostdin','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','build/mix.f32','-af','highpass=f=16,volume=-1.8dB','-c:a','pcm_s24le','-metadata','title=倒悬海',W)
def part(i):return Path('parts')/f'p{i//step:02d}.mp4'
def valid(p):
    if not p.is_file():return False
    try:
        st=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',p]))['streams'][0]
        return int(st['nb_frames'])==step and float(st['duration'])==step/fps and st['r_frame_rate']=='60/1' and st['width']==1920 and st['height']==1080 and st['pix_fmt']=='yuv420p'
    except Exception:return False
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def segment(i):
    p=part(i); s=p.with_suffix('.recipe'); temp=p.with_suffix('.part.mp4')
    if valid(p) and s.exists() and s.read_text()==recipe+' '+digest(p):
        print('reuse',p,flush=True);return
    begin=time.monotonic()
    with sp.Popen(['build/film',str(i),str(i+step)],stdout=sp.PIPE) as engine:
        status=sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-video_size','1920x1080','-framerate','60','-i','pipe:0','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-an','-c:v','libx264','-threads','1','-filter_threads','1','-preset','veryfast','-tune','zerolatency','-x264-params','bframes=0:rc-lookahead=0:keyint=120:min-keyint=12:scenecut=35','-crf','15.5','-video_track_timescale','60000','-frames:v',str(step),temp],stdin=engine.stdout)
        engine.stdout.close()
        if engine.wait()!=0 or status.returncode!=0 or not valid(temp):raise RuntimeError(f"{p} encoder={status.returncode} renderer={engine.returncode}")
    temp.replace(p)
    s.write_text(recipe+' '+digest(p))
    print(f'rendered {p} {p.stat().st_size:,}B {time.monotonic()-begin:.2f}s',flush=True)
def join():
    film=Path('build/join.ffconcat')
    film.write_text("ffconcat version 1.0\n"+''.join(f"file '../{part(i)}'\n" for i in range(0,total,step)))
    p=V.with_suffix('.partial.mp4')
    run('ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',film,'-i',W,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title=倒悬海',p)
    p.replace(V)
    print(V,V.stat().st_size,digest(V),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--jobs',type=int,default=1);ap.add_argument('--render-only',action='store_true',help='use existing binary and master WAV')
    ap.add_argument('--audio-only',action='store_true')
    ap.add_argument('--stills',nargs='+',type=float,help='sample frames at seconds; no video encode')
    a=ap.parse_args()
    if not a.render_only:
        compile_all()
        if not a.stills:audio()
    if a.audio_only:sys.exit()
    if a.stills:run('build/film','stills',*a.stills);sys.exit()
    if not Path('build/cloud.atlas').is_file():run('build/film')
    recipe=hashlib.sha256(''.join(digest(p) for p in [Path('build/score.txt'),Path('src/film.cpp'),Path('src/parallel.cpp'),*sorted(Path('src').glob('*.hpp')),Path('render.py')]).encode()).hexdigest()
    def attempt(i):
        try:segment(i);return True
        except RuntimeError as e:
            print(e,flush=True);return False
    with futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for base in range(0,total,step*a.jobs):
            chunk=range(base,min(total,base+step*a.jobs),step)
            results=list(pool.map(attempt,chunk))
            for i,ok in zip(chunk,results):
                if not ok:
                    time.sleep(2)
                    if not attempt(i):
                        time.sleep(2)
                        segment(i)
    join()
    run(sys.executable,'finish.py')
