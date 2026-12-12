from sheet import *
import math, os, numpy as np
import scipy.io.wavfile as wf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from functools import lru_cache as lru
R=np.random.default_rng(312)
SR=48000; N=SR*120; TAU=2*math.pi; D=np.float32
def db(x): return 20*math.log10(max(1e-12,x))
def tms(d):return np.arange(round(d*SR),dtype=D)/SR
def empty():return np.zeros((N,2),D)
def low(x,cut,how='low',order=2):return sosfilt(butter(order,cut,how,fs=SR,output='sos'),x).astype(D)
def norm(x,r=1):return x*r/max(.000001,x.std())
def noise(d):return R.normal(0,1,round(d*SR)).astype(D)
def freq(m):return 440*2**((m-69)/12)
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def env(t,attack=.005,release=.08):
 return ss(t/attack)*ss((t[-1]-t)/release)
def lay(bus,x,t,a=1,pan=0):
 i=round(t*SR)
 if i>=len(bus):return
 if i<0:x=x[-i:];i=0
 n=min(len(bus)-i,len(x))
 if n<=0:return
 pan=max(-1,min(1,pan))
 bus[i:i+n,0]+=x[:n]*(a*math.sqrt(1.-pan));bus[i:i+n,1]+=x[:n]*(a*math.sqrt(1.+pan))
@lru(560)
def note(m,d,typ='harp'):
 t=tms(d);ff=freq(m);w=TAU*ff*t
 if typ=='tile':
  y=sum(a*np.sin(w*n+.035*np.sin(t*29)+.044*np.exp(-t*30))*np.exp(-(1.95+ii*1.45)*t) for ii,(n,a) in enumerate([(1,.8),(2.005,.29),(3.004,.25),(5.92,.36),(7.99,.17),(11.1,.081)]))
  y+=.19*np.sin(w*1.0025)*np.exp(-t*1.2)
  y+=norm(low(noise(d),3900,'low'))*.105*np.exp(-t*83)
  y*=env(t,.002,.14)
 elif typ=='harp':
  y=sum(a*np.sin(w*n*(1+.00017*ii*ii)+ii*.93)*np.exp(-(2.33+ii*1.7)*t) for ii,(n,a) in enumerate([(1,1.),(2,.34),(3,.21),(4,.11),(5,.095),(6,.037)]))
  y+=.13*np.sin(w*1.002)*np.exp(-t*1.38)
  y+=norm(low(noise(d),1800,'low'))*.041*np.exp(-t*58)
  y*=env(t,.003,.1)
 elif typ=='bell':
  y=sum(a*np.sin(w*n+.05*np.sin(t*9.6))*np.exp(-(2.7+ii*1.7)*t) for ii,(n,a) in enumerate([(1,1.),(2.011,.27),(4.12,.10),(5.3,.03)]))
  y+=.14*np.sin(w*1.005)*np.exp(-t*1.7)
  y*=env(t,.005,.07)
 elif typ=='felt':
  y=sum(a*np.sin(w*n+ii*.4)*np.exp(-(1.75+ii*2.65)*t) for ii,(n,a) in enumerate([(1,.84),(2.001,.22),(3.01,.088),(4.011,.067),(6.04,.021)]))
  y+=.21*np.sin(w*1.004)*np.exp(-t*2.75)
  y*=env(t,.017,.13)
 elif typ=='bass':
  y=(np.sin(w+.17*np.sin(w*2.)*np.exp(-t*9))+.22*np.sin(2*w)*np.exp(-t*4)+.098*np.cos(w*3)*np.exp(-t*8))*np.exp(-t*1.88)
  y*=env(t,.011,.11)
 elif typ=='pad':
  y=np.zeros_like(t)
  for i in range(4):
   vib=(.976+.028*np.sin((4.17+i*.1)*t+.7*i))
   p=w*(1+.0021*(i-1.56))+np.sin(t*(28+i*.97)+i)*.14+1.54*i
   y+=vib*(np.sin(p)+.28*np.cos(2*p)+.12*np.sin(3*p)+.062*np.sin(p*4)+.034*np.cos(p*5))*.39
  y*=env(t,.63,.88)
 elif typ=='flute':
  breath=norm(low(noise(d),[ff*.7,min(8205,ff*2.5)],'band'),.053)
  w=w+.077*np.sin(t*30)-.63*(1-np.exp(-t*38))
  y=(np.sin(w)+.18*np.sin(2*w)+.094*np.sin(3*w)+breath)*env(t,.062,.18)*(.94+.06*np.sin(t*29))
 else:raise ValueError(typ)
 return np.asarray(y,dtype=D)
