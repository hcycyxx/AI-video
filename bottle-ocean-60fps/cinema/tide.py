"""Tidekeeper • a small original cue in B flat for the glass bottle film.
Dry music box, muted mallets, three bowed-string voices, brush wind and generated surf.
All sources synthesized directly here, no libraries of prerecorded sounds or sampled music.
"""
import numpy as np
from scipy import signal as ss
from scipy.io import wavfile
import math
sr=48000; N=sr*60
rng=np.random.default_rng(421103); r=rng.uniform
pi=np.pi;sin=np.sin;exp=np.exp
def sec(n):return np.arange(round(n*sr))/sr
def hz(m):return 440*2**((m-69)/12)
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def noise(d,lo=0,hi=22000,n=2):
 y=rng.normal(size=round(d*sr))
 norm=ss.butter(n,[lo,hi] if lo else hi,btype='bandpass' if lo else 'lowpass',fs=sr,output='sos')
 y=ss.sosfilt(norm,y);return y/(np.std(y)+1e-8)
music=np.zeros((2,N),np.float64);bg=np.zeros_like(music);wet=np.zeros_like(music)
def put(t,data,gain=1,pan=0,track=music,rv=.3):
 i=round(t*sr);l=min(N-i,len(data)); p=max(0,-i);i=max(i,0)
 if l-p<=0:return
 data=data[p:l]
 theta=(pan+1)*pi/4
 for ch,n in enumerate([np.cos(theta),np.sin(theta)]):
  track[ch,i:i+len(data)]+=data*gain*n
  if rv>0:wet[ch,i:i+len(data)]+=data*gain*n*rv
def tail(t,d,e=.1):return 1-smooth(t,d-e,d)
def mallet(start,m,v=.1,pan=0,spirit='felt',hold=1):
 d=3.6*hold;t=sec(d);f=hz(m)*(1+r(-.0008,.0008))
 spec={
 'felt':((1,.85,1.1),(1.0008,.53,.96),(2.001,.34,.55),(3.002,.145,.29),(4.009,.08,.15),(5.02,.067,.13),(6.10,.034,.082),(7.09,.013,.048)),
 'celesta':((1,.94,.90),(1.0017,.22,.66),(2.997,.23,.35),(5.413,.115,.22),(8.21,.059,.08),(9.86,.024,.11)),
 'string':((1,.95,.92),(2.001,.59,.44),(3.002,.18,.30),(4.005,.062,.16),(5.006,.066,.20),(6.008,.025,.082),(7.02,.017,.04)),
 'bass':((1,1.1,1.39),(1.0012,.31,2.14),(2.001,.34,.83),(3.002,.16,.43),(4.006,.062,.21),(5.02,.03,.10),(6.11,.02,.05)),
 }[spirit]
 sig=sum(a*sin(2*pi*f*k*(t+.00018*(1-exp(-t/.03)))+r(-.25,.25))*exp(-t/(e*hold)) for k,a,e in spec if f*k<sr*.4)
 sig*=tail(t,d,.42)*(1-exp(-t/(.004 if spirit in ('felt','bass') else .0016)))
 # Felt key noise gives a tiny echo of the case as the key returns.
 knock=noise(.098,130 if spirit!='celesta' else 520,2900);kt=sec(.098)
 sig[:len(knock)]+=.063*knock*exp(-kt/.014)*smooth(kt,0,.0019)
 put(start,sig,v,pan,rv=.52 if spirit=='celesta' else .39)
def bow(start,m,d,v,pan,swell=.45):
 t=sec(d)
 envelope=smooth(t,0,min(d*.40,swell))*tail(t,d,min(d*.5,1.19))*(.88+.12*sin(2*pi*.46*t+r(0,6)))
 for index,delta in enumerate([-.0041,.0036]):
  f=hz(m)*(1+delta)
  base=2*pi*(t*f+.000035*f*sin(2*pi*r(4.0,5.02)*t)+.00034*f*sin(2*pi*r(.27,.48)*t))+r(0,6)
  sig=np.zeros_like(t)
  for i,w in enumerate([1,.36,.146,.086,.035,.041,.021,.013,.019,.009,.014,.006,.004],1):
   sig+=w*sin(base*i+r(0,6.28))*(1+.03*sin(t*r(.7,2.1)+r(0,6)))
  put(start,sig*envelope,v*.56,pan+(.22 if index else -.22),rv=.62)
