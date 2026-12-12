"""Original score • 微光水岸 / A Shore in Blue
96 bpm, 4/4. No external music or sound effects. Stereo stem synth rendered at 24 kHz,
band-limited then resampled to production 48 kHz. Rebuild with Python, numpy and scipy.
"""
import numpy as np, math, pathlib,os,sys,subprocess
from scipy import signal
from scipy.io import wavfile
from script import V
from pathlib import Path
S=24000;dur=190;N=dur*S;TAU=2*np.pi
rng=np.random.default_rng(11121993)
mix=Path('mix');mix.mkdir(exist_ok=True)
def base():return np.zeros((N,2),np.float32)
mus=base();fx=base();speech=base()
def ticks(d):return np.arange(round(S*d),dtype=np.float32)/S
def freq(n):return (440.*2.**((n-69)/12))
def place(tr,t,x,pan=0.,g=1.):
 a=int(np.round(t*S));i=max(-a,0);b=min(N,a+len(x));a=max(a,0)
 if b<=a:return
 z=x[i:i+b-a]
 tr[a:b,0]+=g*math.sqrt(.5*(1-pan))*z
 tr[a:b,1]+=g*math.sqrt(.5*(1+pan))*z
def filt(x,fr,typ='lowpass',ord=2):
 return signal.sosfilt(signal.butter(ord,fr,typ,output='sos',fs=S),x,axis=0).astype(np.float32)
def noise(d,lo=90,hi=850):
 y=filt(rng.standard_normal(round(d*S)).astype(np.float32),[lo,hi],'bandpass')
 return y/(np.std(y)+1e-8)
def ease(q):
 q=np.minimum(1,np.maximum(0,q));return q*q*(3-2*q)
def env(t,a,r):return ease(t/a)*ease((t[-1]-t)/r)
def note(start,n,g,d,pan=0.,vo='piano',track=mus):
 t=ticks(d);f=freq(n);a=TAU*f*t
 if vo=='line':
  phase=rng.uniform(0,TAU)
  y=np.sin(a+phase)*env(t,.31,.83)*(.88+.12*np.sin(t*3.2))
 elif vo=='piano':
  y=np.zeros(len(t),np.float32)
  for j,m in enumerate([1.,.48,.32,.15,.085,.041,.025,.018]):
   if (j+1)*f>10800:continue
   y+=(np.sin(a*((j+1)*(1+.00038*j))+rng.uniform(.3,2))*m*np.exp(-t*(1.15+.82*j)))
  y+=.089*noise(d,111,2570)*np.exp(-t*25)
  y*=env(t,.007,.21)
 elif vo=='bow':
  y=np.zeros(len(t),np.float32)
  for m in [-1.,1.]:
   fmod=.043*np.sin(t*31+1.4*m)+.072*np.sin(t*3.93+.55*n)
   z=a*(1+m*.00193)+fmod+rng.uniform(.47,5.3)
   y+=.44*(np.sin(z)+.38*np.sin(2*z)+.23*np.sin(3*z)+.102*np.sin(4*z)+.064*np.sin(5*z)+.04*np.sin(6*z))
  y*=env(t,min(d*.34,1.38),min(1.19,d*.37))*(.82+.12*np.sin(t*1.62+n))
 elif vo=='horn':
  z=a+.07*np.sin(t*4.7+n)
  l=ease(t*2.5)*(.73+.24*np.sin(t*1.4))
  y=(np.sin(z)+l*(np.sin(z*2)*.57+np.sin(z*3)*.42+np.sin(z*4)*.21+.072*np.sin(z*6)))*env(t,.33,.61)
 elif vo=='bell':
  y=(np.sin(a)*np.exp(-1.64*t)+.16*np.sin(2.003*a)*np.exp(-2.37*t)+.18*np.sin(4.11*a)*np.exp(-3.62*t))*env(t,.01,.45)
 elif vo=='arp':
  y=(np.sin(a+.087*np.sin(3*a))+.22*np.sin(1.992*a)+.132*np.sin(3*a))*np.exp(-6.1*t)*env(t,.013,.11)
 elif vo=='pulse':
  y=np.tanh(1.15*np.sin(a+.11*np.sin(2*a))+.4*np.sin(2*a))*np.exp(-3.61*t)*env(t,.046,.25)
 elif vo=='plume':
  y=np.sin(a+rng.random()*TAU)*env(t,.03,.17)
 place(track,start,y,pan,g)
