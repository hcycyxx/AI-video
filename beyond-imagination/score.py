"""Original instrumental score: 'Rémiges', 24 measures in 4/4 at 96 bpm.
Instrument and foley synthesis from analytic oscillators, no samples or voices.
"""
import numpy as np, scipy.signal as si, wave
from pathlib import Path
R=48000
N=R*60
T=np.arange(R*9,dtype='f')/R
tau=2*np.pi
rng=np.random.default_rng(69103)
bus=np.zeros((N,2),dtype='f')
def t(d):return T[:int(R*d)]
def play(start,s,vol=.1,pan=0):
    i=max(0,round(start*R));l=min(N-i,len(s));pan=np.clip(pan,-.965,.965)
    if l<1:return
    sig=s[:l]*vol
    bus[i:i+l,0]+=sig*np.sqrt(1-pan)
    bus[i:i+l,1]+=sig*np.sqrt(1+pan)
def f(note):return 440*2**((note-69)/12)
def lp(x,cut):return si.sosfilt(si.butter(2,cut,fs=R,output='sos'),x).astype('f')
def noise(x,l,h):
    z=si.sosfilt(si.butter(2,(l,h),fs=R,btype='bandpass',output='sos'),rng.standard_normal(x.size,dtype='f')).astype('f')
    return z/(1e-6+z.std())
def S(x):x=x.clip(0,1);return x*x*(3-2*x)
def piano(a,n,v=.16,p=.04,bright=.6):
    x=t(3.1);w=tau*f(n)*x
    env=(1-np.exp(-325*x))*np.exp(-x*(1.56+.011*(n-47)))*S((3.05-x)*2)
    tone=.47*np.sin(.99946*w)+.53*np.sin(1.00062*w)
    tone+=.34*np.sin(2.0008*w+.39)*np.exp(-x*2.1)
    tone+=bright*(.34*np.sin(3.006*w+.33)+.126*np.sin(4.01*w)+.084*np.sin(5.06*w))*np.exp(-x*4)
    tone+=bright*(.061*noise(x,440,2850)+.07*np.sin(w*.487))*np.exp(-x*98)
    play(a,tone*env,v,p)
def crystal(a,n,v=.06,p=.35):
    x=t(4.2);w=tau*f(n)*x
    z=(np.sin(w)+.31*np.sin(w*2.006)+.22*np.sin(w*2.731)*np.exp(-x*5)+.085*np.sin(w*4.7)*np.exp(-x*12))
    play(a,z*S(x*270)*np.exp(-x*1.76)*S((4.18-x)*1.5),v,p)
def pad(a,n,d,v,pan,kind=0):
    # Clock offsets, bow onset, separate oscillators for each string desk
    x=t(d+.62);phi=tau*f(n)*x;audio=np.zeros_like(x);q=rng.random()*tau
    for k,det in enumerate([-.0034,.0001,.0037]):
        w=phi*(1+det)+q*(k+1)+.08*np.sin((30.71+k*.49)*x+q)*S(x*1.4)+.26*np.sin(x*4.97+k)
        pulse=np.sin(w);z=pulse+.29*np.sin(2*w+.24)+.17*np.sin(3*w)+.112*np.sin(4*w+.026)+.071*np.sin(5*w)+.05*np.sin(6*w+.27)+.029*np.sin(7*w)
        if kind:z+=.11*np.sin(2*w)+.138*np.sin(3*w)+.044*np.sin(7*w)+.084*np.sin(4*w)+.09*np.sin(5*w)
        audio+=z*(.815+.18*np.sin(4.41*x+q+k))
    env=(.48+.55*S(x*1.2+.05))*(.84+.10*np.sin(5.3*x+q))*S(x/(.19 if kind else .44))*S((d+.57-x)/.81)
    play(a,(audio*.48+.029*noise(x,415,2590))*env,v,pan)
def pizz(a,n,v,p):
    x=t(.75);w=tau*f(n)*x-.035*np.exp(-43*x)
    z=.78*np.sin(w)+.48*np.sin(2.005*w)+.2*np.sin(3*w+.34)+.1*np.sin(4*w)+.075*np.sin(5.02*w)+.14*noise(x,320,1860)*np.exp(-46*x)
    play(a,z*S(60*x)*np.exp(-10*x),v,p)
def drum(a,v,p=.0,hard=1.,tone=53):
    x=t(2.45);w=tau*(tone*x-.96*np.exp(-x*21)-.61*np.exp(-x*179))
    z=(np.sin(w)+.23*np.sin(w*1.37+.34))*np.exp(-3.86*x)+.48*np.sin(w*1.94)*np.exp(-7*x)+.19*np.sin(w*2.8)*np.exp(-12*x)
    z+=hard*(.28*noise(x,90,980)*np.exp(-26*x)+.22*noise(x,881,3000)*np.exp(-109*x))
    play(a,z*S(x*650),v,p)