# Harmonic changes at 96 BPM, four beats per measure. Melody unfolds like one rising tide.
# [bass, shell voicing, featured voice with rhythm in twelfths of a bar]
chart=[
(34,[50,53,60],[(2,65),(4,70),(8,72),(10,74)]),
(31,[50,58,65],[(0,77),(7,74),(10,72)]),
(27,[46,55,62],[(0,70),(4,67),(6,65),(10,62)]),
(29,[48,53,58],[(0,65),(5,60),(8,62),(10,65)]),
(34,[50,53,60],[(0,70),(5,72),(6,74),(8,77),(11,79)]),
(38,[53,57,62],[(0,81),(4,77),(7,74),(10,72)]),
(27,[50,55,58],[(0,74),(3,72),(4,70),(7,67),(10,65)]),
(29,[48,55,57],[(0,69),(2,70),(4,72),(9,65)]),
(31,[50,58,65],[(0,79),(4,77),(7,74),(10,70)]),
(24,[43,51,58],[(2,63),(6,67),(8,70),(11,74)]),
(27,[46,53,55],[(0,77),(8,75),(10,74)]),
(29,[48,55,57],[(0,72),(7,65),(9,69),(10,72)]),
(34,[50,57,60],[(0,74),(3,77),(6,82),(9,81)]),
(36,[51,55,62],[(0,79),(3,75),(6,74),(8,72)]),
(27,[46,55,62],[(0,70),(2,74),(4,77),(7,79),(10,75)]),
(26,[45,53,56],[(0,74),(7,77),(10,81)]),
(31,[46,50,57],[(0,82),(4,81),(7,79)]),
(27,[46,55,58],[(0,75),(4,74),(10,72)]),
(24,[43,51,58],[(0,67),(3,70),(6,75),(9,74)]),
(29,[48,55,58],[(0,72),(5,65),(9,69)]),
(34,[50,53,60],[(0,70),(4,72),(7,74),(10,77)]),
(31,[50,53,58],[(0,79),(7,77),(10,74)]),
(27,[50,53,55],[(0,72),(3,70),(6,67),(9,65)]),
(34,[50,53,60],[(0,70),(1,74),(2,77),(4,82)])]
tw=2.5/12
for bar,(root,shell,mel) in enumerate(chart):
 at=bar*2.5
 gain=[.8,.82,.9,1,1,1,1,1,1,.72,.7,.83,1.,1.,1,.89,.8,.77,.78,.73,.9,.82,.72,.64][bar]
 mallet(at+.009,root,.129*gain,-.07,'bass',1.10 if bar not in range(15,20) else .67)
 for j,note in enumerate(shell):
  if not (bar==0 and j>1):
   delay=.08+r(-.02,.04)+j*.056
   bow(at+delay,note,3.85,gain*(.031 if j>0 else .046),[-.41,.37,.03][j],.88 if bar<5 else .64)
  if bar in (2,4,8,12,13,14,15,16,17,18,19):
   bow(at+(j*.16),note+12,3.17,gain*(.018 if bar<=14 else .031),[-.55,-.15,.47][j],.8)
 if bar==23:continue
 if bar<2: pattern=[(0,0),(6,2)]
 elif bar in (9,10,11):pattern=[(0,0),(4,2),(9,1)]
 elif 15<=bar<=19: pattern=[(0,0),(2,1),(3,2),(5,1),(6,0),(8,1),(9,2),(11,0)]
 else: pattern=[(0,0),(2,1),(4,2),(6,0),(7,2),(10,1)]
 for j,(when,n) in enumerate(pattern):
  mallet(at+when*tw+r(.001,.016),shell[n],gain*(.062 if j==0 else .046)*r(.8,1.12),(-.32 if bar%2==0 else .23)+r(-.085,.085),'string',.85)
 if bar in range(5,9) or 12<=bar<=21:mallet(at+6*tw+.032,root+7,.064*gain,.13,'bass',.74)
 if 15<=bar<=19:
  for beat in [0,3,6,8,9]:
   t=sec(.49);sig=sin(2*pi*(43*t+1.01*(1-exp(-26*t))))*exp(-t*10)
   sig+=.12*noise(.49,30,560)*exp(-t*21)
   put(at+beat*tw,.99*sig*smooth(t,0,.0035)*tail(t,.49),.14 if beat in (6,0) else .061,.03,rv=.42)