def beat(start,g,tail=1.05,f=47):
 t=ticks(tail);a=TAU*(f*t+3.4*(1-np.exp(-t*23)))
 y=(np.sin(a)+.17*np.sin(a*2)+.21*noise(tail,60,1360)*np.exp(-t*48))*env(t,.006,.09)*np.exp(-4.7*t)
 place(fx,start,y,g=g)
def impact(t,g=1):
 beat(t,.43*g,1.9,39);beat(t+.039,.18*g,1.28,79)
 x=ticks(2.34);y=noise(2.34,32,176)*np.exp(-x*2.83)*env(x,.006,.45)
 place(fx,t,y,g=.128*g)
 for i,n in enumerate((38,50,57)):note(t+.021*i,n,.17*g/np.sqrt(i+1),2.95,0,'bell',fx)
def whoosh(at,length=1.63,g=.05,dir=1.,lo=101,hi=910):
 x=ticks(length);x=x/length
 y1=noise(length,lo,hi)*np.exp(-((x-.7)/.25)**2)*env(x,.13,.11)
 y2=noise(length,hi,hi*4)*np.exp(-((x-.72)/.065)**2)*env(x,.15,.16)
 y=(y1+.28*y2)*g
 place(fx,at-.71*length,y*(1-x),-.85*dir);place(fx,at-.71*length+.029,y*x,.85*dir)
def ring(at,g=.1,n=83):
 for i,(of,k) in enumerate([(0,0),(7,.077),(19,.137)]):note(at+k,n+of,.84*g/(i+1),2.65,(i-1)*.61,'bell',fx)
def tick(at,g=.066,pan=.0,n=78):
 t=ticks(.082);y=(np.sin(TAU*freq(n)*t)+noise(.082,710,7200)*.47)*np.exp(-52*t)*env(t,.002,.022)
 place(fx,at,y,pan,g)
def reverb(x,secs,k,cut=5700):
 p=ticks(secs)
 rv=np.zeros_like(x)
 for ch in range(2):
  ir=rng.standard_normal(len(p)).astype(np.float32)*np.exp(-p*6.6/secs)*ease((p-.02-.007*ch)/.06)
  ir=filt(ir,[148,cut],'bandpass')
  ir/=np.sqrt(np.sum(ir**2))
  rv[:,ch]=signal.oaconvolve(x[:,ch]+.15*x[:,1-ch],ir,mode='full')[:N]
 return x+k*rv
def meter(y):return np.sqrt(np.mean(y*y)+1.e-12)
def stats(y):return 'peak=%.1f rms=%.1f'%(20*np.log10(np.max(np.abs(y))+1e-9),20*np.log10(meter(y)))
def voice():
 for j,(at,txt,sp,rd,id) in enumerate(V):
  sr,y=wavfile.read('audio/voice%02d.wav'%(1 if j==24 else j));assert sr==S
  y=y.astype(np.float32)/32768; idx=np.flatnonzero(np.abs(y)>.0064)
  y=y[max(0,idx[0]-1200):idx[-1]+1472]
  y=filt(y,74 if id==102 else 95,'highpass')
  y+=.24*filt(y,[95,282],'bandpass')+.16*filt(y,[1190,4070],'bandpass')-.22*filt(y,[4900,9040],'bandpass')
  y=filt(y,9880,'lowpass');y=y/(meter(y)+.00001)
  y=np.tanh(y*.36)
  g=.122 if id==102 else .117
  if j in [1,24]:g=.133
  if j in [25,26,27,28,29,30]:g=.112
  y*=g/meter(y)
  place(speech,at-.045,y,-.08 if id==46 else 0,math.sqrt(2))
  print('VO %2d start %.3fs end %.3fs'%(j,at,at-.045+len(y)/S),flush=True)
 wet=reverb(speech,1.05,.096,4370)
 return wet
