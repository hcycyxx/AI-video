#!/usr/bin/env python3
"""FoldLight. Deterministic original procedural foley/score; no recordings, presets, or fetched assets."""
from pathlib import Path
import argparse, json, hashlib, subprocess, re
import numpy as np
from scipy import signal
from scipy.io import wavfile
P=Path(__file__).resolve().parent
R=48000; FPS=30; FRAMES=540; N=R*18
rng=np.random.default_rng(22767)
def sine(f,t):return np.sin(2*np.pi*f*t)
def bp(a,l,h):return signal.sosfilt(signal.butter(3,[l,h],fs=R,btype='bandpass',output='sos'),a)
def lp(a,h):return signal.sosfilt(signal.butter(2,h,fs=R,btype='low',output='sos'),a)
def hp(a,l):return signal.sosfilt(signal.butter(2,l,fs=R,btype='high',output='sos'),a)
def unit(x):return x/max(1e-9,np.sqrt(np.mean(x*x)))
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def pan(b,x,s,p):
    i=round(s*R); x=x[:min(max(0,N-i),len(x))]
    b[i:i+len(x),0]+=x*np.cos((p+1)*np.pi/4); b[i:i+len(x),1]+=x*np.sin((p+1)*np.pi/4)
def time(d):return np.arange(int(d*R))/R
def room(v,amt=1):
    z=v.copy()
    for s,g in [(.009,.067),(.0173,.045),(.026,.034),(.0443,.023),(.079,.018),(.122,.009)]:
        k=int(s*R);z[k:,:]+=lp(v[:-k,::-1].T,5120).T*g*amt
    return z
def particle(d=.045,scale=1):
    t=time(d); env=smooth(t/.00039)*np.exp(-t/(.008*scale))
    excit=.49*unit(bp(rng.normal(0,1,len(t)),1550,8800))
    for f,w,dec in [(610,.28,.016),(1250,.15,.010),(3170,.11,.006)]:excit+=sine(f*rng.uniform(.9,1.11),t)*np.exp(-t/dec)*w
    return excit*env*smooth((d-t)/.004)
def flex(dst,s,d,a,p): # clustered fiber slips under a longer bent sheet, not a constant noise rush
    t=time(d); shape=(np.sin(np.pi*np.minimum(1,t/d))**1.25)*(0.32+.68*np.sin((1.2*t/d+.08)*np.pi)**2)
    dist=rng.normal(0,1,len(t)); grain=unit(bp(dist,590,1780))*.45+unit(bp(dist,2460,5830))*.35+unit(bp(dist,150,540))*.17
    knots=max(5,int(d*16)); mod=np.interp(t, np.linspace(0,d,knots), rng.uniform(.25,1.15,knots))
    pan(dst,grain*shape*mod*a*.33,s,p)
    for center in rng.uniform(.05,.97,int(22*d)+2):
        for j in range(rng.integers(2,5)):
            loc=np.clip(center+rng.normal(0,.010),.002,.995); qty=(np.sin(loc*np.pi)**1.18)*a*rng.uniform(.15,.93)
            pan(dst,particle(scale=rng.uniform(.75,1.4))*qty,s+d*loc,p+rng.uniform(-.035,.035))
def glow(dst,s,f,d,amp,panval,attack,decay):
    t=time(d); env=(1-np.exp(-t/attack))*np.exp(-t/decay)*smooth((d-t)/min(.75,.25*d))
    phase=2*np.pi*f*t + .004*np.sin(2*np.pi*.73*t)
    # Loosely related overtones, warm resonant paper body rather than a recognizable melody.
    y=np.sin(phase)+.22*np.sin(phase*2.003+.41)+.12*np.sin(phase*3.011+.22)*np.exp(-t/1.75)+.067*np.sin(phase*4.108-.13)*np.exp(-t/.48)
    pan(dst,y*amp*env,s,panval)
def make():
    G=[np.zeros((N,2),dtype='float64') for _ in range(3)]
    paper,light,air=G
    # The quiet studio has diffuse high and low bands. No synthetic mains, buzz, whoosh/riser library, speech or stock.
    t=time(18); floor=smooth(t/.16)*smooth((18-t)/.65)
    mono=unit(bp(rng.normal(0,1,N),92,510)); mix=unit(bp(rng.normal(0,1,N),390,1510))
    ed=.72-.20*smooth((t-13)/3)
    pan(air,(mono*.0064+mix*.0019)*floor*ed,0,-.1)
    for c,p in [(.0018,-.76),(.00175,.74)]:pan(air,unit(bp(rng.normal(0,1,N),330,1480))*floor*ed*c,0,p)
    flex(paper,.20,.94,.21,-.22); flex(paper,1.31,.30,.11,-.08)
    flex(paper,2.47,1.41,.24,-.18); flex(paper,4.06,.53,.095,.04);flex(paper,5.15,.45,.12,.13)
    # Mechanical detent: cellulose tick with short body. First sample of sound is frame 180.
    tt=time(.105); click=(.12*sine(484,tt)*np.exp(-tt/.018)+.105*sine(1197,tt)*np.exp(-tt/.011)+.22*particle(.105,.81))*smooth(tt/.00025)*smooth((.105-tt)/.009)
    pan(light,click,6.0,.12)
    for s,f,d,a,p,attack,dc in [(6.02,174.614,6.6,.125,-.17,.19,3.0),(6.47,261.90,5.6,.079,.11,.34,2.8),(7.22,349.23,5.5,.064,.26,.56,2.4),(8.35,436.54,5.2,.037,.09,.67,1.8)]:
        glow(light,s,f,d,a,p,attack,dc)
    # Barely audible paper relaxation follows the moving band of light across the folds.
    for s,d,a,p in [(6.23,.29,.056,-.14),(6.81,.34,.045,.00),(7.49,.45,.039,.20),(8.41,.31,.029,.28),(9.57,.25,.022,.30)]:flex(paper,s,d,a,p)
    glow(air,9.93,130.813,7.3,.065,.10,.51,3.75)
    glow(air,10.20,196.0,6.6,.071,-.19,.20,3.25)
    glow(air,10.32,261.626,6.4,.039,.32,.41,2.95)
    # Chamber resonance tucked under the hero reveal; no title stinger.
    for j,v in enumerate(G):
        G[j]=hp(room(v,.75 if j<2 else .30).T,50).T
    total=sum(G)
    def export(path,y):wavfile.write(path,R,np.int16(np.clip(y,-.9999,.9999)*32767))
    export(P/'rough-analysis.wav',total)
    s=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',str(P/'rough-analysis.wav'),'-af','loudnorm=I=-18:TP=-2:LRA=12:print_format=json','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True).stderr
    met=json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',s,re.S)[-1])
    gain_db=min(-18.5-float(met['input_i']),-2.2-float(met['input_tp']))
    g=10**(gain_db/20); total*=g
    for label,v in zip(['01-paper','02-light','03-air'],G): export(P/(label+'.wav'),v*g)
    export(P/'FoldLight-mix.wav',total)
    print(json.dumps({'seconds':N/R,'sample_rate':R,'audio_gain_dB':gain_db,'rough':met,'source_components':['paper','inner light','air and acoustic tail'],'master_sha256':hashlib.sha256((P/'FoldLight-mix.wav').read_bytes()).hexdigest()},indent=2))
if __name__=='__main__':make()
