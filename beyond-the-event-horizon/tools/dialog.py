import numpy as np,sys
from scipy.io import wavfile as wf
from scipy.signal import butter,sosfilt
from pathlib import Path as P
D=182; R=24000
def stamp(t):
 n=int(round(t*1000));return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
def make():
 lines=[];mix=np.zeros((D*R,),np.float32);srt='';speak=''
 for i,txt in enumerate(P("edit/dialog.tsv").read_text().strip().splitlines()):
  st,role,line=txt.split('\t');st=float(st);r,x=wf.read(f'assets/vo/{i:02}.wav');assert r==R
  x=x.astype('f')/32768
  x=sosfilt(butter(2,80 if role=='M' else 150,fs=R,btype='highpass',output='sos'),x)
  if role=='P':x=sosfilt(butter(3,[180,5800],fs=R,btype='bandpass',output='sos'),x)
  x=np.tanh(.16*x/(np.mean(x**2)**.5));x[:140]*=np.linspace(0,1,140);x[-180:]*=np.linspace(1,0,180)
  en=st+len(x)/R
  lines.append((st,en,role,line))
  n=int(round(st*R));mix[n:n+len(x)]=x
  speak+=stamp(st)[:8]+'　'+{'M':'宇航员·独白','P':'宇航员·舱内','A':'Astra'}[role]+'　'+line+'\n'
 for i,(st,en,role,line) in enumerate(lines):
  nxt=lines[i+1][0] if i+1<len(lines) else 180
  if nxt-en<.07:print('overlap',i,nxt-en)
  srt+=f'{i+1}\n{stamp(st-.055)} --> {stamp(min(nxt-.12,en+.26))}\n{line}\n\n'
 P("delivery/事件视界之外.srt").write_text(srt,encoding='utf-8-sig'); P('delivery/完整旁白与对白.txt').write_text('事件视界之外  /  BEYOND THE EVENT HORIZON\n\n'+speak,encoding='utf-8-sig')
 wf.write('work/voice.wav',R,(mix*32767).astype('int16'))
 return lines
if __name__=='__main__':make()