def whiff(a,d,v,l=121,h=1850,p=0,shift=.33,reverse=False):
    for k in [-1,1]:
        x=t(d);q=x/d;sharpen=8.2
        hiss=noise(x,l,h)+.117*noise(x,h,min(15900,h*2.41))
        env=(np.exp(-sharpen*(q-shift)**2)*S(6*q)*S(3*(1-q))) if not reverse else S(1.02*q)**3*S(28*(1-q))
        play(a,hiss*env,v,p+k*.34)
def tick(a,n,v,pan):
    x=t(.22);ex=np.exp(-57*x)
    play(a,S(x*710)*ex*(noise(x,1450,6720)*.46+.63*np.sin(x*6.283*f(n))+.47*np.sin(x*6.283*f(n)*1.92)),v,pan)
# A five-note crown made of a falling fourth and the open ninth.
B=.625
chords=[
 (38,45,53,57,64),(34,46,53,57,62),(33,45,53,57,64),(31,43,50,58,62),
 (38,45,53,57,64),(36,43,52,55,62),(34,41,50,57,65),(31,43,50,58,65),
 (38,45,53,57,64),(34,46,53,57,62),(31,43,50,58,65),(33,45,52,57,62),
 (29,41,48,57,64),(36,43,52,55,62),(31,43,50,58,65),(38,45,53,57,64),
 (34,41,50,57,65),(36,43,52,55,62),(38,45,53,57,65),(34,41,50,57,65),
 (29,41,48,57,64),(31,43,50,58,65),(38,45,53,57,64),(38,45,53,57,64)]
energy=[.25,.24,.32,.42,.54,.61,.72,.70,.74,.79,.76,.89,.95,.87,.95,.88,.97,.96,1.0,1.0,.39,.37,.59,.11]
for i,notes in enumerate(chords):
    a=i*2.5;e=energy[i]
    for j,note in enumerate(notes):
        for side in [-1,1]:
            pan=(.23+.081*j)*side
            if j==0 and side==1:continue
            pad(a-.115+.042*rng.random() if a else .004,note+.019*side,2.47,.055*e*(1.43-.13*j),pan,int(10<i<20))
    if 3<i<20:
        for k,j in enumerate([1,2,3,2,4,3,2,4]):
            if i in (4,5) and k%2:continue
            amp=(.82 if k%2==0 else .55)*e
            pizz(a+k*B/2+.007*rng.random(),notes[j],.086*amp,.43*np.sin(k+.91*i))
            if i>=8:piano(a+k*B/2+.044,notes[j]+12,.041*amp,-.28*np.sin(k+.91*i),.91)
            if 12<=i<=19:pizz(a+k*B/2+.028,notes[1]-(12 if k in [0,3,5] else 0),.097*amp,.22)
        drum(a,.34*e,0,.65)
        if i>=7:
            drum(a+B*2,.23*e,.12,.92,82)
            drum(a+B*3.5,.11*e,-.2,.82,79)
        if i>=11:
            drum(a+B*1.52,.17*e,.36,1.05,108)
            drum(a+B*2+.048,.16*e,-.38,1.06,141)
            whiff(a+1.226,.39,.029*e,412,3546,-.11,.18)
            for j in range(8):
                tick(a+B*j*.5,86+j%2,.019*e,-.46 if not j%2 else .5)
    else:
        piano(a,notes[1],.154*max(.26,e),-.17)
        piano(a+.032,notes[2],.11*max(.31,e),.21)
        if i in [0,2,3,20,22]:drum(a,.22 if i==0 else .18,0,.18,47)
lead=[(0,69,2),(2,74,1),(3,76,1),(4,77,2.5),(7,72,1),
 (8,69,1.5),(9.5,72,.5),(10,74,1),(11,76,1),(12,70,2.5),(15,69,1),
 (16,62,2),(18,65,1),(19,69,1),(20,67,2.5),(23,64,1),
 (24,65,2),(26,69,1.5),(27.5,70,.5),(28,74,3),(31,70,1),
 (32,69,2),(34,77,1),(35,76,1),(36,74,2.5),(39,69,1),
 (40,70,2),(42,74,1.5),(43.5,76,.5),(44,76,2.3),(47,81,.5),
 (48,81,3),(51,79,.85),(52,76,1.5),(53.5,74,.5),(54,72,2),
 (56,70,1.33),(57.5,74,.5),(58,77,2),(60,76,1.5),(61.5,72,.5),(62,69,2),
 (64,77,2.5),(67,79,1),(68,76,2),(70,79,1.5),(71.5,81,.5),
 (72,86,1.5),(73.5,84,.5),(74,81,1.5),(75.5,79,.5),(76,77,2.72),(79,76,.96),
 (80,72,2),(82,69,1),(83,67,1),(84,65,2),(86,64,1.45),(87.5,65,.5),
 (88,62,2),(90,69,1),(91,74,1),(92,76,3.3)]
