#!/usr/bin/env python3
"""FoldLight: delivery loudness trim / bounded lookahead peak envelope. Offline, deterministic, common A/B master."""
from pathlib import Path
from scipy.io import wavfile
from scipy import ndimage,signal
import numpy as np
import hashlib,json, subprocess,re
P=Path(__file__).resolve().parent
def meta(w):
    a=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(w),'-af','loudnorm=I=-16:TP=-1.8:LRA=12:print_format=json','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True).stderr
    return json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',a,re.S)[-1])
def write(path,x):wavfile.write(path,48000,np.int16(np.clip(np.round(x*32768),-32768,32767)))
files=['01-paper','02-light','03-air']
src=[wavfile.read(P/(l+'.wav'))[1].astype(float)/32768 for l in files]
mix=sum(src);tdb=-16.4
p=P/'FoldLight-mix.wav'; pref=meta(p); gd=10**((tdb-float(pref['input_i']))/20)
amp=np.abs(mix).max(axis=1); lookahead=ndimage.maximum_filter1d(amp,size=1081,mode='nearest')
g=np.minimum(gd, 10**(-2.45/20)/np.maximum(lookahead,1e-9)); g=ndimage.uniform_filter1d(g,size=481,mode='nearest')
write(P/'FoldLight-final.wav',mix*g[:,None])
for v,n in zip(src,files):write(P/(n+'-final.wav'),v*g[:,None])
m=meta(P/'FoldLight-final.wav'); print(json.dumps(m,indent=2))
# This check is made on the exported final mix, not only its PCM.
xs=wavfile.read(P/'FoldLight-final.wav')[1].astype(float)/32768
events=[round(20*np.log10(max(1e-9,np.max(np.abs(xs[48000*i:48000*(i+1)])))),2) for i in range(18)]
print('peak by second:',events)
s=sum(wavfile.read(P/(n+'-final.wav'))[1].astype('int32') for n in files)
print('max stem-sum vs master in PCM16 counts:',np.max(np.abs(s-np.round(xs*32768))))
