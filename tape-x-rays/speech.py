from pathlib import Path
import ctypes as C, json, os, sys, wave
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from fontTools.ttLib import TTFont
from fontTools import subset
from shutil import copyfile
HERE=Path(__file__).resolve().parent; P=HERE/'public'; P.mkdir(exist_ok=True)
rows=json.loads((HERE/'phrases.json').read_text())
mode=sys.argv[1] if len(sys.argv)>1 else 'espeak'
def filepcm(p):
 with wave.open(str(p),'rb') as reader: return np.frombuffer(reader.readframes(reader.getnframes()),dtype='<i2').astype(np.float32)/32768, reader.getframerate()
def speech_enc(s): return s.replace('X','艾克斯')
if mode=='espeak':
 libpath=next((HERE/'.speech').glob('piper_tts/espeakbridge.so'))
 lib=C.CDLL(str(libpath))
 lib.espeak_Initialize.argtypes=[C.c_int,C.c_int,C.c_char_p,C.c_int]
 rate=lib.espeak_Initialize(2,0,str(libpath.parent).encode(),0x8000)
 if rate<=0: raise RuntimeError('Unable to load local eSpeak Mandarin')
 lib.espeak_SetVoiceByName.argtypes=[C.c_char_p]; assert lib.espeak_SetVoiceByName(b'cmn')==0
 lib.espeak_SetParameter.argtypes=[C.c_int,C.c_int,C.c_int]; lib.espeak_SetParameter(1,163,0);lib.espeak_SetParameter(3,43,0);lib.espeak_SetParameter(4,46,0)
 BUFS=[]
 @C.CFUNCTYPE(C.c_int,C.POINTER(C.c_short),C.c_int,C.c_void_p)
 def callback(audio,count,events):
  if count>0 and audio: BUFS.append(np.ctypeslib.as_array(audio,(count,)).copy())
  return 0
 lib.espeak_SetSynthCallback(callback)
 lib.espeak_Synth.argtypes=[C.c_char_p,C.c_size_t,C.c_uint,C.c_int,C.c_uint,C.c_uint,C.c_void_p,C.c_void_p]
 def synth(txt,i):
  BUFS.clear(); s=speech_enc(txt).encode()
  status=lib.espeak_Synth(s,len(s)+1,0,1,0,1|0x1000,None,None); lib.espeak_Synchronize()
  assert status==0 and BUFS
  return np.concatenate(BUFS).astype(np.float32)/32768,rate
elif mode=='piper':
 sys.path.insert(0,str(HERE/'.speech'))
 from piper_tts import PiperVoice,SynthesisConfig
 voice=PiperVoice.load(str(next((HERE/'voices').rglob('zh_CN-huayan-medium.onnx'))))
 def synth(txt,i):
  chunks=list(voice.synthesize(speech_enc(txt),SynthesisConfig(length_scale=1.11,noise_scale=.61,noise_w_scale=.67)))
  return np.concatenate([a.audio_float_array for a in chunks]),chunks[0].sample_rate
elif mode=='wav-files':
 def synth(txt,i): return filepcm(HERE/'voices'/('line%02d.wav'%i))
else: raise ValueError(mode)
from math import gcd,ceil
sr=48000; blocks=[]; items=[]; loc=0
def pad(t):return np.zeros(round(t*sr),dtype=np.float32)
def push(p):
 global loc; blocks.append(p);loc+=len(p)
push(pad(.17))
for i,(chapter,text) in enumerate(rows):
 x,r=synth(text,i)
 nz=np.where(np.abs(x)>.0095)[0]; assert len(nz)>0 and np.std(x)>.018
 x=x[max(0,nz[0]-r//42):min(len(x),nz[-1]+r//22)]
 g=gcd(sr,r); x=resample_poly(x,sr//g,r//g)
 x=sosfilt(butter(2,[89,7300],btype='bandpass',fs=sr,output='sos'),x).astype(np.float32)
 dur=len(x)/sr
 x*=.24/(np.percentile(np.abs(x),95)+.015)
 x=np.tanh(x*1.16)*.84
 items.append(dict(chapter=chapter,text=text,start=round(loc/sr,4),end=round((loc+len(x))/sr,4)))
 push(x);push(pad((.45 if i in (1,2,6,10,12) else .19)))
 print(i,round(dur,2),text,flush=True)
push(pad(max(2.65,45-loc/sr)))
audio=np.concatenate(blocks); dur=ceil(24*len(audio)/sr)/24
audio=np.pad(audio,(0,max(0,round(dur*sr)-len(audio))))
t=np.arange(len(audio))/sr; out=np.stack([audio.copy(),audio.copy()],axis=1)
for k,hz in enumerate([54.99,82.4,110.,138.59,164.81]):
 out+=np.sin(t*hz*2*np.pi+(k*.40))[:,None]*np.array([.006,.0068])[None,:]*(.77+.23*np.sin(t*.31+k)**2)[:,None]*np.minimum(1,t/.7)[:,None]*np.minimum(1,(dur-t)/1.1)[:,None]
for item in [items[2],items[3],items[7],items[11]]:
 tau=t-item['start'];w=np.where(tau>=0,.024*np.sin(2*np.pi*(285+90*np.clip(tau,0,.6))*tau)*np.exp(-np.clip(tau,0,6)*8),0)
 out+=w[:,None]
with wave.open(str(P/'narration.wav'),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(out,-.97,.97)*32767).astype('<i2').tobytes())
data=dict(engine=mode,duration=dur,items=items)
(P/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
if mode!='espeak' or not (HERE/'phonemes-ok').exists(): print('FINAL',len(items),dur,mode,flush=True)
f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',fontNumber=2)
s=subset.Subsetter(); text=(HERE/'index.jsx').read_text()+ (P/'timeline.json').read_text()
s.populate(text=''.join(set(text)) + ''.join(map(chr,range(32,127))));s.subset(f);f.save(P/'type.otf')
copyfile('/usr/share/doc/fonts-noto-cjk/copyright',P/'FONT-LICENSE.txt')

