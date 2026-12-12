from pathlib import Path
import math, wave
import numpy as np
from scipy.signal import butter,sosfilt
from fontTools import subset
from fontTools.ttLib import TTFont
D=Path(__file__).resolve().parent; P=D/'public'
text=(D/'index.jsx').read_text()
opts=subset.Options()
font=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',fontNumber=2)
su=subset.Subsetter(options=opts);su.populate(text=''.join(set(chr(i) for i in range(32,127)))+''.join({x for x in text if ord(x)>127}));su.subset(font);subset.save_font(font,str(P/'sock-cn.otf'),opts)
lic=Path('/usr/share/doc/fonts-noto-cjk/copyright')
if lic.exists(): (P/'FONT-LICENSE.txt').write_bytes(lic.read_bytes())
sr=48000; T=19; dur=round(sr*T); rng=np.random.default_rng(217); mx=np.zeros((dur,2))
def filt(x,h='bandpass',f=[110,3000]):
 return sosfilt(butter(2,f,btype=h,fs=sr,output='sos'),x)
def add(at,d,f,vol=.3,pan=0):
 start=int(at*sr);stop=min(start+int(d*sr),dur); n=stop-start
 if n<=0:return
 x=np.arange(n)/sr
 z=f(x)*vol*np.minimum(1,x/.004)*np.minimum(1,(d-x)/.015)
 mx[start:stop,0]+=z*np.sqrt((1-pan)/2);mx[start:stop,1]+=z*np.sqrt((1+pan)/2)
def tone(n):return 440*2**((n-69)/12)
def pluck(n,d=.4):
 hz=tone(n);return lambda x:(np.sin(2*np.pi*hz*x)+.35*np.sin(4*np.pi*hz*x)+.10*np.sin(6*np.pi*hz*x))*np.exp(-x/(d*.37))
def mallet(n,d=.4):
 hz=tone(n);return lambda x:(np.sin(2*np.pi*hz*x)+.35*np.sin(2*np.pi*hz*2.04*x)*np.exp(-12*x)+.13*np.sin(2*np.pi*hz*3.02*x)*np.exp(-22*x))*np.exp(-x/(d*.32))
for at,n,p in [(0.08,62,-.2),(.31,65,.08),(.59,69,.19),(1.27,74,.08),(1.48,70,-.06),(2.24,57,-.22),(2.65,53,.05)]:
 add(at,.61,pluck(n,.53),.21,p)
add(.17,3.6,lambda x: filt(rng.normal(size=len(x)),f=[60,450])*.35+(.7*np.sin(2*np.pi*53*x)+.24*np.sin(2*np.pi*107*x))*(.79+.22*np.sin(2*np.pi*3.5*x)),.065)
for at,hz in [(2.53,116),(3.37,96),(3.66,63)]:
 add(at,.29,lambda x,h=hz:np.sin(2*np.pi*(h*x-50*x*x))*np.exp(-15*x)+.38*filt(rng.normal(size=len(x)),f=[140,1250])*np.exp(-17*x),.24)
add(3.86,2.19,lambda x:(filt(rng.normal(size=len(x)),f=[200,8200])*.34+.43*np.sin(2*np.pi*(81*x+47*x*x+15*x**3))+.24*np.sin(2*np.pi*(147*x+57*x*x)))*np.sin(np.pi*x/2.19)**.83,.36)
add(5.71,.42,lambda x:(np.sin(2*np.pi*(95*x-65*x*x))+.45*filt(rng.normal(size=len(x)),f=[230,1100]))*np.exp(-x*9),.31)
base=6.04; step=.48
chords=[(55,(67,70,74,79)),(48,(64,67,70,76)),(53,(65,69,72,77)),(50,(66,69,72,78)),(55,(67,70,74,82)),(48,(64,67,70,76))]
for j in range(23):
 at=base+j*step
 root,h=chords[min(j//4,5)]
 add(at,.44,pluck(root if j%4 in (0,2) else root+7,.52),.24,-.12)
 add(at+.29,.17,lambda x:filt(rng.normal(size=len(x)),f=[2700,10300])*np.exp(-29*x),.065,.25)
 if j%2==1:add(at,.14,lambda x:filt(rng.normal(size=len(x)),f=[490,5800])*np.exp(-26*x),.126,-.37)
 if j%2==0:add(at,.19,lambda x:np.sin(2*np.pi*(91*x-135*x*x))*np.exp(-22*x),.17,.07)
 if j%4 in (0,1,3):
  for k,n in enumerate(h):add(at+k*.012,.39,pluck(n,.41),.053,.32-(k*.19))
 if j in (0,1,2,5,7,9,10,13,16,18,19,22):
  add(at+.10,.57,mallet(h[(j**2+j//4)%4]+12,.63),.155,.27 if j%2 else -.24)
for at,n in [(8.17,83),(10.41,87),(11.94,79),(12.18,84),(12.45,88),(13.51,86),(13.71,91)]:
 add(at,.63,mallet(n,.53),.195,.18)
for i,n in enumerate([67,70,74,82,86]):add(13.91+i*.035,1.65,mallet(n,1.21),.20-0.018*i,-.25+i*.106)
for i,n in enumerate([65,61,56]):add(17.14+i*.22,.72,pluck(n,.79),.28,-.15+i*.15)
mx*=np.clip((T-np.arange(dur)/sr)/.35,0,1)[:,None]
mx=np.tanh(mx*1.5)*.90/max(.9,np.abs(np.tanh(mx*1.5)).max())
with wave.open(str(P/'original-score.wav'),'wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((mx*32767).astype('<i2').tobytes())

