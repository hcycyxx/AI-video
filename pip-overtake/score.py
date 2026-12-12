"""Overtake • Stars under my wheels | Original instrumental and action foley.
All voices below are synthesis voices, never speech. 48 kHz sample-exact.
No sample libraries, internet music or reference audio are used."""
from pathlib import Path
import math,wave,json,os
import numpy as np
from scipy.signal import butter,sosfilt,lfilter
from scipy.ndimage import uniform_filter1d
root=Path(os.getenv('WORK','work'))
layout=json.loads((root/'frames.json').read_text());cuts=layout['cuts']
rate=48000;N=60*rate
rng=np.random.default_rng(97240);beat=60/120
dt=np.arange(N,dtype='f')/rate
tau=math.tau
sfx=np.zeros((N,2),'f');music=np.zeros_like(sfx)
def S(x):return np.sin(tau*x)
def F(note):return 440*2**((note-69)/12)
def tab(sec):return np.arange(round(sec*rate),dtype='f')/rate
def sweep(t,f0,f1,f2):
 return S(f0*t+(f1-f0)*f2*(1-np.exp(-t/f2)))
def filt(x,low,high):
 return sosfilt(butter(2,[low,high],fs=rate,btype='band',output='sos'),x).astype('f')
def noise(t,low,high):
 a=filt(rng.standard_normal(len(t),dtype='f'),low,high)
 return a/(a.std()+.000001)
def put(bus,at,data,v=.1,p=0):
 start=round(rate*at);a=max(0,start);b=min(N,start+len(data))
 if a>=b:return
 bus[a:b,0]+=data[a-start:b-start]*(v*math.sqrt(1-p))
 bus[a:b,1]+=data[a-start:b-start]*(v*math.sqrt(1+p))
def dip(t,w):
 z=np.clip((w-t)/.017,0,1)
 return np.clip(t/.003,0,1)*z*z
def key(at,n,d=.43,g=.16,p=0,style='lead'):
 f=F(n)
 t=tab(d)
 vib=np.minimum(t,.21)*.124*np.sin(36*t)
 phase=f*t+.13*(1-np.exp(-t*321))+vib
 if style=='bass':
  x=f*t+.046*(1-np.exp(-t*250))
  a=S(x)+.37*S(2*x+.025)+.28*S(3*x+.031)+.18*S(4*x)*np.exp(-t*27)
  a=np.tanh(a*1.56)*np.exp(-t*1.64)
 elif style=='lead':
  a=S(phase)+.23*S(phase*2+.033)+.175*S(phase*3+.055)+np.exp(-t*16)*(.26*S(phase*4)+.202*S(phase*5)+.135*S(phase*7))
  a=np.tanh(a*1.66)*(.532+.493*np.exp(-t*14))*np.exp(-t*1.8)
 elif style=='glass':
  a=(S(phase)+.27*S(phase*2.01+.17)+.133*S(phase*3.012+.12)+.157*S(phase*5.27)*np.exp(-t*13))*np.exp(-t*4.32)
 else:
  a=(S(f*t)+.55*S(f*1.005*t+.2)+.35*S(f*.995*t+.3)+.36*S(f*2.001*t+.12))*np.minimum(t*6,1)*np.clip((d-t)/.18,0,1)
 put(music,at,a*dip(t,d),g,p)
 if style in ['glass','lead']:
  put(music,at+beat*.753,a*dip(t,d),g*.18,-p*.87)
  put(music,at+beat*1.52,a*dip(t,d),g*.085,p)
def guitar(at,n,d,g,p):
 # Animated pick position, formant filter and frequency-dependent delay feedback.
 f=F(n);t=tab(d);lag=max(5,int(rate/f-.5))
 x=np.zeros(len(t),'f');x[:lag]=rng.standard_normal(lag)
 x[:lag]-=x[:lag].mean()
 y=x-np.roll(x,int(lag*.31))*.64
 coef=np.zeros(lag+2,'f');coef[0]=1;coef[-2:]=-.493
 a=lfilter([1.],coef,y);a=a/(np.std(a)+1e-8)
 a=np.tanh(filt(a,150,3800)*1.56)*np.exp(-t*3.7)*dip(t,d)
 put(music,at,a,g,p)
