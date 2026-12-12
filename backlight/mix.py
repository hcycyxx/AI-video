from sheet import D as dialog
import numpy as np, math, scipy.io.wavfile as wf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from functools import lru_cache as cached
R=np.random.default_rng(7721)
sr=48000
N=120*sr;D=np.float32;pi=np.pi;w=2*np.pi
sig=lambda n: np.arange(n,dtype=D)/sr
def tt(length):return sig(round(length*sr))
sin=np.sin
def smooth(x):
 y=np.clip(x,0,1);return y*y*(3-2*y)
def env(t,a=.007,r=.073):return smooth(t/a)*smooth((t[-1]-t)/r)
def mx():return np.zeros((N,2),dtype=D)
def hz(n):return 440*2**((n-69)/12)
def db(x):return round(20*np.log10(max(1e-10,x)),2)
def nr(x,level=1):
 return x*(level/max(.00001,x.std()))
def fil(x,fc,b='low',n=2):
 return sosfilt(butter(n,fc,b,fs=sr,output='sos'),x,axis=0).astype(D)
def hifi(d,h=92,l=15000):return fil(fil(d,h,'high'),l)
def noi(t):return R.normal(0,1,t.shape).astype(D)
def put(M,d,at,g=1,pan=0):
 i=round(at*sr)
 if i>=N:return
 if i<0:d=d[-i:];i=0
 n=min(len(d),N-i)
 if n<=0:return
 M[i:i+n,0]+=d[:n]*(g*math.sqrt(1-pan))
 M[i:i+n,1]+=d[:n]*(g*math.sqrt(1+pan))
def echo(a,room=2.75,hp=370,lp=6300):
 t=tt(room)
 out=mx()
 for c in [0,1]:
  r=nr(hifi(noi(t),hp,lp))*np.exp(-5.7*t/room)*smooth((t-.015)/.042)
  r/=np.linalg.norm(r)
  out[:,c]=fftconvolve(a[:,c],r,mode='full')[:N]
 return out
V=mx();music=mx();fx=mx();amb=mx();rev=mx();duck=np.ones(N,D)
for i,(at,end,station,txt) in enumerate(dialog):
 f={4:'alt4b',13:'alt13c',19:'alt19b'}.get(i,i);r,d=wf.read('sound/'+str(f)+'.wav')
 cuts={4:(1.918,2.292),1:(2.18,2.5)}
 if i in cuts:
  a,b=cuts[i];d=np.r_[d[:int(a*r)],d[int(b*r):]]
 idx=np.flatnonzero(abs(d)>.003)
 d=d[max(0,int(idx[0]-.036*r)):int(idx[-1]+.066*r)]
 ratio=min((end-at-.026)/(len(d)/r),(1.101 if station else 1.059))
 d=resample_poly(d,int(2000*ratio),1000)
 t=sig(len(d));d*=env(t,.007,.027)
 if station:
  d=nr(hifi(d,318,4800));d=.83*np.tanh(d*.48)+.17*d
  d=fil(d,4350)
  d+=nr(hifi(noi(t),560,4393),.014)*env(t,.013,.04)
 else:
  d=nr(hifi(d,108,11100));d+=.08*fil(d,1228,'high')
  d=.71*np.tanh(.45*d)+.183*d
 d=nr(d,.118 if station else .132)
 d=np.tanh(1.02*d)
 put(V,d,at,1.05)
 for j in range(2):
  p=[-.88,.88][j]
  if station:put(fx,d,at+.09+j*.062,.046,p)
  else:put(rev,d,at+.04+j*.033,.066,p)
  put(amb,d,at+.246+j*.06,.019,p)
 a=max(0,int((at-.26)*sr));b=min(N,int((at+t[-1]+.41)*sr));e=env(sig(b-a),.295,.417)
 duck[a:b]=np.minimum(duck[a:b],1-.489*e)
 print(i,txt,round(at,2),round(at+t[-1],3),round(ratio,3),flush=True)