for bar,(root,shell,mel) in enumerate(chart):
 for j,(beat,note) in enumerate(mel):
  gain=(.75 if bar in (9,10,11,16,17,18,19,22) else .96)*(.76 if bar==23 else 1)
  at=bar*2.5+beat*tw+r(.004,.023)
  mallet(at,note,gain*(.091 if j==0 else .074)*r(.90,1.08),r(-.18,.26),'felt',1.0)
  if bar<8 or bar>=20 or (bar in (10,12,13,14) and j==0):
   m=note if note>77 else note+12
   mallet(at+.015,m,.022*gain,r(-.38,.34),'celesta',1.3)
  if bar in (5,6,7,8,12,14,16,17,18,19) and j==0:
   bow(at,note-12,2.57,.042,.10,.24)
# A quiet rolling room tone, airy brushes above the waves, lowpassed under water.
long=sec(60)
storm=smooth(long,36.8,40.4)*(1-smooth(long,47.8,50.58))
diving=smooth(long,22.18,22.8)*(1-smooth(long,28.45,28.99))
for pan in (-.92,.92):
 surge=.62+.23*sin(1.881*long+pan*.28+.4*sin(.17*long))+.14*sin(2.85*long+pan*.32)
 env=surge*(.46+.50*smooth(long,3.8,7)+.18*storm)*(1-.85*diving)*(1-.33*smooth(long,49,52))
 low=noise(60,65,300)*(.0075+.012*diving+.022*storm)
 hiss=noise(60,330,2900,n=1)*(.0031+.007*storm)*env
 wash=noise(60,92,950,n=1)*(.0055+.019*storm)*env
 wind=noise(60,310,494,n=2)*(.0055+.002*sin(long*3.1))*storm
 put(0,low+hiss+wash+wind,1,pan,bg,0)
def splash(at,length,gain,pan):
 t=sec(length)
 env=smooth(t,0,.082*length)*exp(-3*t/length)*tail(t,length,.21)
 sig=.4*noise(length,270,3600)+.22*noise(length,53,220)
 for k in range(26):
  l=r(.032,.132);tm=sec(l);i=int(r(0,length*.67)*sr);f=r(470,2200)
  sig[i:i+len(tm)]+=sin(pi*2*(f*tm*(1+tm*1.1)))*exp(-tm*51)*smooth(tm,0,.0018)*r(.12,.37)
 put(at,sig*env,gain,pan,bg,.28)
for at,g in [(8.95,.052),(10.74,.070),(32.92,.117),(34.78,.174),(56.99,.029),(58.81,.03)]:
 splash(at,1.78,g,.35)
for at in [39.6,41.22,42.55,43.20,44.31,44.90,46.54,47.84]:splash(at,1.10,r(.042,.080),r(-.6,.7))
for i in range(40):
 at=r(22.6,28.6);f=r(510,1777);t=sec(.137)
 p=sin(2*pi*f*t*(1+1.2*t))
 put(at,p*smooth(t,0,.0038)*exp(-47*t),r(.008,.028),r(-.83,.81),bg,.54)
for j,at in enumerate([40.45,43.09,45.84,48.19]):
 t=sec(2.34);level=[.85,.99,.78,.70][j]
 env=smooth(t,0,.024)*exp(-1.75*t)*(.84+.16*sin(t*15.7))*tail(t,2.34,.50)
 wind=noise(2.34,29,82)*.085+noise(2.34,82,165)*.030+noise(2.34,210,1190)*.029*exp(-t*8)
 put(at,wind*env,level,.30*(-1)**j,bg,.29)
# Chamber early reflections and an airy late field, filtered for a warm, small-box reverb.
out=music+bg
for ch in range(2):
 t=sec(3.9);imp=noise(3.9,120,7260)*exp(-t*1.93)*smooth(t,0,.061)*tail(t,3.9,.47)
 imp*=.79/np.sqrt(np.sum(imp**2))
 for dt,lv in [(.036,.22),(.048,.12),(.093,.10),(.137,.065),(.194,.044)]:
  imp[round((dt+r(-.005,.005))*sr)]+=lv
 out[ch]+=ss.oaconvolve(.81*wet[ch]+.26*wet[1-ch],imp)[:N]
out*=smooth(long,0,.31)*(1-smooth(long,58.42,59.99))
out=ss.sosfilt(ss.butter(2,31,fs=sr,btype='highpass',output='sos'),out,axis=1)
out=np.tanh(out*1.09);out*=.842/np.max(np.abs(out))
print('Peak',np.max(abs(out)),'RMS',20*np.log10(np.sqrt(np.mean(out**2))))
wavfile.write('tide.wav',sr,np.int16(out.T*32767.))