for beat,n,beats in lead:
    e=energy[int(beat//4)];a=beat*B;p=.21*np.sin(beat*.88)
    piano(a,n,.112+.041*e,p,.56)
    if beat in (2,8,24,32,48,60,64,72,80,88,91,92):crystal(a+.012,n+12,.04,-.27)
    if 16<=beat<80 and beats>=.74:
        pad(a,n-12,beats*B,.066*e,-.26,1)
        pad(a+.025,n,beats*B,.041*e,.34,int(beat>=48))
# Iris release, single pen stroke, vanes locking, air passing wings, traversal and the final signet.
for i in range(18):
    at=.31+i*.159+.025*np.sin(i)
    tick(at,77+i%5,.034,-.32+.62*i/18)
whiff(3.88,1.27,.093,70,810,0,.7)
crystal(5,81,.084,-.27)
for a in [6.56,8.47]:whiff(a-.46,.72,.027,691,2576,.1,.52)
for i in range(44):tick(10.29+6.58*(i/43)**1.45,68+i%11,.045*(.7+.31*(i%5==1)),.58*np.cos(i*.77))
for a,n in [(10,62),(12.5,65),(15,69),(17.74,81),(20,74),(25,74),(30,81),(34.976,77),(40,81),(45,86),(50,84),(55,74),(57.5,76)]:
    crystal(a,n,.077 if a!=30 else .125,.28)
    if a in (10,20,25,30,40,45,50,55):whiff(a-.67,.73,.041,1180,7400,0,.38,True)
for a,d,vol in [(18,2,.087),(23.62,1.5,.11),(27,3.02,.152),(33.8,1.24,.05),(39.35,.71,.051),(43.6,1.42,.105),(48,2.02,.105),(53.85,1.29,.059)]:
    whiff(a,d,vol,52,517,0,.38,True)
    drum(a+d-.025,.26 if a<52 else .21,0,.53,41)
    whiff(a+d-.09,2.32,vol*.32,2553,9522,0,.16)
for j,a in enumerate([20.53,23.18,25.39,26.75,28.12,30.73,32.18,33.67,35.03,36.88,38.74,40.53,42.,43.48,45.13,46.5,47.91]):
    whiff(a-.21,.72,.031 if j<8 else .043,133,1360,.31*np.cos(j*1.77),.36)
whiff(29.96,7.5,.009,97,1099,.14,.57);whiff(36.1,7.5,.012,98,1204,-.18,.51)
for i in range(14):
    tick(52.38+i*.16,80+i,.023,-.71+.1*i)
    if i%3==0:crystal(52.45+i*.17,[77,81,86,88,93][i//3],.018,.59-.08*i)
for i in range(2):
    x=t(3.8);h=noise(x,175,5940)*np.exp(-x*2.45)*S(31*x)
    h*=.188/np.sqrt(np.sum(h*h))
    for dt,amp in [(.068,.11),(.111,.083),(.183,.053),(.382,.035),(.683,.024)]:h[int(R*(dt+.013*i))]+=amp
    bus[:,i]+=si.oaconvolve(bus[:,i],h,mode='full')[:N]
    bus[:,i]=si.sosfilt(si.butter(2,29,'highpass',fs=R,output='sos'),bus[:,i])
# Restrained bus compression, level without hard clipping, soft tail to silence.
def compress(x):
    blocks=np.sqrt(np.mean(x.reshape(-1,480,2)**2,axis=(1,2)))
    gain=np.clip(.131/(np.convolve(blocks,np.ones(46)/46,'same')+.00001),.39,1.66)**.67
    x*=np.interp(np.arange(N),np.arange(len(gain))*480+240,gain)[:,None]
    x=np.tanh(x*1.51)*.894
    x[:3600]*=S(np.arange(3600)/3600)[:,None]
    x[-77000:]*=S(np.arange(77000)[::-1]/77000)[:,None]
    return x
bus=compress(bus)
Path('work').mkdir(exist_ok=True)
with wave.open('work/score.wav','wb') as out:
    out.setparams((2,2,R,0,'NONE','NONE'))
    out.writeframes(np.rint(bus*32767).astype('<i2').tobytes())
print('frames',len(bus),'peak',np.max(np.abs(bus)),'RMS',np.sqrt(np.mean(bus*bus)))