@cached(260)
def tone(m,d,kind,det=0):
 f=hz(m+det*.01);t=tt(d);p=w*f*t
 if kind=='arc':
  a=sin(p)*.54+.3*sin(1.997*p)+.18*sin(p*3.003)+.17*sin(p*4.001)+.091*sin(p*5.00)+.062*sin(p*6.013)
  return np.tanh(a*1.4)*env(t,.061,min(.4,d*.41))
 if kind=='pad' or kind=='brass':
  # independently phase-drifting saw chorus, soft upper harmonic canopy
  v=sin(t*19.1)*.32*smooth(t*.72)
  a=np.zeros(len(t),D);br=kind=='brass'
  for q in [1.0021,.9977,1]:
   q0=p*q+(.21 if q<1 else -.11)+v
   for n in range(1,12 if br else 6):
    a+=sin(n*q0+sin(t*(3+n))*.057)*((1 if n%2 else .84)/(n**(1.07 if br else 1.46)))
  x=np.tanh(a*.49)
  return x*(.78+.21*sin(t*3.86))*env(t,min(.45,d*.39) if br else min(1.16,d*.39),min(.84,d*.47))
 if kind=='sub':
  return np.tanh(1.4*sin(p)+.44*sin(p*2)+.145*sin(p*3))*env(t,.04,min(.52,d*.38))
 if kind=='arpeggio':
  return (sin(p+.21*np.exp(-14*t))+sin(p*2.01)*.31+sin(p*3.96)*.09+sin(p*7)*np.exp(-23*t)*.19)*np.exp(-4.8*t)*env(t,.011,.079)
 if kind=='bass':
  y=sin(p)+sin(p*2)*.31+sin(p*3)*.22+sin(p*4)*.17
  return np.tanh(y*1.24)*np.exp(-6*t)*env(t,.006,.081)
 if kind=='bells':
  return sum(sin(p*k)*v*np.exp(-r*t) for k,v,r in [(1,.79,1.4),(2.006,.27,2.3),(2.805,.18,3.1),(4.514,.071,4.5)])*env(t,.006,.146)
 if kind=='pike':
  return (sin(p)+.31*sin(p*2.01)+.22*sin(p*3.01))*np.exp(-6.5*t)*env(t,.027,.091)
def n(at,m,g,d=1,kind='arpeggio',p=0,e=.23,det=0):
 x=tone(m,d,kind,det);put(music,x,at,g,p)
 if e>0:put(rev,x,at+.018,g*e,p*.7);put(amb,x,at+.265,g*e*.65,-p*.43)
def chord(at,d,lo,notes,pwr,q=.7):
 n(at,lo,pwr*.72,d+.29,'sub',.0,.048)
 n(at,lo+12,pwr*.36,d+.61,'pad',-.31,.3)
 for i,m in enumerate(notes):
  pan=[-.71,.27,.69,-.54,.5,.78][i]
  n(at+.02*i,m,pwr*.49*q,d+.91,'pad',pan,.55)
  n(at+.097+.011*i,m+12,pwr*.193*q,d+.66,'pad',-pan,.85,4)
def lead(at,d,m,power):
 n(at,m,power,d,'brass',.1,.74)
 n(at+.012,m+12,power*.36,d-.04,'arc',-.43,.82)
 n(at+.026,m,power*.52,d,'brass',.46,.71,8)
def hit(at,m=26,g=1,deep=False):
 t=tt(3.2 if deep else 1.23);F=hz(m)
 p=w*F*t+(1-np.exp(-32*t))*16+.22*sin(21*t)*np.exp(-.8*t)
 a=(.65*sin(p)+.28*sin(p*2)+.13*sin(p*3.041))*np.exp(-t*(1.89 if deep else 6.9))*env(t,.002,.1)
 put(fx,a,at,.27*g)
 v=nr(hifi(noi(t),65,280))*np.exp(-t*(4.8 if deep else 14))*env(t,.005,.13); put(fx,v,at,.052*g)
 if deep:
  for p in [-.69,.69]:
   v=nr(hifi(noi(t),72,480))*np.exp(-t*2.6)*env(t,.015,.44);put(rev,v,at,.057*g,p)
   v=nr(hifi(noi(t),1730,7650))*np.exp(-t*8.5)*env(t,.002,.1);put(fx,v,at,.031*g,p)
