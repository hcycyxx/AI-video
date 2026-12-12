"""Lumen • 两条路. Original 75bpm score; 3.2s = one 4/4 measure.
No samples except the project's original, independently rendered lines of dialogue.
"""
import numpy as np
from scipy.io import wavfile as wf
from scipy import signal as sig
from scipy.ndimage import uniform_filter1d
from pathlib import Path
import json
R=24000;D=182;N=R*D;TAU=2*np.pi;f=np.float32
rng=np.random.default_rng(326704);rnd=rng.uniform
def blank():return np.zeros((N,2),'f')
music=blank();fx=blank();dry=blank();verb=blank()
def time(d):return np.arange(round(d*R),dtype=f)/R
def osc(notes):return 440*2**((notes-69)/12)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def add(dst,st,x,amp,pan=0,wet=0):
 a=int(round(st*R));b=a+len(x);i=max(0,-a);j=len(x)-max(0,b-N)
 if i>=j:return
 q=(x[i:j]*amp).astype('f')
 dst[a+i:a+j,0]+=q*np.sqrt(1-pan)
 dst[a+i:a+j,1]+=q*np.sqrt(1+pan)
 if wet>0:
  verb[a+i:a+j,0]+=q*np.sqrt(1+pan*.38)*wet
  verb[a+i:a+j,1]+=q*np.sqrt(1-pan*.38)*wet
def noise(t,lo=90,hi=600):
 b=sig.butter(3,[lo,hi],fs=R,btype='bandpass',output='sos')
 w=sig.sosfilt(b,rng.standard_normal(len(t),dtype='f')).astype('f')
 return w/(np.std(w)+1.e-8)
def layer(st,n,d,gain,pan=0,form='swell',att=.9,rel=1.36):
 t=time(d);hz=osc(n);env=smooth(t/att)*smooth((d-t)/rel)
 mod=1+.087*np.sin(t*rnd(1.15,1.52)+pan*TAU)+.077*np.cos(t*rnd(2.41,4.07))
 phase=rnd(-TAU,TAU)
 phasea=rnd(-TAU,TAU)
 if form=='bass':
  p=t*(TAU*hz)+.029*np.sin(4.5*t)+phase
  q=.86*np.sin(p)+.34*np.sin(2*p+.23)+.108*np.sin(3*p)+.098*np.sin(4*p)
  add(music,st,env*q*mod,gain,pan*.07,.08)
 else:
  pr=.092 if form=='swell' else .143
  for i in (-1,1):
   p=t*((1+i*rnd(.0015,.0037))*TAU*hz)+pr*np.sin(6.28*rnd(4.24,5.57)*t+phasea)+phase+i*.37
   q=np.sin(p)+.393*np.sin(2*p)+.205*np.sin(3*p)+.169*np.sin(4*p)+.084*np.sin(5*p)+.049*np.sin(7*p)+.031*np.sin(11*p)
   if form=='brass':
    q+=.51*np.sin(2*p-.3)+.28*np.sin(5*p+.2)
    q=np.tanh(q*1.31)
   add(music,st,env*mod*q,gain*.51,np.clip(pan*.76+i*.36,-.95,.95),.35)
def bell(st,n,gain=.08,pan=.1,tau=1.26,soft=.012):
 t=time(min(tau*5.7,6.87));x=0
 for harm,g,rel in [(1,1,1),(2.001,.41,.61),(3.009,.256,.35),(4.016,.121,.26),(5.04,.063,.20),(7.009,.035,.145)]:
  h=osc(n)*harm
  x+=g*np.sin(h*TAU*t+.029*np.sin(3.6*t))*np.exp(-t/(rel*tau))
 x+=.025*noise(t,1200,4100)*np.exp(-34*t)
 add(music,st,x*smooth(t/soft),gain,pan,.53)
def drum(st,g=.15,high=False):
 t=time(1.63);hz=49 if high else 36.708
 q=np.sin(TAU*(hz*t+4.03*(1-np.exp(-t*19))))*np.exp(-4*t)
 q+=.34*noise(t,57,167)*np.exp(-5.2*t)+.083*noise(t,690,2600)*np.exp(-43*t)
 add(music,st,q*smooth(t/.006),g,0,.34)
