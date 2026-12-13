#!/usr/bin/env python3
"""Validation of the complete HD image stream, 48k audio, timestamps & cue points."""
from render import *
import re,math,struct,wave
import numpy as np
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
def check_headers():
    v=probe(V);a=probe(W)
    s={k['codec_type']:k for k in v['streams']}
    vid,au,mus=s['video'],s['audio'],a['streams'][0]
    assert vid['width']==1920 and vid['height']==1080 and vid['pix_fmt']=='yuv420p' and vid['codec_name']=='h264'
    assert vid['r_frame_rate']==vid['avg_frame_rate']=='60/1' and int(vid['nb_frames'])==7200
    assert float(v['format']['duration'])==float(vid['duration'])==float(au['duration'])==float(mus['duration'])==120
    assert float(vid['start_time'])==float(au['start_time'])==0
    assert au['sample_rate']==mus['sample_rate']=='48000' and au['channels']==mus['channels']==2
    assert au['codec_name']=='aac' and mus['codec_name']=='pcm_s24le'
    n=[(float(e.split()[1]),e.split()[0]) for e in Path('build/score.txt').read_text().splitlines()]
    c={t:{'frame':t*60,'sample':int(t*48000),'event_count':sum(abs(s-t)<.005 for s,k in n)} for t in [32,80,96]}
    assert all(any(t==s and k=='bloom' for s,k in n) for t in c)
    return dict(size=V.stat().st_size,width=vid['width'],height=vid['height'],fps=vid['avg_frame_rate'],frames=int(vid['nb_frames']),duration=120.0,codec=vid['codec_name'],pixel_type=vid['pix_fmt'],color=vid['color_space'],audio='AAC, 48 kHz, stereo',master='PCM 24-bit, 48 kHz, stereo',wav_size=W.stat().st_size,video_sha256=digest(V),master_sha256=digest(W),score_events=len(n),story_cues=c)
def loudness(p):
    r=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-v','info','-xerror','-i',p,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stdout=sp.DEVNULL,stderr=sp.PIPE,check=True).stderr.decode(errors='replace').split('Summary:')[-1]
    return {k:float(re.search(rx,r)[1]) for k,rx in [('LUFS',r'I:\s*([-\d.]+) LUFS'),('LRA_LU',r'LRA:\s*([-\d.]+) LU'),('true_peak_dBTP',r'Peak:\s*([-\d.]+) dBFS')]}
def decode_audio(p):
    return sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(p),'-vn','-ar','48000','-ac','2','-f','f32le','-'],stdout=sp.PIPE)
def audiocheck():
    A=decode_audio(W);B=decode_audio(V)
    cues={};rms=[];corr=[];peaks=[]
    def db(x):return round(float(20*math.log10(max(x,1e-12))),2)
    def read(p):
        b=p.stdout.read(2*4*48000)
        assert len(b)==2*4*48000
        m=np.frombuffer(b,dtype='<f4').reshape(-1,2)
        assert np.isfinite(m).all()
        return m
    for i in range(120):
        a=read(A);b=read(B)
        rm=np.mean(b*b)**.5;rms.append(db(rm));peaks.append(db(np.abs(b).max()))
        corr.append(float(np.mean(a*b)/max(1.e-14,np.mean(a*a)**.5*rm)))
        if i in (0,16,32,56,80,96,112,116):
            x=a.mean(axis=1);y=b.mean(axis=1)
            q=np.fft.irfft(np.fft.rfft(y,131072)*np.conj(np.fft.rfft(x,131072)))
            lag=int(q.argmax());lag-=131072 if lag>65536 else 0
            cues[i]={'wav_to_aac_lag_samples':lag,'correlation':round(corr[-1],6)}
        if i==119:tail=db(np.abs(b[-480:]).max())
    for d in [A,B]:
        assert not d.stdout.read(1),'extra decoded audio beyond expected end'
        assert d.wait()==0
    return dict(samples_per_channel=5760000,cue_alignment=cues,peak_dBFS=max(peaks),last_10ms_peak_dBFS=tail,quietest_second_rms_dBFS=min(rms),loudest_second_rms_dBFS=max(rms),minimum_1second_WAV_AAC_correlation=round(min(corr),6),master=loudness(W),movie=loudness(V))
def vision():
    # showinfo runs before scaling: checksum on each full YUV frame. Only the
    # luma/transition measure is performed on a reduced analysis thumbnail.
    W0,H0=192,108;old=None;n=0;means=[];changes=[];dark=[];dims=[];doubles=[]
    cuts=[0,4,8,12,16,24,30,32,40,44,48,56,64,72,80,88,96,104,112,116,120]
    with open('build/check.frames.txt','wb') as log:
        cmd=['ffmpeg','-nostdin','-v','info','-nostats','-xerror','-threads','2','-filter_threads','1','-i',str(V),'-an','-vf',f'showinfo,scale={W0}:{H0}:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
        p=sp.Popen(cmd,stderr=log,stdout=sp.PIPE)
        while True:
            b=p.stdout.read(W0*H0)
            if not b:break
            assert len(b)==W0*H0
            pix=np.frombuffer(b,dtype='uint8').astype('int16')
            mu=float(np.mean(pix));means.append(mu)
            if mu<7 and pix.max()<24:dark.append(n)
            if mu<13:dims.append(n)
            if old is not None:
                d=float(np.mean(np.abs(pix-old)));changes.append((round(d,3),n))
                if d==0:doubles.append(n)
            old=pix;n+=1
            if n%1440==0:print('checked',n,flush=True)
        assert p.wait()==0 and n==7200,n
    raw=Path('build/check.frames.txt').read_text(errors='replace')
    assert not re.search('error while decoding|corrupt decoded|invalid data found',raw,re.I)
    h=re.findall(r'n:\s*(\d+)\s+pts:\s*(-?\d+).*?\bchecksum:([0-9A-Fa-f]+)',raw)
    assert len(h)==7200,len(h)
    base=int(h[1][1])-int(h[0][1]);assert int(h[0][1])==0
    assert all(int(x[0])==i and int(x[1])==base*i for i,x in enumerate(h))
    dup=[i for i in range(1,len(h)) if h[i][2]==h[i-1][2]]
    away=[(m,f) for m,f in changes if min(abs(f-60*k) for k in cuts)>21]
    near=[(m,f) for m,f in changes if min(abs(f-60*k) for k in cuts)<=21]
    joins=[(i,changes[i-1][0]) for i in range(240,7200,240) if i//60 not in cuts]
    return dict(full_decode_ok=True,decoded_native_frames=n,continuous_pts=True,frame_step=base,adjacent_duplicate_checksums=dup,near_black_frames=dark,minimum_luma=round(min(means),2),maximum_luma=round(max(means),2),top10_frame_changes_away_from_edits=sorted(away,reverse=True)[:10],top_frame_changes_near_edits=sorted(near,reverse=True)[:6],continuous_segment_boundaries=joins,cue_luma={k:[round(means[k*60+i],2) for i in [-24,0,24]] for k in [32,80,96]},quiet_section=round(means[int(79.22*60)],2))
if __name__=='__main__':
    if '--wav' in sys.argv:
        print('WAV',loudness(W));sys.exit()
    a=check_headers();print(a,flush=True)
    a['sound_check']=audiocheck();print(a['sound_check'],flush=True)
    a['image_check']=vision();print(a['image_check'],flush=True)
    Path('验收.json').write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf8')