def clap(at,g,p=0):
 t=tt(.51);h=nr(hifi(noi(t),470,5900));x=sin(w*176*t+.74*(1-np.exp(-57*t)))*np.exp(-24*t)+h*.48*np.exp(-14*t)
 x*=env(t,.003,.12);put(fx,x,at,g*.09,p);put(rev,x,at,g*.049,p)
def tick(at,g,p,hz=5160):
 t=tt(.16);d=nr(hifi(noi(t),hz,14690))*np.exp(-46*t)*env(t,.001,.036);put(fx,d,at,.032*g,p)
def sonar(at,ms,g=.7,p=.33):
 for i,m in enumerate(ms):
  t=tt(.276);a=(sin(t*w*hz(m))+.27*sin(t*w*hz(m)*2))*np.exp(-23*t)*env(t,.002,.034)
  put(fx,a,at+i*.086,.079*g,p);put(rev,a,at+i*.086,.038*g,p)
def rise(at,pre,post,g,p=0,up=True):
 t=tt(pre+post);e=env(t,pre,post)**1.6
 a=nr(hifi(noi(t),54,641))*.48+nr(hifi(noi(t),932,7819))*.26
 s=1 if up else -1
 x=smooth(t/(t[-1]-.03));y=sin(55*w*t+.19+np.cumsum((62+148*x)*s*w/sr))*.4
 a+=y
 z=np.sin(w*49*t+.42*sin(8*t))+np.sin(w*96*t)
 a=a*e+z*.23*e**1.42
 put(fx,a,at-pre,g*.083,p);put(rev,a,at-pre,g*.044,-p)
def hiss(at,d,g):
 t=tt(d);x=nr(hifi(noi(t),410,4800))*(.6+.4*sin(t*79))*env(t,.007,.063)
 put(fx,x,at,.034*g);put(fx,x,at,.008*g,.82)
# Low engine sound and moving air A/B
for i in range(12):
 t=tt(14);wind=nr(hifi(noi(t),33,133))*.0091+nr(hifi(noi(t),804,3914))*.0014
 put(amb,wind*env(t,4,4),10*i-4,1,(-1)**i*.52)
for at in [.3,43.86,99.37]:
 hiss(at,.17,1.06);sonar(at-.09,[88,81],.56,-.34)
for at in [7.2,47.85,104.38]:hiss(at-.14,.23,.64);sonar(at-.015,[75],.51,.3)
# initial solar wake / Astra
for at,sd,r,ns,p in [(0,8,26,[45,50,52,57],.079),(8,4,26,[45,50,53,64],.13),(12,4,22,[46,53,57,60],.11),(16,4,29,[48,53,57,65],.09),(20,2,24,[48,55,62,64],.117),(22,4,26,[45,50,52,53,62],.098),(26,4,29,[45,48,53,60],.086),(30,4,22,[46,53,57,60],.099),(34,4,26,[50,57,64,65],.116),(38,2,24,[43,48,55,62],.119),(40,4,29,[48,53,57,60],.062),(44,4,22,[46,53,57,62],.069),(48,4,26,[45,50,53,60],.106),(52,2,24,[43,48,55,62],.11),(54,4,31,[46,53,55,62],.104),(58,2,22,[41,46,53,60],.115),(60,2,24,[43,48,55,62],.112),(62,2,33,[45,52,57,62],.106),(64,4,26,[45,50,53,64],.134),(68,4,22,[46,53,57,62],.131),(72,4,29,[53,57,60,67],.112),(76,4,24,[43,48,55,62],.113),(80,2,31,[46,50,55,62],.116),(82,1.8,33,[45,52,57,61],.119),(88,4,22,[41,46,53,57,62],.148),(92,4,29,[48,53,57,60,67],.159),(96,2,24,[43,48,55,60,64],.143),(98,2,26,[45,50,53,57,64],.135),(100,4.4,22,[46,53,57,62],.083),(104.5,3.5,26,[45,50,53,64],.112),(108,4,29,[48,53,57,65],.104),(112,2,24,[43,48,55,60],.101),(114,6,26,[45,50,57,64,65],.101)]:
 chord(at,sd,r,ns,p)