mx=empty(); room=empty(); fx=empty(); voice=empty()
def n(t,m,a=.03,typ='harp',d=1.8,p=0,send=.5):
 y=note(m,d,typ)
 lay(mx,y,t,a,p);lay(room,y,t,a*send,p)
def padbeat(b,root,tones,a):
 for j,num in enumerate(tones):
  n(2.5*b+.016*j-.09,num,a,'pad',3.62,[.36,-.47,.27,-.28][j],.34)
 n(2.5*b-.1,root+12,.72*a,'pad',3.65,-.08,.2)
def pop(t,v=1,p=0,base=641,d=.26):
 u=tms(d)
 y=np.sin(TAU*base*(u-.0047*(1-np.exp(-u*102))))*np.exp(-u*24)
 y+=norm(low(noise(d),1660))*.37*np.exp(-u*81)
 y+=.18*np.cos(TAU*base*1.31*u)*np.exp(-u*17)
 y*=env(u,.002,.033)
 lay(fx,y,t,.064*v,p);lay(room,y,t,.025*v,p)
def whoosh(a,b,v=1,p=0):
 u=tms(b-a);d=b-a
 y=norm(low(noise(d),[123,4839],'band'),.48)+norm(low(noise(d),[119,930],'band'),.78)
 y*=v*.019*np.sin(u/d*np.pi)**3.28
 lay(fx,y,a,1,p)
def click(a,v=1,hz=910,p=.01):
 d=.08;u=tms(d)
 y=norm(low(noise(d),[1225,6000],'band'))*.5*np.exp(-u*170)+.68*np.sin(TAU*hz*u)*np.exp(-u*110)+.47*np.cos(1.84*TAU*hz*u)*np.exp(-u*95)
 y*=env(u,.00086,.018)
 lay(fx,y,a,.05*v,p)
def pulse(a,v):
 u=tms(.38)
 y=(np.sin(TAU*(54*u+1.27*(1-np.exp(-60*u))))+.11*np.cos(TAU*109*u))*np.exp(-10*u)*env(u,.005,.08)
 lay(mx,y,a,v)
def brush(a,v,p=0):
 u=tms(.17);y=norm(low(noise(.17),[5300,12200],'band'))*np.exp(-40*u)*env(u,.002,.02)
 lay(mx,y,a,v,p)
def tail(bus,wet,mag=.22):
 for ch in [0,1]:
  t=tms(1.62); h=low(noise(1.62),5028)*np.exp(-3.8*t)*env(t,.021,.68)
  h=h/np.linalg.norm(h)*mag
  wet[:,ch]+=fftconvolve(bus[:,ch],h)[:N]
  for a,v in [(0.089,.074),(.186,.069),(.366,.039)]:
   lag=round((a+ch*.008)*SR); wet[lag:,ch]+=bus[:-lag,1-ch]*v