def kick(at,g):
 t=tab(.285)
 a=(sweep(t,52,194,.030)+.22*sweep(t,99,520,.018))*np.minimum(t*1040,1)*np.exp(-t*16)
 a+=noise(t,900,4100)*np.exp(-t*220)*.166
 put(music,at,a,g)
def snare(at,g):
 t=tab(.23);a=(noise(t,1040,10880)*.59+noise(t,320,2350)*.52)*np.exp(-t*22)
 a+=(sweep(t,181,270,.027)+.25*S(t*345))*np.exp(-t*25)
 put(music,at,np.tanh(a),g,.034)
 for j in range(2):
  put(music,at+.009*(1+j),noise(t,1242,4100)*np.exp(-t*(58+12*j)),g*.18,(-1)**j*.47)
def hat(at,d,g,p):
 t=tab(d*4.3);a=(noise(t,6300,16700)+.32*S(t*8146))*np.exp(-t/d)
 put(music,at,a,g,p)
def crash(at,g):
 t=tab(1.22)
 a=(.27*noise(t,1180,13020)+.56*noise(t,7800,16500))*np.exp(-t*4.8)
 put(music,at,a,g,-.32);put(music,at+.019,a,g*.66,.57)
# OVERTAKE, D minor, 120 bpm. Instrumentation and motifs are original.
def note(at,n,d,g,p,style='cello'):
 f=F(n);t=tab(d)
 phase=f*t+.024*S(t*4.87)*np.minimum(t*3,1)
 if style=='air':
  y=(S(phase)+.45*S(phase*2.002)+.279*S(phase*3.001)+.212*S(phase*4.013))*np.clip(t/.243,0,1)
  y*=np.sin(np.pi*t/d).clip(0,1)**.51
 elif style=='bronze':
  y=np.zeros_like(t)
  for k,a in [(1,.88),(1.502,.45),(2.002,.34),(2.972,.26),(3.97,.186),(5.94,.143)]:
   y+=a*S(phase*k)*np.exp(-t*.963*k**.69)
  y*=np.minimum(t*286,1)
 elif style=='stack':
  y=np.zeros_like(t)
  for det in [-.004,-.001,.003]:
   for k in range(1,7):
    y+=(1/(k**1.09))*S((phase*(1+det)+det*47)*k)*np.exp(-.23*t*k)
  y=np.tanh(.92*y)*np.minimum(t*19,1)
 else:
  phase+=.006*S(t*2.425)
  y=S(phase)+.57*S(2*phase)+.322*S(3*phase+.046)+.252*S(4*phase+.093)+.153*S(5.007*phase)
  y=np.tanh(y*1.4)*np.minimum(t*60,1)*np.exp(-3.1*t)
 y*=dip(t,d)*np.minimum(1.,(d-t)/min(.2,d*.31)).clip(0,1)
 put(music,at,y,g,p)
 for off,j in [(.167,.19),(.365,.11),(.624,.068)]:
  put(music,at+off,y,g*j,-.79*p)
def rise(at,d,base,amp):
 t=tab(d)
 for i in range(3):
  p=(2**(t/d)-1.)*d/math.log(2.)*base*(2**i)
  x=(S(p)+.33*S(p*2.01))*np.sin(np.pi*t/d)**2
  put(music,at,x,amp*(1-.15*i),(.32,-.43,.08)[i])
def sub(at,d,g):
 t=tab(d);y=sweep(t,37,145,.049)*np.exp(-t*2.15)+noise(t,36,106)*.4*np.exp(-t*3.1)
 put(sfx,at,y*dip(t,d),g)
def whoosh(center,d,g,sign=1):
 t=tab(d);k=(t/d-.5)*2;e=np.exp(-k*k*5.15)*dip(t,d)
 n=(noise(t,53,342)*.61+noise(t,492,1970)*.35+noise(t,2800,7210)*.161)*e
 for pan in (-.793,.793):put(sfx,center-d*.5,n*(.64+pan*k*sign),g,pan)