def score():
 # Original 5-note motif, descending from high A to the tonic.
 D=[38,45,50,53,57,64]; B=[34,41,50,53,57,62]; F=[29,41,48,53,57,67]
 C=[36,43,48,52,55,62]; G=[31,43,50,53,58,65]; A=[33,45,52,57,60,64]
 T=[34,46,53,57,62,65]; Q=[41,48,53,57,60,65]
 def chord(t,ch,length,g=1,big=False):
  for i,n in enumerate(ch):
   pan=[0,-.34,.36,-.62,.68,.15][i]
   note(t-.18+i*.061,n,g*[.074,.045,.043,.037,.029,.02][i],length+1.22,pan,'bow')
   if big:
    note(t+.02,n,g*[.047,.039,.026,.022,.021,.018][i],length+.44,pan,'horn')
    note(t+.31+.031*i,n+12,g*.018,length+.88,-pan,'bow')
  note(t-.16,ch[0],.049*g,length+.16,0,'line')
 def keys(at,pitches,levels,amp,beat=.625):
  for i,n in enumerate(pitches):
   if n is None:continue
   note(at+beat*i+(.004*rng.random()),n,amp*levels[i%len(levels)],3.81,.35*math.sin(i*1.4),'piano')
 def rhythm(t,ch,length,g=1):
  for j in range(round(length/.3125)):
   offset=j*.3125
   if j%2==0:note(t+offset,ch[0]+(12 if j%8 in [2,6] else 0),.064*g,.69,.08,'pulse')
   n=ch[[2,3,4,2,5,4,3,4][j%8]]
   note(t+offset,n+12,g*(.065 if j%4==0 else .038),.66,(j%5-2)*.23,'arp')
   if j%4==0:beat(t+offset,.133*g,.63,51)
   if j%8 in [3,6]:tick(t+offset,.023*g,.43 if j%2 else -.42,85)
 for t,ch,d,g in [(0,D,3,.65),(6,D,4,.41),(10,B,5,.58),(15,F,5,.75),(20,G,2.5,.72),(22.5,B,2.5,.87),(25,D,5,1.1)]:
  chord(t,ch,d,g)
 keys(7.5,[69,None,None,62,None,None,None,65,None,64,None,None,60], [1,.7,.68,.88],.098)
 keys(17.5,[69,None,72,None,67,64,None,None,65,None,None,62], [1,.73,.7,.87],.077)
 keys(25,[69,None,65,64,62,None,57], [1,.8,.84,.8],.106)
 for j,ch in enumerate([D,B,F,C,G,B,D]):
  t=30+5*j;g=.59+.072*j
  chord(t,ch,5,g);rhythm(t,ch,5,g*.96)
  if j>2:note(t,ch[1]+12,g*.05,4.21,.12,'horn')
 keys(32.5,[69,None,72,None,76,None,77,None,74,None,72,None,69,None,None,65],[.84,.75,1,.71],.067)
 keys(47.5,[65,69,None,72,None,74,None,69,None,None,65,None,64],[.72,.65,1,.78],.089)
 for t,ch,d,g in [(65,G,5,.55),(70,B,5,.63),(75,C,5,.74)]:
  chord(t,ch,d,g);keys(t,[ch[2]+12,None, ch[4]+12,None,None,ch[5]+12],[1,.8,.77,.8],.078)
 for j,ch in enumerate([D,B,F,C,G,B]):
  t=80+5*j;g=.74+.096*j;d=5 if j<5 else 2.86
  chord(t,ch,d,g,j>2);rhythm(t,ch,d,g*.92)
  if j>1:
   for i,n in enumerate([ch[2],ch[4],ch[3],ch[4]]):
    if i*1.25>=d:break
    note(t+i*1.25,n+12,.043*g,1.89,.43,'horn')
 keys(97.5,[69,None,None,72,74,None,77,None,76,None,72,69,None,65],[.92,.64,1,.68],.092)
 for t,ch,g in [(116.9,D,.32),(122.5,B,.35),(127.5,G,.39),(132.5,A,.42),(137.5,B,.55),(142.5,C,.71)]:
  chord(t,ch,4.97 if t<140 else 2.5,g)
 for t,n,v in [(117.3,69,.124),(119.2,62,.064),(122.67,65,.083),(125.2,64,.071),(128.76,60,.077),(132,57,.071),(136.52,53,.069),(138.3,60,.07),(139.95,65,.07),(142.05,67,.081),(143.7,72,.08)]:
  note(t,n,v,4.35,-.31 if n%2 else .25,'piano')
 for j,ch in enumerate([T,Q,C,D,T,F,G,C]):
  t=145+5*j;g=[.86,.98,.78,1.08,1.2,1.16,1.09,.83][j]
  chord(t,ch,5,g,True)
  if j not in [1,7]:rhythm(t,ch,5,g*.77)
  if j!=1:
   for i,n in enumerate([ch[2],ch[3],ch[4],ch[2]]):
    note(t+i*1.25,n,.052*g,1.87,-.31 if i%2 else .27,'horn')
 for j,n in enumerate([69,72,77,76,74,72,69,65,67,72,70,69,65,67,72,69,74,77,79,81,79,77,76,72,74,70,69,65,67,64,60,62]):
  at=145+j*1.25;g=.06 if j<9 else .069
  note(at,n,g,2.13,-.25,'piano');note(at,n-12,g*.69,2.29,.28,'bow')
 chord(185,Q,3.29,.83,True);note(186.81,77,.112,3.09,-.19,'bell');note(186.79,53,.147,3.07,.0,'piano')
 return reverb(mus,3.34,.29,6320)