def tick(st,g=.04,n=80,pan=0):
 t=time(.65);ph=t*TAU*osc(n)
 v=(.57*np.sin(ph)+.177*np.sin(2.49*ph)+.28*noise(t,1100,5900))*np.exp(-35*t)
 add(fx,st,v*smooth(t/.003),g,pan,.49)
def pad(st,length,chord,vol=1,dyn=0,att=1.8,tail=2.3):
 base,*notes=chord
 layer(st,base,length+tail,.089*vol,form='bass',att=att*.72,rel=tail)
 for j,key in enumerate(notes):
  layer(st+rnd(-.122,.35),key,length+tail,.030*vol*(1.14 if j==0 else 1),(-.7+j*.45)*(-1 if key%2 else 1),'swell',att=att*(.95+.14*j),rel=tail)
 if dyn>0:
  for j,key in enumerate([base+12,base+19,notes[-2]+12,notes[-1]+12]):
   layer(st+rnd(-.19,.22),key,length+tail,.0225*dyn,(-1)**j*.55,'brass' if j<2 else 'swell',att=att*1.28,rel=tail)
# Dorian light motif: D–E–A, C–F, an answer from different distances.
Dm=[26,45,50,53,64];Bb=[22,41,50,57,60];F=[29,41,48,57,64];C=[24,43,52,55,62];G=[31,43,50,57,58];A=[21,45,52,55,62];Dmajor=[26,45,50,54,64]
for bar in [
 (-1,7.4,Dm,1.06,.48,3.11),(5.8,6.9,Bb,.79,.23,2.42),(12.15,7.1,F,.815,.41,2.36),
 (18.7,6.9,C,1.14,.93,1.4),(25.4,6.4,Dm,.98,.62,1.72),(31.7,6.45,Bb,.84,.47,1.86),
 (38.2,6.53,G,.73,.18,1.75),(44.4,4,F,.68,.0,1.53),(47.8,6.41,C,.64,.17,1.23),
 (53.9,6.7,Dm,.79,.2,1.36),(60.2,3.8,A,.88,.61,1.53),
 (63.53,3.9,Dm,1.05,.83,1.45),(66.9,3.59,Bb,.98,.63,1.61),(70.1,3.27,C,.94,.54,1.36),
 (73.35,5.1,G,1.02,.72,1.57),(78.08,6.5,Dm,.69,.0,1.6),(84.11,4.74,A,.80,.14,1.8),
 (88.66,6.1,F,1.03,.87,1.3),(94.9,4.87,C,.9,.81,1.8),
 (99.26,5.47,G,.92,.75,1.65),(104.16,4.47,A,.831,.74,1.5),
 (108.18,3.4,Dm,1.31,1.85,.81),(111.33,3.52,Bb,1.26,1.94,.92),
 (114.49,3.46,F,1.35,2.14,.85),(117.73,5.85,C,1.41,2.48,.96),
 (134.01,5.62,A,.56,.25,3.6),(139.21,6,Bb,.77,.33,2.66),
 (144.52,5.25,G,.79,.56,1.86),(149.44,6.53,Dm,1.27,1.95,1.63),
 (155.83,6.59,Bb,1.19,1.72,1.93),(162.28,4.7,C,1.28,1.86,1.58),
 (166.94,4.75,G,1.08,1.61,1.63),(171.41,6.53,Dmajor,1.18,1.72,1.95)]:
 pad(*bar)
for st,n,g in [(2.02,74,.077),(5.22,76,.05),(9.28,69,.046),(12.52,72,.061),(15.72,77,.091),(19.45,74,.06),(22.62,69,.053),(24.24,65,.06),(29.69,72,.044),(31.31,76,.063),(34.51,76,.061),(37.77,69,.056),(43.41,77,.051),(46.6,72,.064),(48.18,69,.044),(53.92,67,.045),(58.65,69,.053),(62.06,74,.076),(89.11,77,.086),(92.31,76,.064),(93.87,69,.049),(95.61,72,.056),(98.71,67,.076),(100.48,62,.054),(106.41,69,.078),(133.9,74,.052),(137.14,76,.058),(140.32,69,.057),(143.54,72,.049),(145.44,77,.078),(148.64,77,.078),(150.22,74,.118),(153.42,69,.084),(155.02,65,.069),(156.63,69,.078),(159.82,72,.092),(163.02,67,.085),(164.61,64,.058),(166.24,67,.067),(168.62,69,.071),(171.82,74,.12),(175.02,76,.08),(178.22,81,.05)]:
 bell(st,n,g,rnd(-.51,.51),rnd(.97,2.16))
