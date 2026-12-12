"""Full decode and player tests. Nothing is uploaded by this program."""
from mux import *
from collections import Counter
import itertools, re
def run():
    print('Timeline:',master,flush=True)
    vpts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',str(master)])
    pts=sorted(int(a) for a in vpts.splitlines() if a)
    assert pts==list(range(0,28800000,1000))
    test=['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','4','-i',str(master),'-filter_complex_threads','2','-filter_complex','[0:v]split=2[v0][v1];[v0]scale=96:54:flags=fast_bilinear,format=gray[mini];[v1]fps=1/20,scale=400:225,tile=4x6[grid]','-map','[mini]','-f','rawvideo','-threads','1','pipe:1','-map','[grid]','-frames:v','1','-threads','1','-q:v','2','-update','1','review/filmstrip.jpg']
    p=sp.Popen(test,stdout=sp.PIPE)
    idx=0;all_hashes=[];dark=[]
    while True:
        buf=p.stdout.read(96*54)
        if not buf:break
        assert len(buf)==96*54
        if max(buf)<8:dark.append(idx)
        all_hashes.append(hashlib.blake2s(buf,digest_size=16).digest())
        idx+=1
        if not idx%7200:print('Decoded',idx,flush=True)
    assert p.wait()==0 and idx==28800
    repeated=[(k,len(list(q))) for k,q in itertools.groupby(all_hashes)]
    print("Longest equal downscaled frame run:",max(n for _,n in repeated))
    with open('review/audio.txt','w') as f:
        sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(master),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,stderr=f)
    result=Path('review/audio.txt').read_text().split('Summary:')[-1].split('[out#')[0].strip()
    Path('review/audio.txt').write_text(result)
    info={'measured_frames':idx,'fps':60,'irregular_video_timestamps':0,'duplicate_lowres_hash_pairs':sum(n-1 for _,n in repeated),'max_identical_lowres_hash_run':max(n for _,n in repeated),'near_black_frames':dark,'decoded_audio_EBU_R128':result,'sha256':hashlib.file_digest(open(master,'rb'),'sha256').hexdigest(),'file':master.name,'bytes':master.stat().st_size}
    print(info,flush=True);Path('review/qc.json').write_text(json.dumps(info,indent=2,ensure_ascii=False))
if __name__=='__main__': run()