def sound_design():
 for at,g in [(0,1.07),(3.38,.83),(10.17,.38),(15.28,.67),(21.4,1.04),(24.6,.51),(30,.63),(34.34,.42),(38.55,.61),(43.12,.62),(48.05,.68),(53.02,.48),(59.08,.39),(61.76,.77),(65,1.13),(80.94,1.15),(85.08,.49),(88.76,.64),(90.88,.59),(93.49,.5),(96.64,.89),(100.42,1.17),(106.1,.41),(117.1,.37),(132.18,.29),(136.62,.38),(145,1.18),(150.15,.9),(157.61,.57),(162.1,.85),(165.85,.65),(169.55,1.1),(175.19,1.04),(186.83,.61)]:
  impact(at,g*.86);whoosh(at,1.35+1.16*g,.092*g,1 if int(at)%2 else -1)
 for at,g in [(3.9,.06),(5.81,.07),(6.84,.07),(7.87,.06),(9.92,.07),(10.49,.055),(15.36,.045),(21.77,.08),(29.71,.05),(43.38,.071),(59.04,.066),(65.36,.05),(70.01,.048),(73.96,.04),(80.4,.073),(107.98,.069),(114.06,.041),(128.15,.055),(140.42,.037),(146.12,.06),(153.65,.055),(167.82,.074),(174.6,.087),(180.73,.054)]:
  ring(at,g,81 if at<143 else 84)
 for s,e,g,sp in [(0.3,3.18,.025,.164),(11.83,15.02,.042,.137),(34.62,37.77,.039,.079),(48.6,51.79,.032,.113),(53.15,56.65,.043,.095),(74.11,75.24,.053,.111),(81.11,84.3,.042,.157),(86.88,94.78,.031,.128),(137,140.2,.04,.154),(157.99,160.77,.032,.093)]:
  for i,t in enumerate(np.arange(s,e,sp)):
   if rng.random()<.15:continue
   tick(t+rng.uniform(-.019,.019),g*rng.uniform(.57,1.35),rng.uniform(-.65,.65),rng.choice([62,64,69,74,81,93]))
 for t in [1.04,1.63,2.31,2.82,3.37,106.41,107.04,107.69,108.33,111.01,112.34]:
  beat(t,.18,.86,45);beat(t+.157,.084,.75,51)
 # River wind, pane rain, dawn shore. Foley uses only internally synthesized filtered noise.
 for t,d,g,hi in [(0,4.2,.015,170),(6.1,19,.012,241),(64.65,15.93,.013,1180),(109.5,9.9,.019,3720),(117.8,16,.009,296),(149.78,8.2,.015,992),(160,8.9,.009,126),(168.9,12.35,.012,157)]:
  x=ticks(d)
  for ch in [-.71,.71]:
   y=noise(d,54,hi)*env(x,.8,1.5)*(.66+.32*np.sin(x*1.43+ch))
   place(fx,t,y,ch,g)
 for t in [66,109.93,150.04]:
  for i in range(145):
   x=ticks(.094);f=rng.uniform(960,3660)
   place(fx,t+rng.random()*5.4,np.sin(TAU*(f*x+3300*x*x))*env(x,.001,.049)*np.exp(-x*88),rng.uniform(-.9,.9),rng.uniform(.001,.012))
 for t in [150.95,151.43,154.42,155.2]:
  x=ticks(.28);y=np.sin(TAU*(2120*x+1880*x*x)+39*np.sin(27*x))*env(x,.038,.19)
  place(fx,t,y,-.34,.015)
 for t in [22.9,62.25,98.33,142.18,173.21]:
  x=ticks(2.77);y=np.sin(TAU*(89*x+15*x*x)+.68*np.sin(TAU*163*x))*env(x,2.35,.32);place(fx,t,y,.12,.041)
 return reverb(fx,2.47,.16,5580)