for at in [.01,8,22,30,48,54,64,72,80,88,92,96,104.5,114]:hit(at,26,.71 if at not in [8,64,88,114] else 1.12,True)
for at,m,d,v in [(1,38,5.7,.042),(8,38,3.86,.066),(10.5,57,1.66,.045),(12,53,1.62,.069),(13.5,52,2,.043),(15,50,2.5,.054),(22,38,3.9,.044),(25,45,1.47,.072),(26,48,3.66,.049),(34,45,2.11,.054),(36,50,2.49,.053),(40,53,3.24,.033),(43.87,50,3.9,.039),(64,50,3.61,.068),(67.6,53,2.65,.062),(70,57,2.17,.052),(72,53,3.44,.068),(75.5,52,2.82,.062),(78,55,1.92,.052),(80,58,2.21,.059),(82,57,1.89,.072),(88,53,2.53,.078),(90,57,1.91,.077),(91.51,60,1.14,.073),(92,65,2.71,.080),(94.5,64,1.51,.073),(95.6,60,2.53,.079),(98,62,2.27,.068),(100,57,2.64,.047),(103.18,53,1.6,.035),(114,50,4.1,.079)]:lead(at,d,m,v)
# Rolling bass and interlocking short, stereo, tonal impulses
for at,stop,notes,g,mode in [(8,21.87,[50,57,62,64,65,64,62,57],.039,0),(30,40,[50,62,53,57,65,60,64,57],.041,1),(48,53.88,[50,53,62,57,65,64,60,57],.048,1),(54,63.8,[43,50,58,53,62,58,57,53],.055,1),(64,72,[50,57,53,57,62,65,64,57],.056,1),(72,80,[53,60,57,65,60,67,64,57],.053,1),(80,83.94,[55,62,58,62,67,69,67,62],.065,1),(88,99.92,[53,57,60,65,67,65,60,57],.066,1),(104.5,113.97,[50,57,62,65,64,60,57,53],.048,1)]:
 for i in range(round((stop-at)*4)):
  u=at+i*.25;f=notes[i%8];pp=sin(i*1.64)*.68
  if i%8!=6 or mode:
   n(u,f,g*(.82+.18*(-1)**i),.79,'arpeggio',pp,.61)
  if mode and i%4 in [1,3]:
   n(u+.125,f+12,g*.33,.42,'pike',-pp,.67)
  if i%8 in [0,3,6]:
   if u<12:r=26
   elif u<16:r=22
   elif u<22:r=29
   elif u<34:r=22
   elif u<54:r=26
   elif u<60:r=31
   elif u<64:r=24
   elif u<68:r=26
   elif u<72:r=22
   elif u<76:r=29
   elif u<80:r=24
   elif u<84:r=31
   elif u<92:r=22
   elif u<96:r=29
   elif u<98:r=24
   else:r=26
   n(u,r+12,g*1.25,.34,'bass',pp*.19,.15)
  if mode:
   if i%4==0:hit(u,31,.49+.19*(u>=88))
   if i%8==4:clap(u,.52,-.26)
   tick(u+.005,.26+.19*(i%2),pp)