for st,cycles,pitches,scale in [(59.51,11,[50,57,62,65,69,74,69,57],.56),(63.91,36,[50,57,62,65,69,77,72,69,48,55,60,64,67,76,72,64],.82),(91.94,16,[53,60,65,69,72,69,65,60],.67),(98.34,24,[55,58,62,67,69,74,67,62],.74),(107.94,38,[50,57,62,65,69,74,69,65,46,53,58,62,65,69,65,62],1.05),(149.78,54,[50,57,62,65,69,74,69,65,46,53,58,62,65,69,65,62],.68)]:
 for i in range(cycles):
  n=pitches[i%len(pitches)]
  if i%8==0:drum(st+i*.4,.153*scale)
  bell(st+i*.4,n,.053*scale*(1 if i%4==0 else .71),.56*np.sin(i*.41),.59,.035)
for st,g in [(.59,.155),(9.79,.105),(19.4,.21),(35.91,.12),(38.31,.147),(48,.115),(63.74,.145),(78.24,.125),(89.09,.142),(108.52,.235),(110.14,.136),(111.74,.178),(113.34,.181),(114.13,.121),(114.93,.197),(116.52,.174),(118.13,.217),(119.74,.172),(120.55,.154),(121.33,.173),(122.16,.193),(149.79,.178),(156.2,.154),(162.58,.19),(171.83,.20)]:drum(st,g)
print('Score complete',flush=True)
def air(st,d,g,lo,hi,lead=.7,wet=.12,pan=0):
 t=time(d);env=smooth(t/(d*lead))*smooth((d-t)/(d*(1-lead)))
 add(fx,st,noise(t,lo,hi)*env,g,pan,wet)
def swoosh(st,d,g,up=True):
 t=time(d)
 a=t/d;env=smooth(a/.92)*smooth((1-a)/.12)
 if not up:a=1-a
 x=np.sin(TAU*(36*t+d*75*a**3/3.))
 y=(.7*noise(t,49,204)+.25*noise(t,273,767)+.074*noise(t,1190,3300))
 add(fx,st-d*.823,(x+y)*env,g,.11,.33)
def breath(st,d,g,rev=False):
 t=time(d);env=smooth(t/(d*(.48 if not rev else .24)))*smooth((d-t)/(d*(.35 if not rev else .69)))
 a=env*(.92+.04*np.sin(t*19)+.026*np.sin(71*t)+.023*np.sin(125*t))
 x=noise(t,290,690)*.58+noise(t,860,1418)*.26+noise(t,1400,3150 if rev else 4700)*(.29 if rev else .48)
 add(dry,st,x*a,g,-.02,0)
def photo(st):
 for j,h in enumerate([0,.019,.074,.107]):
  t=time(.33);q=noise(t,2200,7700)*.46+noise(t,620,1450)*.43+.52*np.sin(TAU*327*t)
  add(fx,st+h,q*np.exp(-t*(65 if j in (0,2) else 124))*.9,.123*(1 if j in (0,2) else .62),.006,.4)
for t,d,g in [(0,7.29,.037),(9.65,9.6,.022),(18.7,7.72,.042),(25.9,10,.022),(36.06,5,.047),(61.15,4.23,.024),(77.3,2.11,.025),(87,2.31,.021),(94,7,.012),(103.91,7.21,.044),(110.37,4.41,.058),(113.11,10.77,.084),(134,12,.014),(147.97,9.1,.038),(157.78,14.21,.043)]:
 air(t,d,g,28,84,.69)
for t in [9.8,19.4,26,35.91,38.3,48,54.21,63.74,78.22,89.15,91.64,102.6,108.5,114.12,118.72,122.97,134.25,144.9,149.76,163.4,171.06]:
 swoosh(t,1.84 if t not in [35.91,38.3,108.5,114.12,122.97,149.76] else 3.25,.021 if t not in [19.4,38.3,63.74,108.5,114.12,122.97,149.76] else .046)