# Voice actor, focused presence
duck=np.ones(N,D)
for i,(ts,txt,spd,rep) in enumerate(VOICES):
 sr,vo=wf.read('sound/%d.wav'%i);vo=resample_poly(vo,SR//sr,1);vo=low(vo,98,'high')
 vo=norm(vo,.107)
 vo=np.tanh(vo*1.46)/1.32
 vo*=env(np.arange(len(vo))/SR,.006,.039)
 if i==23:
  tt=np.arange(len(vo),dtype=D)/SR
  vo=np.interp(tt*.86+.061*tt*tt,tt,vo)*.68*env(tt,.018,.21)
 lay(voice,vo,ts,1,0)
 lay(room,vo,ts,.21,0)
 st=round((ts-.26)*SR);en=round((ts+.4)*SR)+len(vo)
 tt=np.arange(en-st,dtype=D)/SR
 duck[st:en]=np.minimum(duck[st:en],1-.4*env(tt,.23,.42))
# stereo rain ambience
controls=[(0,0),(.45,.009),(3,.007),(7,.002),(16.7,.001),(19,.0071),(24,.005),(26,.001),(39,.0015),(46,.0039),(58,.0021),(65,.001),(70.3,.003),(71.5,.0142),(73.62,.011),(73.9,.0007),(78,.0006),(83,.0014),(93,.002),(99,.0033),(102,.005),(106,.0028),(108,.0012),(116,.0005),(120,0)]
amp=np.interp(np.arange(N)/SR,*zip(*controls)).astype(D)
for ch in [0,1]:
 y=noise(120)
 fx[:,ch]+=amp*(norm(low(y,[650,6888],'band'))*.71+norm(low(y,[125,411],'band'))*.63)
for i in range(2000):
 a=R.uniform(0,119);v=amp[int(a*SR)]
 if v<.0026:continue
 u=tms(.056)
 lowdrop=R.uniform(860,3466)
 lay(fx,(np.sin(u*TAU*lowdrop*(.75+u*5))+R.standard_normal(len(u))*.58)*np.exp(-103*u)*env(u,.001,.005),a,v*R.uniform(.22,1.83),R.uniform(-.91,.91))
print('voice and weather',flush=True)
# Harmony and underscore 
CH={
 'F':(41,[53,57,60,67]),
 'F6':(41,[57,60,65,74]),
 'Bb':(34,[53,57,62,65]),
 'Db':(38,[53,57,60,65]),
 'Gm':(31,[53,58,62,69]),
 'Am':(33,[52,55,60,67]),
 'C':(36,[52,55,60,62]),
 'Cs':(36,[53,55,60,62]),
 'Em':(40,[55,59,62,67])}
bars=['F','F','F6','Cs','Bb','F','Db','C','Bb','F','Gm','Cs','Cs','Bb','F6','Db','Gm','Cs','F','Db','F','Db','Bb','Gm','Cs','C','Db','Cs','C','C','Gm','Cs','Bb','F','Cs','F','Bb','Gm','F','Db','Cs','F6','F','Bb','Am','Gm','Cs','F6']
for b,key in enumerate(bars):
 root,tones=CH[key]
 at=b*2.5
 if b in [0,1,28,29,30,33,34]:continue
 concert=35<=b<=40
 scale=.0175 if concert else .0112
 if b in [2,12,18,20,22,23,24,32,41]:scale=.0068
 padbeat(b,root,tones,scale)
 if b not in [18,19,22,23,24,32,41]:
  n(at,root,.072 if concert else .042,'bass',1.78,0,.22)
  if b<47:n(at+1.25,root+7,.039 if concert else .026,'bass',1.36,.11,.14)
  for j,k in enumerate([0,2,1,3,2,1,0,2]):
   if b in [2,3,12,13,14,20,21,25,46,47] and j%2:continue
   if b==47 and j>3:continue
   m=tones[k]-12*(j==0 and tones[k]>=55)
   n(at+j*.3125+R.uniform(-.013,.009),m,(.039 if concert else .026)*(1-.27*(j%2)), 'harp' if b<31 or concert else 'felt',1.4,[-.44,.42,.22,-.21][k],.63)
 if concert or 4<=b<=8 or 14<=b<=17 or b in [26,27]:
  k=.061 if concert else .035
  pulse(at,k);pulse(at+1.25,k*.86)
  for i in range(8):
   brush(at+i*.3125+.009*(i%2),(.0145 if concert else .0074)*(.55+.45*(i%2)),.34 if i%2 else -.31)
   if i in [2,6]:click(at+i*.3125,.36 if concert else .24,hz=640,p=-.3)
for st,m,v in [(4.375,60,.05),(5,65,.06),(6.25,67,.043),(6.875,69,.078),(7.5,72,.038),(8.75,69,.052),(9.375,67,.059),(10,65,.041),(10.625,69,.05),(11.25,72,.043),(11.875,74,.051),(13.125,72,.041),(13.75,69,.034),(14.375,67,.045),(15,65,.038),(15.625,67,.037),(16.25,69,.048),(17,74,.029),(22.5,60,.056),(23.125,65,.041),(24.375,67,.041),(25.625,74,.048),(28.125,72,.044),(30.625,67,.039),(31.25,64,.039),(31.875,60,.041),(41.25,69,.046),(41.875,67,.038),(42.5,65,.041),(43.125,67,.053),(43.75,69,.037),(44.375,72,.04),(56.25,53,.045),(57.5,50,.034),(66.25,72,.03),(77.5,55,.032),(78.75,62,.06),(80,65,.05),(81.25,67,.035),(82.42,72,.025),(106.875,72,.049),(107.5,65,.057),(108.75,67,.044),(109.375,69,.048),(110.,72,.042),(111.25,69,.037),(111.875,67,.053),(112.5,65,.05),(113.75,62,.056),(115.,60,.043),(115.625,65,.046),(116.25,67,.041),(117.5,69,.066),(118.75,77,.049)]:
 n(st,m,v,'felt',2.55,-.15,.94)
# tile theme and synced foley
for t,i,v in EVENTS:
 m=PITCH[i];pan=(i-2)*.22
 lvl=.136;popv=.77
 if 70<t<74: lvl=.067;popv=.54
 if t==2.5 or t==102.5:lvl=.154;popv=1.35
 if t>32 and t<38:lvl=.091
 n(t,m,lvl*v,'tile',2.74,pan,.77)
 n(t+.008,m+12,lvl*v*.26,'bell',1.86,pan*.61,.65)
 pop(t-.003,popv*v,pan,freq(m+12))
 if 87.5<=t<102.4:
  n(t+.02,m-12,.073*v,'felt',1.4,-pan*.24,.65)
  n(t+.048,m+12,.028*v,'flute',.58,pan*.45,.47)
for st,notes in [(6.69,[65,69,72,77,81,84,89]),(9.67,[60,65,69,72,77]),(17.3,[72,74,77,81]),(32.36,[60,65,69,72]),(37.21,[77,74,72,67]),(44.52,[65,69,72,77]),(63.56,[62,65,69,72]),(78.56,[67,69,72,74]),(86.65,[60,65,67,69,72,74,77,81]),(92.25,[65,69,72,77]),(97.35,[69,72,74,77,81]),(107.73,[60,65,67,69,72]),(114.63,[60,62,65,67,72]),(118.49,[60,65,69,72,77,81])]:
 for i,m in enumerate(notes):n(st+i*.069,m,.029,'bell',1.7,math.sin(i)*.39,.84)
for tt in [1.88,6.88,9.77,17.5,25.4,28.02,31.65,32.5,37.5,41.57,45.,50.,55.,63.75,70.4,74.65,78.75,84.25,87.5,92.5,97.5,107.95,115.]:
 whoosh(tt-.43,tt+.31,.79 if tt==1.88 else .44)
for tt,v,hz in [(7.34,.48,615),(20.8,.6,986),(21.89,.85,560),(25.48,.92,650),(27.95,1.2,770),(31.5,1.23,540),(31.81,1.03,912),(41.65,.96,480),(41.99,.96,618),(42.32,.96,747),(56.01,.42,444),(69.86,1.28,390),(73.82,1.2,284),(76.5,1.1,413),(76.94,.8,536),(77.4,.57,625),(115.47,.55,789)]:
 pop(tt,v,.12,hz)
for i in range(7):click(22.51+i*.214,.63,R.uniform(530,1422))
for i in range(31):click(37.72+i*.1,R.uniform(.13,.34),R.uniform(1004,2509),i*.017-.33)
for i in range(8):click(45.11+i*.625,.55,436 if i%2 else 666,-.47)
for j in range(3):
 for i in range(20):click(64+.052*i+1.13*j,R.uniform(.33,.88),R.uniform(370,1091),-.23+i*.014)
click(69.76,1.75,461);click(69.87,1.62,512);pulse(69.78,.10)
for i in range(62):pop(71.29+3.46*R.random(),R.uniform(.17,.62),R.uniform(-.93,.93),R.uniform(285,890),.23)
for i in range(19):pop(74.61+1.96*R.random(),R.uniform(.42,.88),R.uniform(-.89,.89),R.uniform(366,883),.19)
for i in range(5):
 at=84.375+.625*i
 click(at,1.37,844 if i%2 else 771,.43 if i%2 else -.43)
 n(at,60+i*2,.023,'bell',.72,.27,.65)
for j in range(2):
 for i in range(4):
  notes=[[53,55,57,60],[53,57,58,62]][j]
  n(117.5+j*.027+i*.02,notes[i],.024,'felt',2.35,(-.32 if j else .31),.83)
print('instrumental',flush=True)
# Higher, interlocking echo above the fifth-bar return
for at,m,d,g in [(88.76,65,.90,.037),(89.42,67,.48,.027),(90.04,69,.92,.054),(90.99,65,.61,.032),(91.89,62,.54,.052),(92.50,62,1.28,.038),(93.64,67,.65,.043),(94.23,69,.71,.047),(95.06,65,1.27,.038),(96.29,69,.55,.032),(96.89,72,.46,.037),(97.60,65,.77,.052),(98.33,69,.67,.043),(98.86,72,.82,.037),(99.52,69,.58,.042),(100.04,67,1.34,.043),(101.27,65,.78,.038),(101.95,64,.36,.037),(102.49,65,1.24,.032)]:
 n(at,m,g,'flute',d,.32,.98)
for at,root in [(87.5,41),(90,34),(92.5,31),(95,41),(97.5,38),(100,36)]:
 n(at,root,.031,'pad',3.24,-.14,.23)
 n(at+.625,root+12,.043,'felt',1.79,-.37,.39)
 n(at+1.875,root+7,.028,'felt',1.22,.17,.47)
for j in range(12):
 brush(87.82+j*1.25,.017,.2)
# room
room*=duck[:,None]**.37
fx*=duck[:,None]**.51
mx*=duck[:,None]**.82
tail(room,mx,.23)
out=voice+mx+fx
out*=env(tms(120),.12,1.26)[:,None]
out=np.tanh(1.28*out).astype(D)
print([round(db(x.std()),2) for x in [voice,mx,fx,out]],np.max(np.abs(out)))
wf.write('sound/finalmix.wav',SR,out)

