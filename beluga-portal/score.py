"""《折返光》 / Spectral Return. 18 bars in D minor. 120 BPM, 4/4, 48 kHz stereo.
No sampled material. Compose and synthesize as floating-point stems; stereo render in ~1 minute.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,oaconvolve,sawtooth
from scipy.ndimage import maximum_filter1d
from scipy.io.wavfile import write
import math, os
os.chdir(Path(__file__).resolve().parent)
R=48000; N=36*R; tau=math.tau
rng=np.random.default_rng(771961)
rngf=lambda:rng.uniform(-1,1)
white=lambda x:rng.normal(0,1,len(x))
hz=lambda m:440.*2**((m-69)/12)
sec=lambda d: np.arange(int(round(R*d)))/R
def filt(x,f,k='lowpass',grade=2):
 return sosfilt(butter(grade,f,k,fs=R,output='sos'),x,axis=0)
def bp(x,l,h):
 y=filt(x,[l,h],'bandpass')
 return y/(np.sqrt((y*y).mean())+1e-9)
def env(t,a,r,p=1):
 return np.minimum(1,t/max(a,1e-5))**p*np.minimum(1,np.maximum(0,t[-1]-t)/r)**p
def osc(p):return np.sin(tau*p)
def shift(x,s):
 d=int(round(R*s))
 return np.concatenate([np.zeros_like(x[:d]),x[:-d]]) if d>0 else x
music,pulse,scene,dry,echo,wet=np.zeros((6,N,2))
def send(bus,x,s,g,pan=0,v=0,e=0):
 a=round(R*s);i=max(0,-a);b=min(N,a+len(x));a=max(0,a)
 if a>=b:return
 u=x[i:i+b-a]*g
 if u.ndim==1:
  u=np.outer(u,[math.sqrt(1-pan),math.sqrt(1+pan)])
 bus[a:b]+=u
 if v: wet[a:b]+=u*v
 if e: echo[a:b]+=u*e
def metal(at,n,g,d=2.7,pan=0):
 t=sec(d);f=hz(n)
 # inharmonic bar with a soft felt transient and paired string detuning
 p=t*f+.00052*f*(1-np.exp(-38*t))
 x=(.70*osc(p)+.20*osc(1.00183*p))*np.exp(-2.25*t)
 for a,w,h in ((2.006,.27,3.1),(3.009,.095,5.9),(4.145,.103,6.6),(6.293,.064,13),(8.571,.034,21)):
  x+=w*osc(a*p)*np.exp(-h*t)
 x+=.047*bp(white(t),2050,4820)*np.exp(-79*t)
 send(music,x*env(t,.0018,.24),at,g,pan,.32,.41)
def chord(at,notes,d,g,brilliance=0):
 t=sec(d)
 for i,n in enumerate(notes):
  f=hz(n);vib=rng.random()
  for channel in (-1,1):
   p=t*f+(.0026*channel+.0011*rngf())*t*f+.009*osc(t*4.4+vib)+rng.random()
   x=0
   for k in range(1,13):
    x+=osc(k*p)/(k**(1.43-.24*brilliance))*(.8+.2*osc(t*.18*k+vib))
   low=osc(.5*p)*(0.19 if i<2 else 0)
   val=env(t,.33 if not brilliance else .087,.63,1.3)*(.78+.22*osc(t*.39+vib))
   send(music,(x+low)*val,at,g*(1.1-.05*i),channel*.69,.32)
def melody(at,n,d,g,glide=0):
 t=sec(d+.42);f=hz(n)
 for c in (-1,0,1):
  phase=(f*(t*(1+.0029*c)+.047*(1-np.exp(-t/.047))*(2**(glide/12)-1))+.021*osc(4.88*t)*np.minimum(1,t*5)+.18*c)
  x=osc(phase)+.304*osc(2*phase+.065)+.23*osc(3*phase)+.08*osc(4*phase)+.061*osc(5*phase)
  x+=.07*osc(phase*7)*(1-np.minimum(1,t/.31))
  x+=.61*osc(.5*phase+.016)
  send(music,x*env(t,.044,.44,1.5),at,g*.423,c*.73,.37,.24)
def arp(at,n,g,k):
 t=sec(.52)
 x=0
 for o in (0,1):
  p=t*hz(n)*(1+o*.0031)
  x+=.46*osc(p+.122*osc(p*2)*np.exp(-22*t))+.151*osc(p*2)+.073*osc(p*3)
 send(pulse,x*env(t,.002,.195)*np.exp(-(8+2.1*k)*t),at,g,.61*math.sin(1.83*at),.12,.28)
def bass(at,n,d,g):
 t=sec(d);f=hz(n);p=t*f+.004*f*(1-np.exp(-62*t))
 s=osc(p)+.302*osc(2*p)+.091*osc(3*p+.02)
 s+=.14*osc(4*p+.02)+.06*osc(5*p-.14)+.04*osc(6*p+.1)*np.exp(-10*t)
 send(pulse,np.tanh(s*1.45)*env(t,.011,min(.084,d*.36)),at,g)
def kick(at,g):
 t=sec(.49);p=47*t+122*.019*(1-np.exp(-t/.019))+29*.054*(1-np.exp(-t/.054))
 body=(osc(p)+.152*osc(2*p)*np.exp(-t*28))*np.exp(-t*7.48)
 body+=.215*bp(white(t),930,5200)*np.exp(-t*291)
 send(dry,np.tanh(1.85*body)*env(t,.00058,.127),at,g)
def snare(at,g,pitch=1.):
 t=sec(.39);n=white(t)
 x=(.63*osc(pitch*(t*183+.325*(1.-np.exp(-t*53))))+.22*osc(336*t))*np.exp(-t*19.)
 x+=.372*bp(n,1260,8900)*np.exp(-t*15.5)+.27*bp(n,269,2460)*np.exp(-t*12)
 for d in [0,.008,.017,.024]:x+=shift(.205*bp(white(t),626,4550)*np.exp(-t*190),d)
 send(dry,np.tanh(x*1.24)*env(t,.00078,.104),at,g,.07,.15)
def hat(at,g,d=.065):
 t=sec(d*2.25);p=white(t)
 x=bp(p,6323,13801)+.24*bp(p,4351,6600)
 send(dry,x*env(t,.00049,d*.32)*np.exp(-t*2.72/d),at,g,.4*rngf(),.048)
def shiver(at,d,g):
 t=sec(d)
 for c in (-1,1):
  x=bp(white(t),3820,17290)+.73*bp(white(t),933,8160)
  send(scene,x*np.exp(-3.6*t/d)*env(t,.007,.29),at,g*.55,c*.94,.144)
def dive(at,d,g,n=26):
 t=sec(d);p=hz(n)*t+2.4*(1-np.exp(-17*t))+.62*(1-np.exp(-2.79*t))
 x=osc(p)+.29*osc(2*p)*np.exp(-.9*t)+.2*bp(white(t),68,186)*np.exp(-2*t)
 send(scene,x*env(t,.006,.32)*np.exp(-2.4*t/d),at,g,0,.054)
def fly(at,d,g,way=1):
 t=sec(d);u=t/d;v=np.tanh((u-.5)*9)*way
 for c in (-1,1):
  low=bp(white(t),122,625);mid=bp(white(t),666,2350);hi=bp(white(t),3900,9400)
  e=np.exp(-abs((u-.5)*7)**1.39)*env(t,.04,.14)
  p=1560*t-298*d*np.log(np.cosh(9*(u-.5)))/9
  x=low*.87+mid*(.41+.24*e)+.152*hi+.29*osc(p)*e+.43*osc(p*.116)*e
  send(scene,e*x*(1+.88*v*c),at-d*.5,.68*g,c*.93,.10)
def fold(at,flip=False):
 # Sliding overtones and air converge on the aperture, then release.
 d=2.83;t=sec(d);u=t/d;rise=(1-np.cos(np.pi*u))*.5
 for c in (-1,1):
  n=white(t);x=0.
  for i in range(6):
   v=(i+u*2.34+(.122*c))%6
   f=32.63*2**v
   p=np.cumsum(f)/R
   x+=osc(p+.36*c)*np.sin(np.pi*v/6)**3
  x=.26*x+.48*bp(n,193,640)+.39*bp(n,1521,7598)*rise
  x=env(t,.25,.08)*x*rise**1.5*(.78+.225*osc(6*t+2*t*t))
  send(scene,x,at-d-.077,.093,c*.91,.112)
 t=sec(1.33);n=white(t)
 x=bp(n,67,305)*.506+bp(n,1090,5311)*.45+.43*osc(np.cumsum(740*np.exp(-3*t))/R)
 send(scene,x*env(t,.012,.22)*np.exp(-3.1*t),at,.15,.2,.33)
 shiver(at,1.25,.049);dive(at,1.75,.179,26 if flip else 29)

# 18 measures, each 2 seconds; D minor with open fifths, the portal resolves to F major.
harmony=[
(26,[50,57,60,65,76]),(22,[46,53,57,62,69]),(29,[53,57,60,65,72]),(24,[48,55,62,64,67]),
(26,[50,57,60,65,69]),(22,[46,53,57,62,65]),(31,[55,58,62,65,69]),(21,[45,52,57,61,64]),(21,[45,52,58,61,69]),
(29,[53,60,65,69,76]),(24,[48,55,60,64,67]),(22,[46,53,57,62,69]),(26,[50,57,60,65,69]),
(29,[53,60,65,69,72]),(24,[48,55,62,64,67]),(22,[46,53,57,62,65]),(21,[45,52,58,61,64]),(26,[50,57,62,65,76])]
kicks=[]
for bar,(root,notes) in enumerate(harmony):
 a=bar*2;bright=bar in (2,3,4,5,6,9,10,12,13,14,15,17)
 chord(a-.14,notes,2.72,.037 if bright else .031,bright)
 if bar not in (8,16):
  bass(a,root,1.945,.238 if bright else .189)
 else:
  bass(a,root,.84,.164)
 if bar not in (0,8,11,16,17):
  for i,k in enumerate([0,2,1,3,0,2,4,3]):
   arp(a+.25*i,notes[k]+(12 if i in (0,2,4) else 0),(.125 if bright else .066)*[1,.65,.82,.81,.97,.64,.75,.71][i],i%2)
 if bright:
  for i in [0,1,3,4,6,7]:
   bass(a+i*.25,root+12,.146 if i%2 else .211,.087)
 if bar in (0,1,11,17):hits=[0]
 elif bar in (7,16):hits=[0,.5,.75,1,1.375]
 elif bar==8:hits=[0,.25,.50]
 elif bar in (9,10,12,13,14,15):hits=[0,.75,1.,1.75]
 else:hits=[0,.5,1,1.5]
 for h in hits:
  if a+h>34.02:continue
  kick(a+h,.53 if h==0 else .397);kicks.append(a+h)
 if bright or bar==7:
  for i in (1,3):
   snare(a+.5*i,.256 if bar>8 else .197)
  for i in range(16):
   if i%2 and bar in (2,3,5,9,12):continue
   hat(a+.125*i+.004*(i%2),(.034 if i%4==2 else .017)*(1+.15*rngf()),.126 if i%4==2 else .057)
 if bar in (7,16) or bar==8:
  for i in range(8 if bar==8 else 16):
   if i%2 and bar!=8 and i<8:continue
   snare(a+i*.125,.058+.0058*i,1+i*.024)
 if bar in (11,17):
  metal(a,notes[-1],.146,2.7,-.3)
 if bar in (0,2,4,5,7,9,12,13,16):shiver(a,1.66,.043)
# Return motif: D - A - E - F. The second pickup is expanded over the black hole.
hook=[(0,74,1),(1.5,69,.67),(2,76,.67),(3,77,1),(4,72,1),(5,69,.68),(6,67,.82),(7,64,.86),
 (8,74,1),(9.5,69,.61),(10,76,.74),(11,77,1.1),(12.5,72,.7),(13.5,69,.75),
 (14,74,1),(15,77,.64),(15.5,81,.64),(16,79,.72),(17,76,.64),(18,74,1),
 (20,77,.85),(21.5,81,.65),(22,84,.61),(23,81,.66),(24,82,.76),(25,79,.6),(26,74,.8),
 (28,73,1),(29,76,.65),(30,81,.68),(31,85,.67),(32,88,.58),(34,76,.54),
 (36,81,1),(37.5,77,.8),(38,84,.69),(39,86,1),(40,84,.88),(41.5,79,.72),(42,76,.84),(43,74,.7),
 (44,77,.88),(45.5,72,.71),(46,69,.6),(47,65,.82),(48,74,1),(49.5,69,.72),(50,76,.63),(51,77,.89),
 (52,81,1),(53,84,.67),(54,86,.67),(55,88,.8),(56,84,.9),(57,79,.63),(58,76,.75),(59,72,.72),
 (60,74,.9),(61,77,.68),(62,81,.62),(63,86,.81),(64,85,.71),(65,81,.59),(66,76,.62),(67,73,.84),
 (68,74,1),(70,81,.79),(71,86,.48)]
for i,(beat,n,v) in enumerate(hook):
 s=beat*.5
 metal(s,n,v*(.133 if beat<36 else .124),pan=.29*math.sin(beat*1.4))
 if 8<=beat<32 or 36<=beat<44 or 48<=beat<66:
  dt=(hook[i+1][0]-beat)*.5
  melody(s,n-12,dt-.033,.117*v,-.36 if beat in (8,20,36,39,48,60) else .0)
for a,g in [(0,.151),(6,.118),(10,.139),(14,.106),(18,.19),(22,.106),(24,.108),(26,.126),(32,.108),(34,.092)]:dive(a,1.89,g)
# Timed pressure signatures: each structure crosses the front of the car at z = 0.
gate_times=[]
for k in range(28):
 t=(math.sqrt(82**2+4*1.216*(87+187*k))-82)/(2*1.216)
 if t>36:break
 if 22<=t<24:continue
 gate_times.append(round(t,6))
 fly(t,.58,.046 if t<12 or t>18 else .027,1 if k%2 else -1)
for a,d,g in [(6,.82,.068),(8,.52,.083),(9,.43,.072),(10,.69,.085),(12.35,2.3,.058),(14,1.12,.069),(18,1.34,.077),(22,1.1,.066),(24,.54,.079),(26,.82,.079),(30.48,1.82,.064),(32,1.11,.063)]:fly(a,d,g)
for k in range(13):hat(7.98+k*.08,.034,.054)
fold(17.0);fold(35.0,True)
# Phase-balanced sub, tempo sidechain and two stereo return buses.
g=np.ones(N)
for s in kicks:
 i=round(R*s);t=sec(min(36.-s,.38))
 g[i:i+len(t)]*=1.-.71*(1-np.exp(-t/.0021))*np.exp(-t/.093)
music*=((.47+.53*g)[:,None]);pulse*=g[:,None]
for i in range(1,6):
 echoReturn=shift(echo[:,::-1] if i%2 else echo,.375*i)*.56**i
 music+=echoReturn;wet+=echoReturn*.36
t=sec(4.);room=np.zeros_like(wet)
for c in (0,1):
 h=filt(white(t),[245,6520],'bandpass')*np.exp(-1.96*t)*env(t,.034,.4)
 h=.855*h/np.sqrt((h*h).sum())
 for pos,gain in ((.018,.23),(.047,.18),(.085,.13)):h[round(R*(pos+c*.003))]+=gain
 room[:,c]=oaconvolve(h,wet[:,c]+.21*wet[:,1-c],mode='full')[:N]
mix=filt(dry+music+pulse+scene+room,27,'highpass')
mix=np.tanh(1.18*mix)
peak=maximum_filter1d(np.max(abs(mix),axis=1),int(.106*R))
reduction=np.minimum(1,.79/(peak+1e-9))
mix*=np.clip(filt(reduction,26,grade=1),0,1)[:,None]
master=env(sec(36.),.0015,.308)*np.linspace(.99,1,N)
mix=mix*master[:,None]
print('gates',gate_times,'rms db',20*np.log10(np.mean(mix*mix)**.5),'peak',20*np.log10(abs(mix).max()))
write('return.wav',R,mix.astype(np.float32))
