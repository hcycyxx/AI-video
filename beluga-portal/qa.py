"""Decode every frame; check stream, audio alignment, duration, empty and frozen frames."""
from pathlib import Path
import subprocess as sp, hashlib, json, os
import numpy as np
import cv2
from scipy.io import wavfile
from scipy.signal import correlate
os.chdir(Path(__file__).resolve().parent)
movie=Path('白鲸号_门的另一边_1080p60.mp4')
vid=cv2.VideoCapture(str(movie))
assert vid.isOpened()
assert (vid.get(cv2.CAP_PROP_FRAME_WIDTH),vid.get(cv2.CAP_PROP_FRAME_HEIGHT),vid.get(cv2.CAP_PROP_FPS))==(1920,1080,60)
pick=[0,128,390,508,559,645,760,852,902,933,983,999,1010,1018,1060,1346,1500,1740,1880,2020,2056,2098,2110,2159]
still=np.zeros((6*216,4*384,3),np.uint8)
diff=[];brightness=[];last=None;n=0
while True:
 ok,im=vid.read()
 if not ok:break
 img=cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA)
 if last is not None:diff.append(float(np.mean(cv2.absdiff(img,last))))
 brightness.append(float(img.mean()))
 if n in pick:
  j=pick.index(n);x=384*(j%4);y=216*(j//4)
  still[y:y+216,x:x+384,:]=img
  cv2.putText(still,str(n),(x+5,y+14),cv2.FONT_HERSHEY_DUPLEX,.38,(100,245,240),1,cv2.LINE_AA)
 last=img
 n+=1
vid.release()
assert n==2160 and min(diff)>.001 and min(brightness)>1.5
cv2.imwrite('verify.jpg',still,[cv2.IMWRITE_JPEG_QUALITY,90])
print('Decoded',n,'frames; strictly changing. Lowest difference / brightness',min(diff),min(brightness))
print('Largest cuts:',[(int(k+1),round(diff[k],2))for k in np.argsort(diff)[-12:][::-1]])
sr,orig=wavfile.read('return.wav');assert sr==48000
encoded=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(movie),'-map','0:a:0','-f','f32le','-']),dtype='<f4').reshape(-1,2)
assert len(encoded)>=36*sr
checks=[]
for cue in [.5,4,6,8,9,10,14,16.5,17,18,22,24,26,32,35,35.5]:
 s=int(sr*(cue-.3));e=int(sr*(cue+.3))
 a=orig[s:e].mean(axis=1);b=encoded[s:e].mean(axis=1)
 shift=int(correlate(b,a,mode='full',method='fft').argmax()-(len(a)-1))
 checks.append((cue,shift,round(float(np.corrcoef(a,b)[0,1]),5)))
print('Audio (s, residual lag in samples, correlation)',checks)
assert max(abs(x[1]) for x in checks)<=5 and min(x[2] for x in checks)>.97
print('SHA256',hashlib.sha256(movie.read_bytes()).hexdigest(),'bytes',movie.stat().st_size)