def save(name,data):
 file=mix/(name+'.flac');cmd=['ffmpeg','-loglevel','error','-y','-f','f32le','-ac','2','-ar',str(S),'-i','-','-ar','48000','-ac','2','-sample_fmt','s16','-compression_level','5',str(file)]
 subprocess.run(cmd,check=True,input=np.clip(data,-1,1).astype(np.float32).tobytes())
 print(name,stats(data),flush=True)
if __name__=='__main__':
 dialog=voice()
 scoremix=score();print('score made',stats(scoremix),flush=True)
 effect=sound_design();print('fx made',stats(effect),flush=True)
 x=ticks(190);s=env(x,.08,2.14);s*=1-.92*ease((x-107.5)/.39)*ease((116.97-x)/.62)
 # Speed-independent, look-ahead music sidechain tension curve.
 gains=np.ones(len(x),np.float32)
 for j,(at,*rest) in enumerate(V):
  sr,y=wavfile.read('audio/voice%02d.wav'%j);end=at+len(y)/sr
  i=int(max(0,at-.35)*S);k=int(min(190,end+.58)*S);q=x[i:k];gains[i:k]=np.minimum(gains[i:k],1-.39*ease((q-at+.31)/.37)*ease((end+.46-q)/.54))
 scoremix*=s[:,None]*gains[:,None]*.82;effect*=env(x,.036,1.38)[:,None]*gains[:,None]*.71
 save('01_Voices',dialog);save('02_A_Shore_In_Blue',scoremix);save('03_Foley',effect)
 mastered=np.tanh((dialog+scoremix+effect)*1.23)*.91
 save('04_Master',mastered)
