"""Read lossless frames in numerical order, preserve 60 unique times per second.
Start after render.py or while the sequence is being generated. The command
waits for arriving frames. No real-time capture, repeated frames or interpolation.
"""
from pathlib import Path
import hashlib,os,sys,time,subprocess
p=Path(__file__).resolve().parent
os.chdir(p)
def run():
    if os.name=='nt':
        import ctypes
        k=ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
    file=p/'picture.mov'
    if file.exists():
        raise FileExistsError(file)
    ff=['ffmpeg','-v','error','-xerror','-nostdin','-f','image2pipe','-framerate','60','-threads','2','-vcodec','png','-i','pipe:0',
      '-an','-vf','scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p,fade=t=out:st=49.16:d=1.18',
      '-filter_threads','2','-c:v','libx264','-preset','fast','-crf','15','-threads','5','-profile:v','high','-level:v','4.2',
      '-x264-params','aq-mode=3:aq-strength=0.83:keyint=120:min-keyint=15:scenecut=40',
      '-maxrate','48M','-bufsize','60M','-pix_fmt','yuv420p','-color_range','tv',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','60000',
      '-fps_mode','passthrough','-map_metadata','-1','-n',str(file)]
    proc=subprocess.Popen(ff,stdin=subprocess.PIPE)
    seen=set();t0=time.perf_counter()
    try:
        for i in range(3000):
            f=p/'frames'/f'f{i:04d}.png';t=time.perf_counter()
            while not f.exists():
                if proc.poll() is not None:raise RuntimeError('process failed')
                if time.perf_counter()-t>190:raise TimeoutError(f)
                time.sleep(.19)
            frame=f.read_bytes()
            h=hashlib.blake2b(frame,digest_size=15).digest()
            if h in seen:raise RuntimeError('duplicate source '+str(i))
            if frame[:4]!=b'\x89PNG' or frame[-8:]!=b'IEND\xaeB`\x82':raise RuntimeError('truncated source '+str(i))
            seen.add(h);proc.stdin.write(frame)
            if i%125==0 or i==2999:print('encoded',i,'elapsed',round(time.perf_counter()-t0,1),flush=True)
    finally:
        proc.stdin.close()
        code=proc.wait()
    if code:raise RuntimeError('encode error '+str(code))
    print('picture',len(seen),file.stat().st_size,flush=True)
if __name__=='__main__':run()