for a,b in [(38.17,63.87),(102.42,108.69),(134.06,144.97)]:
 t=time(b-a);x=.068*np.sin(TAU*t*105)+.54*noise(t,128,376)+.27*noise(t,1530,4300)
 add(fx,a,x*smooth(t/.27)*smooth((b-a-t)/.31),.0074,0,.23)
for st in [31.3,34.5,128.6,131.8,138.35,141.55,145.44,148.64]:
 if 123<st<134:continue
 tick(st,.054,81,-.41 if st in (34.5,141.55,148.64) else .41)
for t,d in [(27.47,2),(42.31,3),(56.66,4),(58.66,2),(62.23,3),(66.36,4),(69.94,2),(73.94,2),(78.83,2),(81.36,2),(84.56,2),(89.03,3),(94.07,2),(99.61,2),(101.07,3),(106.56,2)]:
 for i in range(d):tick(t+i*.089,.035 if i==0 else .021,76+[0,7,12,14][i],rnd(-.5,.5))
for t in (145.44,148.64):photo(t)
air(19.45,5.93,.014,161,1770,.44,.25,-.36)
air(35.93,2.35,.013,489,3440,.89)
air(60.66,4.31,.0067,759,3620,.75,.38,.23)
air(106.15,8.08,.018,135,1230,.55,.28,-.53)
air(114.1,9.54,.029,187,989,.92)
air(116.01,7.54,.014,1125,2990,.92)
air(121.25,2.21,.024,1354,5448,.86)
air(144.99,5.23,.0066,420,1312,.33,.18)
for st,d,l,p in [(123.24,1.27,.033,False),(124.71,1.62,.025,True),(126.38,.68,.017,False),(132.24,1.52,.021,True)]:breath(st,d,l,p)
# Reverb derives only from the score and Foley; radio voice remains intelligible.
for channel in range(2):
 t=time(4.25)
 ir=noise(t,145,4730)*np.exp(-t*1.61)*smooth((t-.036)/.021)
 ir*=.81/np.sqrt(np.sum(ir*ir))
 for sec,l in [(.053,.21),(.092,-.18),(.143,.155),(.213,.11),(.33,.077)]:ir[int((sec+rnd(-.005,.005))*R)]+=l
 fx[:,channel]+=sig.oaconvolve(verb[:,channel],ir)[:N]
breaths=dry.copy();r,word=wf.read('work/voice.wav');assert r==R
word=word.astype('f')/32768.;en=np.sqrt(np.maximum(0,uniform_filter1d(word*word,int(R*.4))))
duck=1-.47*uniform_filter1d(np.clip(en/.060,0,1),int(.31*R))
for c in range(2):
 dry[:,c]+=word
 for d,g in [(.023,.043),(.057,-.034),(.102,.024)]:
  k=int((d+.0029*c)*R)
  dry[k:,c]+=word[:-k]*g
t=time(D)
env=smooth(t/.54)*smooth((182-t)/2.87)*(smooth((123.02-t)/.058)+smooth((t-133.98)/.96))
score=(music+fx)*env[:,None]
# Modest headroom and transparent voice priority.
x=(score*duck[:,None]*.81+dry*.98)
def limit(x):return .941*np.tanh(x*1.44)
def store(name,x):
 x=sig.resample_poly(x,2,1,axis=0)
 wf.write(name,48000,(np.clip(x,-1,1)*32767).astype('int16'))
store('work/mix.wav',limit(x))
store('work/score.wav',limit(music*env[:,None]*.93))
store('work/foley.wav',limit(fx*env[:,None]+breaths))
for a,b in [(0,7),(7,36),(38,49),(48,61),(64,79),(89,106),(109,119),(119,123),(123,127),(127,132),(133,135),(136,145),(145,149),(150,172),(172,182)]:
 r=slice(a*R,b*R)
 vals=[20*np.log10(1.e-8+np.sqrt(np.mean(z[r]**2))) for z in (x,score*duck[:,None]*.81,dry)]
 print(a,b,[round(v,1) for v in vals])