def gate(t):
 return min(1.,max(0.,(t-.1)*6))
chords={0:(38,[50,57,62,65,69]),1:(34,[50,53,58,62,65]),2:(41,[53,57,60,65,69]),3:(36,[48,55,60,64,67]),4:(31,[50,55,58,62,69]),5:(33,[52,57,61,64,69]),6:(30,[49,54,58,61,66]),7:(39,[51,55,58,63,67])}
sequence=[0,1,2,3,0,1,2,5,0,4,5,0,3,1,2,3,0,7,4,5,0,1,5,0,2,6,4,1,5,0]
for bar,id in enumerate(sequence):
 low,ns=chords[id];a=2*bar
 hush=bar in (16,17,18,24,25,26,27)
 festival=bar in (4,5,6,7,10,11,12,13,14,15,19,20,21,22,23)
 if bar<28:
  for j,n in enumerate(ns):note(a+.013*j,n,2.62,.021+.011*hush,(-1)**j*.493,'air')
  note(a,low,2.15,.06,0,'stack')
  if festival:
   for k,n in enumerate(ns[:4]):note(a+.009*k,n+(12 if k in [1,3]else 0),1.98,.027+.014*(k==2),-.44+.31*k,'stack')
  if hush:
   for i,k in enumerate([1,3,4,2]):note(a+.43*i,ns[k]+12,1.57,.053,(-1)**i*.58,'bronze')
   continue
 for j,k in enumerate([0,2,1,3,2,4,3,1]):
  if (j+bar)%9==6:continue
  at=a+j*.25
  note(at,ns[k],.241,.069 if j%3==0 else .045,(-1)**j*.29)
  if j%2==0:key(at,low+([0,12,0,7][j//2]),.33,.117 if j%4==0 else .076,0,'bass')
  if j%4 in [0,3]or(festival and j in [5]):kick(at,.19 if j%4 else .285)
  if j in (2,6):snare(at,.149)
  if bar>=2:hat(at,.024 if j!=7 else .084,.022 if not festival else .032,.35*(-1)**j)
  if festival and j%3==0:hat(at+.125,.017,.019,.26)
 for i in (0,3,7,10,13):
  at=a+.125*i
  if i in (0,10)and bar%4 in (2,3):note(at,low+12,.33,.084,.032,'stack')
  if bar in [3,8,11,15,20,23,28]and i>6:snare(at,.093*(i/13))
for start in [0,7,10.25,14.6,18.12,21.07,24.5,29.15,39.06,44.65,46.72,56.89]:crash(start,.071)
theme=[
(0,[69,74,77,81,79,77,72,74]),(4,[69,72,77,79,77,72,73,76]),
(8,[74,77,81,86,84,81,79,77]),(12,[76,77,81,79,76,73,69,73]),
(21,[74,77,81,86,84,81,79,77]),(25,[76,79,77,74,72,69,77,74]),
(29,[72,77,81,84,81,79,77,74]),(37,[64,69,73,76,77,81,84,86]),
(41,[82,81,79,77,76,73,76,81]),(45,[81,86,89,93,89,86,81,77]),
(56,[77,76,73,69,74,69,65,62])]
for st,mel in theme:
 for i,n in enumerate(mel):
  a=st+[.0,.35,.75,1.,1.75,2.25,2.5,3.25][i]
  length=[.387,.431,.22,.763,.511,.249,.731,1.13][i]
  if st in [37,41]:length*=.78
  note(a,n,length,.074 if st not in [0,4,56]else .061,.116*math.sin(i*.9),'stack')
  if i in [0,3,7]:note(a,n-12,length+.49,.048,-.244,'bronze')
  if st in [0,4,56]:guitar(a,n-12,.397,.026,.238)
for a,d,base in [(4.33,2.87,73.416),(14.54,3.48,54.98),(18.42,2.39,55.),(29.9,3.54,73.416),(39.,5.51,55.),(44.68,2.049,73.416)]:
 rise(a,d,base,.039)
# Bicycle ticks against spray. A high double-bell is the audible bookmark at both ends.
def pulse(start,d):
 t=tab(d)
 return np.sin(np.pi*t/d)**2
def bell(at,level):
 for i in (0,1):
  t=tab(1.36)
  a=S(t*1320)+.47*S(t*1921)+.284*S(t*2647)+.154*S(t*3916)
  put(sfx,at+.196*i,a*dip(t,1.36)*np.exp(-t*4.65),level*(1-.14*i),-.23+.392*i)
bell(.45,.103);bell(58.67,.122)
for start,d,back in [(0,7.635,False),(55.6,4.4,True)]:
 t=tab(d)
 f=np.clip((d-t)/.62,0,1) if not back else np.clip(t/1.25,0,1)
 for pan in (-.62,.62):
  y=noise(t,173,880)*.029+noise(t,654,3700)*.021+noise(t,2769,10919)*.014
  y*=f*(1.+.387*S(t*3.43)+.115*S(t*13.1))
  put(sfx,start,y,1.,pan)
 for at in np.arange(.0,d,.041):
  r=tab(.053);pitch=rng.uniform(1019,1476);z=(noise(r,680,4910)+S(r*pitch)*.73)*np.exp(-181*r)
  put(sfx,start+at,z,.021,.193)
 for at in rng.uniform(.0,d,round(d*38)):
  r=tab(.066)
  z=noise(r,590,6300)*np.exp(-59*r)
  if back and at<2.58:z=z[::-1]
  put(sfx,start+at,z,rng.uniform(.009,.043),rng.uniform(-.731,.731))
for stamp,sig,dur,g in [(3.19,-1,.538,.114),(4.71,1,.884,.084),(6.79,-1,.94,.162),(7.47,1,1.32,.151),(8.61,1,.64,.097),(10.25,-1,.886,.142),(14.6,1,.88,.161),(17.98,-1,.53,.124),(20.92,1,.76,.259),(22.74,-1,.586,.109),(24.5,1,.79,.184),(28.38,1,1.23,.179),(29.15,-1,.673,.155),(30.74,1,1.139,.138),(32.62,-1,.81,.138),(33.43,1,1.57,.134),(37.52,1,.947,.068),(39.01,-1,.756,.093),(42.18,-1,1.81,.158),(44.6,1,1.184,.158),(46.72,-1,.519,.184),(49.4,1,1.171,.104),(52.45,-1,.84,.164),(54.6,1,.68,.129),(55.27,-1,.87,.136),(56.88,1,.72,.129)]:
 whoosh(stamp,dur,g,sig)
for at,level in [(7.04,.38),(10.25,.22),(18.046,.437),(21,.426),(24.5,.243),(29.15,.264),(33.49,.25),(39.,.242),(42.87,.181),(44.64,.22),(46.729,.374),(49.5,.245),(52.5,.214),(54.626,.23),(56.9,.303)]:sub(at,1.94,level)
for at,ex in [(7.07,1.78),(18.025,1.386),(21.02,1.16),(46.728,.737),(56.9,.683)]:
 t=tab(ex)
 x=.84*noise(t,44,150)+.437*noise(t,265,1018)+.163*noise(t,2201,7543)
 x*=np.exp(-t*3.43/ex)*dip(t,ex)
 put(sfx,at,x,.215,.04)
 put(sfx,at+.044,x,.107,-.31)
 if at>17 and at<22:
  for i in range(95):
   q=rng.uniform(.0,2.51);s=tab(.159)
   z=(.63*noise(s,86,647)+.488*noise(s,1570,7651)+S(rng.uniform(380,860)*s))*np.exp(-s*rng.uniform(24,89))
   if q<.054:z*=.46
   put(sfx,at+q,z,.067/(1+q),rng.uniform(-.83,.83))
for start,dur in [(7.28,3.14),(14.59,3.41),(18.11,2.89),(40.4,4.25),(44.64,2.08)]:
 x=tab(dur)
 freq=np.linspace(142.,828.,len(x),dtype='f')
 whine=(S(146*x+129*x*x/dur)+.57*S(219*x+191*x*x/dur)+.273*noise(x,401,1620))
 put(sfx,start,whine*pulse(start,dur),.045)
for stamp in (8.63,9.12,10.81,11.32,12.14,22.77,23.16,36.45,37.04,47.33,48.18,49.5,50.24,55.83):
 whoosh(stamp,.301,.061)
# Lens rumble and radiant echoes; all sweeps are fictional action design, not a recording.
for a,d,n in [(33.391,11.31,36.71),(44.62,5.06,55.0)]:
 t=tab(d);env=pulse(a,d)
 low=env*(S(n*t+1.58*t*t/d)+.406*noise(t,37,101)+.29*S((2*n+1.08)*t))
 put(sfx,a,low,.125)
for kk in [0,1,2]:
 t=tab(2)
 x=np.exp2(2.7*t-kk);y=(S(137*x)+.243*S(274*x))*.044*np.sin(np.pi*t/2)**2
 put(sfx,44.691,y,.81,(-1)**kk*.312)
# The same impact wave folds inward as the Moon heals.
sample=sfx[round(20.91*rate):round(23.430*rate)][::-1].copy()
sfx[round(52.129*rate):round(52.129*rate)+len(sample)]+=.72*sample
# Gear ticks accelerate backwards. Three pitched overtones tumble down.
for i in range(20):
 at=49.63+2.876*((i+.1)/20)**.654
 t=tab(.121)
 tap=(.65*S(2013*t)+.38*S(4126*t)+noise(t,1040,5753))*np.exp(-t*77.)
 put(sfx,at,tap,.112,(-1)**i*.373)
for i,n in enumerate([86,81,79,77,74,69,65,64,62]):
 t=tab(.574);f=F(n)
 hit=(S(t*f)+.54*S(t*f*2.01))*np.exp(-t*6.65)*dip(t,.574)
 put(sfx,49.49+.347*i,hit[::-1],.07,(-1)**i*.473)
def ramp(lo,hi):return np.clip((dt-lo)/(hi-lo),0,1)
def notch(t1,t2,edge):return ramp(t1-edge,t1)*(1-ramp(t2,t2+edge))
duck=np.ones(N,'f')
events=[(.45,'bell'),(7.05,'launch'),(10.25,'atmosphere'),(18.043,'impact'),(21,'exit'),(24.5,'star'),(29.15,'rings'),(33.4,'shadow'),(44.65,'time fold'),(46.72,'light barrier'),(49.5,'dial'),(52.5,'rewind'),(54.637,'regolith restored'),(56.9,'sea'),(58.67,'bell returns')]
for a,desc in events:
 duck*=1.-.38*np.exp(-((dt-a-.042)/.161)**2)
duck*=1-.41*notch(33.4,35.9,.238)-.49*notch(49.39,53.75,.44)
music*=duck[:,None]
# Short, decorrelated chamber returns.
for delay,g in [(.042,.126),(.082,.083),(.108,.049),(.163,.033)]:
 n=round(rate*delay)
 music[n:]+=music[:-n,::-1]*g
fade=ramp(.0,.019)*(1-ramp(59.7,59.998))
music*=fade[:,None];sfx*=fade[:,None]
mix=music*.98+sfx*1.09
master=np.tanh(mix*1.64)*.795
def db(a):return round(float(20*np.log10(np.sqrt(np.mean(np.square(a)))+1e-11)),2)
def write(name,a):
 with wave.open(str(root/name),'wb') as f:
  f.setnchannels(2);f.setframerate(rate);f.setsampwidth(2);f.writeframes((32767*np.clip(a,-1,1)).astype('<i2').tobytes())
write('overtake.wav',master);write('music.wav',music);write('foley.wav',sfx)
records=[]
for a,desc in events:
 n=round(rate*a)
 records.append(dict(alias=desc,sample=n,second=a,dbfs_125ms_music_fx=[db(q[n:n+6000]) for q in (music,sfx)]))
stats=dict(track='Stars Under My Wheels',bpm=120,events=records,rate=rate,voice=False,rms=[db(q) for q in (master,music,sfx)],peak=float(np.abs(master).max()))
(root/'sound-events.json').write_text(json.dumps(stats,indent=2))
print(stats)