for at,m,a in [(.31,74,.035),(2,69,.032),(4.25,65,.053),(5,72,.038),(7.52,69,.041),(8.5,74,.11),(10.5,69,.09),(12,65,.071),(14.5,69,.045),(16,72,.065),(18,76,.047),(20.5,79,.051),(22,74,.082),(24,65,.063),(25,69,.081),(26,72,.058),(28.75,69,.047),(34,74,.066),(36,69,.065),(40.71,65,.086),(42.6,69,.061),(43.67,74,.119),(48,62,.097),(50,69,.061),(54.5,70,.068),(58,65,.057),(62,69,.077),(64,74,.109),(68,77,.108),(70,81,.053),(72,72,.081),(74,65,.061),(76,67,.056),(80,70,.092),(81,74,.067),(82,76,.048),(84,69,.034),(87.96,74,.128),(88.5,77,.09),(89.75,81,.074),(90,74,.079),(91.6,72,.082),(92,77,.11),(93.48,84,.076),(94.65,81,.055),(95.5,79,.067),(96,76,.068),(97.75,72,.052),(98,74,.091),(100,69,.068),(102,65,.063),(104.5,62,.058),(108,69,.091),(111,72,.072),(114,74,.122),(116,69,.072),(117,65,.057),(119,74,.057)]:
 n(at,m,a,3.1,'bells',.37*sin(at*1.63),.79)
# UI and spatial sound design
for at,g in [(4,.41),(8,1),(8.91,.53),(16.2,.4),(22,1.38),(30,.83),(36,.38),(40,.8),(42.95,.91),(48,.89),(49.63,.42),(51.92,.64),(54,.89),(57.7,.56),(59.76,.62),(62.33,.62),(64,1.15),(66.35,.68),(68.3,.68),(70.77,.79),(72,.95),(73.42,.74),(75.83,.5),(79.53,.83),(83.89,1.28),(88,1.12),(91.1,.75),(95.1,.71),(99.05,.63),(104.53,.84),(108.4,.42),(114,1.02)]:
 rise(at,1.82 if at in [22,64,84,88,114] else .82,.87,g,.36*sin(at*1.7),at not in [30,40,48,54])
for at,tune in [(7.6,[74,81]),(20.25,[81,84,86]),(34,[81,86]),(40,[76]),(49.71,[79,86]),(50.5,[79,86]),(51.2,[79,86]),(57.63,[69,62,57]),(59.73,[72,67]),(62.87,[74,81,86]),(68.29,[74,76]),(73.7,[86,81]),(77.76,[74,81]),(87.74,[74]),(104.67,[86,81]),(114,[74,81])]:
 sonar(at,tune,.72,.43*sin(at*1.31))
for j in range(57):
 tick(105.75+R.random()*6.03,R.uniform(.15,.68),R.uniform(-.61,.19),1346)
for i in range(27):
 t=tt(.47);at=64+3.29*R.random();a=nr(hifi(noi(t),92,422))*np.exp(-33*t)+.5*sin(t*w*(201+i%4*129))*np.exp(-14*t)
 put(fx,a*env(t,.002,.03),at,.031,R.uniform(-.86,.76))
for i in range(58):
 at=77+6*R.random();n(at,int(R.choice([69,72,74,81,86,93])),.013,.83,'arpeggio',R.uniform(-.77,.85),.79)
# final collage
print('mix',flush=True)
A=echo(rev,3.87,275,7288)
music+=A*.61
amb+=echo(amb,2.21,235,4162)*.51
T=tt(120)
duck*=1-.79*smooth((T-83.73)/.45)*smooth((87.99-T)/.64)
bg=(music+amb)*duck[:,None]+fx*duck[:,None]**.55
O=V+bg
O*=env(T,.064,.715)[:,None]
O=np.tanh(O*1.63)*.923
print('levels',[(db(x.std()),db(np.abs(x).max())) for x in [V,music,amb,fx,bg,O]])
wf.write('sound/mix.wav',sr,O.astype(D))
