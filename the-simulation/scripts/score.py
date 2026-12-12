"""地球上的雨 / RAIN ON EARTH. Original stereo score & foley.
No samples, speech or network input. All time arguments are in seconds.
Same random seed, score and written tempos throughout. """
import math,os,subprocess as sp,sys
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from scipy import signal
from pathlib import Path
S=48000
L=480*S
rng=np.random.default_rng(777)
N=lambda d:round(S*d)
hz=lambda k:440.*2**((k-69)/12)
T=lambda d:np.arange(N(d),dtype=np.float32)*(1./S)
sn=np.sin
w=2*math.pi
out=np.zeros((L,2),dtype='float32')
u=rng.uniform
def shape(t,at,re,end=None):
    if end is None:end=(len(t)-1)/S
    return sn(1.5707963*np.clip(t/max(.0001,at),0,1))*sn(1.5707963*np.clip((end-t)/max(.0001,re),0,1))
def add(start,y,pan=0,send=0):
    a=N(start)
    # Alternating early reflections and long diffuse tail for the room bus
    def sub(pos,pan,gain):
        a=max(0,pos);b=min(L,pos+len(y))
        if b<=a:return
        z=y[a-pos:b-pos]
        out[a:b,0]+=z*(gain*math.sqrt(.5-.5*pan))
        out[a:b,1]+=z*(gain*math.sqrt(.5+.5*pan))
    sub(a,pan,1.)
    if send:
        for delay,pan1,g in ((.191,-.65,.31),(.367,.7,.231),(.607,-.33,.19),(.813,.91,.111),(1.287,-.24,.083),(1.853,.36,.049)):
            sub(a+N(delay),pan1,send*g)
def hiss(n,a,b):
    y=signal.sosfilt(signal.butter(3,(a,b),fs=S,btype='bandpass',output='sos'),rng.standard_normal(n,dtype=np.float32)).astype('float32')
    return y/(np.std(y)+1.e-7)
def wind(at,d,lo,hi,gain,pan=0,atk=.31,rel=.71):
    t=T(d)
    e=shape(t,atk,rel)*(.85+.13*sn(t*1.82)+.09*sn(6.44*t))
    add(at,hiss(len(t),lo,hi)*e*gain,pan)
def hit(at,gain=.3,key=26):
    t=T(3.9);f=hz(key)
    a=w*(t*f+3.35*(1.-np.exp(-t*16.)))
    y=(sn(a)*.73+.24*sn(a*2)+.15*sn(a*3.002)*np.exp(-3*t))*np.exp(-1.5*t)
    y+=hiss(len(t),40,109)*np.exp(-1.6*t)*.52+hiss(len(t),320,4250)*np.exp(-24*t)*.17
    add(at,y*shape(t,.003,.82)*gain,.0,.23)
def reverse(at,d=2.,gain=.09,pan=-.17):
    t=T(d)
    y=hiss(len(t),120,1024)*.54+hiss(len(t),1010,5010)*.14+sn(w*(77*t+133*t*t/d))*.097
    add(at-d,y*(t/d)**3*shape(t,.1,.09)*gain,pan,.24)
def key(at,k,gain=.13,pan=0,d=5.1,bow=False):
    t=T(d);f=hz(k)
    p=t*(w*f)+.039*sn(4.74*t)
    y=np.zeros(len(t),np.float32)
    # A struck metal strip against a wooden resonator, imperfect partials.
    for h,c,l in ((1,.85,.72),(1.0027,.41,1.12),(2.003,.33,1.45),(3.012,.19,1.21),(4.021,.067,2.07),(6.32,.106,3.3),(9.21,.064,5.7)):
        if h*f<S*.46:
            y+=sn(p*h)*np.exp(-l*t*(.55+f*.00072))*c
    y[:min(len(t),3840)]+=hiss(min(len(t),3840),600,7800)*.041*np.exp(-33*t[:3840])
    y*=shape(t,.0021,d*.27)*gain
    if bow:y=y[::-1]
    add(at,y,pan,.73)
def chime(at,k,gain=.055,pan=0):
    t=T(1.55);p=t*w*hz(k)
    y=sn(p+.51*sn(2.009*p)*np.exp(-13*t))+.58*sn(2.014*p)
    add(at,y*gain*shape(t,.0009,.27)*np.exp(-3.81*t),pan,.88)
def bow(at,k,d,gain,pan,tension=.25):
    t=T(d)
    f=hz(k)
    p=w*f*t+u(0,6)+.083*sn(w*u(4.56,5.36)*t)+.23*sn(u(.71,1.52)*t+u(0,6.28))
    # Three separately bowed strings, detuned; harmonic brightness swells.
    room=.78+.145*sn(t*.94+u(0,6.28))+.101*sn(t*2.2+u(0,6.28))
    lfo=.5+.36*sn(t*1.87+u(0,6.28))
    y=.74*sn(p)+.45*sn(p*.99661+.27)+.405*sn(p*1.0033+.36)
    y+=(.39*sn(2*p+.34)+.255*sn(3*p+.71)+.124*sn(4.007*p+.19))*((1-tension)*.35+tension*lfo)
    y+=.08*sn(1.997*p+2.)
    env=shape(t,min(1.8,d*.29),min(1.79,d*.43))*room
    add(at,y*env*gain,pan,.168)
def sub(at,k,d,gain):
    t=T(d);p=w*t*hz(k)
    y=sn(p+.13*sn(3*t))+.44*sn(2*p)+.139*sn(3*p+.34)
    add(at,y*gain*shape(t,.33,1.05)*(.9+.12*sn(t*3.29)),0,0)
def pluck(at,k,gain=.11,pan=0,delay=.3,decay=7):
    t=T(min(1.61,9/decay));p=w*hz(k)*t+.78*(1-np.exp(-t*38))
    y=sn(p)+.32*sn(2.001*p)+.17*sn(3.005*p)+.07*sn(4*p)
    add(at,y*shape(t,.003,.11)*gain*np.exp(-decay*t),pan,delay)
def tick(at,gain=.05,pan=0,tone=978):
    t=T(.071)
    y=.74*hiss(len(t),1800,7800)+.64*sn(w*t*tone)
    add(at,y*np.exp(-93*t)*shape(t,.00023,.02)*gain,pan,.41)
def drum(at,gain=.15,pan=0,k=33):
    t=T(.79)
    p=w*(hz(k)*t+1.34*(1-np.exp(-t*36)))
    y=sn(p)+.34*sn(2*p)+.13*hiss(len(t),94,822)
    add(at,y*np.exp(-6.71*t)*shape(t,.0012,.15)*gain,pan,.065)
# D minor and its upper extensions; chords are in arranged, not root-position voicings.
harm=dict(
 D=[26,45,50,53,64,69], A=[33,40,48,55,60,64], B=[34,41,50,57,60,65],
 G=[31,38,46,53,57,62], F=[29,41,48,57,64,67], C=[24,43,48,52,62,67],
 X=[26,45,51,57,63,69], E=[28,43,50,55,58,65], H=[34,41,48,53,62,69],
 L=[26,45,50,55,60,64], R=[33,40,49,55,58,64], M=[26,45,50,54,64,69])
timeline=[]
def passage(a,b,prog,mag=.82,motion=0,beatcount=0):
    timeline.append((a,b,prog))
    step=(b-a)/len(prog)
    for j,name in enumerate(prog):
        chord=harm[name]
        f=a+j*step
        sub(f-.24,chord[0],step+1.033,mag*.107)
        for i,(v,pan) in enumerate(zip((.069,.064,.045,.042,.032),(-.31,.37,-.69,.51,.16))):
            bow(f-.67+.181*i,chord[i+1],step+1.36-.112*i,v*mag,pan,motion)
        if beatcount:
            for l in range(beatcount):
                tt=f+l*step/beatcount
                fac=mag*.95*(1.13 if not l%4 else .76 if l%2 else .885)
                if motion>.44 or not l%2:pluck(tt,chord[0]+12,.136*fac,0,.103,7.2)
                if motion>.63 and l%4 in (0,3):drum(tt,fac*.141,0)
                if motion>.45 and (l%4==2 or l%4==3):tick(tt,.049*fac,u(-.82,.82))
                if motion>.25:
                    offset=(l%3==0)*12
                    pluck(tt+.5*step/beatcount,chord[(l*5+j)%4+2]+offset,.078*fac,.38*math.sin(l*1.27),.55,9)
                if motion>.71:
                    pluck(tt,chord[2+(l%4)]+12,.074*fac,-.49*math.cos(l*.6),.39,8.21)
                    tick(tt+.75*step/beatcount,.023*fac,u(-.81,.81),7160)
def motif(start,d,notes,weight=.106,axis=-.36):
    for j,(o,k) in enumerate(notes):
        key(start+d*o,k,weight*(.77+.29*math.cos(.74*j)),axis*math.cos(.97*j))
lead=[(0,74),(.91,69),(1.57,76),(3.2,65),(4.75,72),(5.1,69)]
lead2=[(0,74),(.5,69),(1.36,77),(2.93,76),(4.7,72),(5.67,64),(6.76,62)]
# I. Crosswalk; a small theme the viewer will hear again after 318 seconds.
passage(0,15.5,"LD",.69,.16)
passage(15.5,26,"BX",.73,.22)
passage(26,40,"DG",.94,.83,8)
motif(1.32,2.46,lead,.105)
key(10.1,50,.079,.31)
motif(16.11,1.43,[(0,81),(.64,76),(2.11,72),(2.69,69),(4.44,63)],.077)
key(25.96,38,.177);key(26.3,62,.095);key(30.6,76,.119,.5)
# II. The material of the road
passage(40,58,"GDC",.73,.51,6)
passage(58,82,"HBDE",.83,.39,6)
motif(40.43,1.72,lead2,.084)
motif(59,.88,lead,.12)
for j in range(9):chime(69+j*1.241,[76,81,86,81,89,86,81,76,74][j],.044,math.cos(1.72*j)*.55)
# III. Speed
passage(82,94.5,"BH",.83,.25)
passage(94.5,106,"CF",.96,.82,10)
passage(106,116,"DR",.88,.59,6)
motif(82.18,1.54,[(0,69),(.5,74),(1.02,81),(3.54,77),(4.4,72),(5.26,81)],.121)
for t,k in ((94.5,79),(97.375,76),(100.25,77),(103.125,72),(106,69),(106,62)):key(t,k,.101,-.35)
# IV. The slit experiment, kept small and dry
passage(116,134,"DLE",.483,.21)
passage(134,146,"XL",.55,.21,5)
passage(146,156,"GA",.77,.36,6)
for j in range(109):
    a=124+10*math.sqrt((j+.29)/109)
    tick(a,.035+u(0,.045),u(-.87,.87),u(920,3020))
for j in range(10):chime(116+j*1.581,[74,81,86,81,84,74,80,77,79,76][j],.036,u(-.8,.8))
for j in range(4):
    for s in (-1,1):chime(146+j*2.069+s*.022,[67,83,77,81][j],.065,s*.62)
# V. Gravity, a six-part inversion played against the rotational motion
passage(156,166,"HF",.94,.46,6)
passage(166,182,"DCX",.86,.37,6)
passage(182,190,"B",1.16,.44,8)
motif(156.31,1.45,lead2,.108)
motif(167.1,1.8,[(0,77),(1.05,76),(3.53,69),(5.72,63)],.103)
motif(182.2,1.04,[(0,69),(.94,72),(1.64,77),(2.81,81),(3.66,76),(4.85,74)],.11)
# VI. Gravitational wave
passage(190,198,"L",.71,.17)
passage(198,207.8,"DX",.85,.91)
for j in range(39):
    t=198+9.8*(1-(1-j/39)**1.99)
    drum(t,(.071+j*.0031),.32*math.sin(j),26+j*.38)
    pluck(t,[50,69,63,45][j%4]+12,.066,-.39,.45,11)
y=T(1.88);freq=53+154*(y/1.88)**3
add(205.94,sn(w*np.cumsum(freq,dtype=np.float64)/S)*.142*shape(y,1.65,.1))
passage(209,222,"EB",.61,.25,5)
for j in (0,1):key(212.4+j*.73,76+j*5,.11,(-1)**j*.61)
# VII. Event horizon, harmonic suspension; the meter loses one beat as we cross the surface
passage(222,243,"DGEX",1.014,.85,8)
passage(243,255,"LH",.91,.65,7)
passage(255,268,"CG",.76,.56,6)
motif(222.39,1.57,lead,.11)
motif(232.1,1.361,[(0,67),(1.96,70),(3.13,76),(5.2,75)],.091)
motif(244.51,1.68,lead2,.106)
motif(256.12,1.91,[(0,67),(1.95,72),(3.1,69),(4.05,65)],.091)
print('Music through the event horizon',flush=True)
# VIII. Sight, then blind spot: minimal rhythmic distractions during the test
passage(268,278,"E",.53,.16)
passage(278,298,"DL",.33,.16)
passage(298,309,"XB",.835,.81,8)
for j in range(23):
    tt=268.436+1.277*j
    drum(tt,.084,.016,36)
    drum(tt+.214,.052,-.008,34)
for j in range(21):
    chime(298.74+j*.398,[74,79,76,75,81,86,84][j%7],.036,u(-.68,.68))
# IX. A broken memory. All three loops share the same phrase.
passage(309,318,"XA",.85,.57,5)
passage(318,331.5,"DDD",.64,.36)
passage(331.5,346.5,"XRE",.84,.81,8)
passage(346.5,352,"L",.47,.34)
for j in range(3):
    at=318+j*4.5
    motif(at,.659,lead,.095)
    for k in range(9):tick(at+.5*k,.073,u(-.33,.33),1190)
    if j==2:chime(at+.681,88,.087,.43)
    reverse(at+4.5,.31,.121,.53)
for j in range(68):
    start=u(331.48,340.69);k=u(.018,.246)
    y=T(k)
    noise=hiss(len(y),261,3906)*.51+np.sign(sn(w*u(75,331)*y))*.16
    noise*=np.round((1+sn(w*y*u(2,21)))*.66)
    add(start,noise*shape(y,.001,.009)*u(.018,.068),u(-.81,.81))
# X. An auditorium of worlds. Recapitulation at nearly double speed.
passage(352,365,"BD",.76,.39,7)
passage(365,374.5,"EC",.78,.58,6)
passage(374.5,384,"XR",.846,.639,7)
passage(384,395,"HC",1.,.81,9)
passage(395,405,"DL",.956,.57,7)
passage(405,416,"BG",1.14,.93,10)
passage(416,430.28,"FER",1.1,.96,9)
motif(352.42,1.87,lead2,.101)
motif(365.11,1.34,[(0,76),(.51,70),(1.5,67),(3.51,72),(4.52,79)],.101)
motif(374.83,1.26,[(0,75),(.91,69),(1.61,81),(4.56,76)],.099)
motif(384.17,1.53,[(0,77),(.44,81),(.95,84),(3.51,86),(4.3,84),(5.3,79)],.117)
motif(395.23,1.37,lead2,.119)
motif(405.11,1.36,lead2,.113)
motif(416.15,1.47,[(0,77),(.6,72),(1.5,84),(3.17,76),(4.42,82),(6.2,81),(7.6,85),(8.78,88)],.139)
# Scene punctuation. The chirp is synthesized and not a field recording.
for ts,mag,k,d in [
 (9,.119,26,.36),(15.5,.17,34,1.2),(26,.41,26,2.8),(40,.155,31,1.41),
 (47.6,.236,26,.72),(58,.276,34,1.1),(69,.221,28,1.7),(82,.38,34,2.04),(94.5,.275,24,2.21),
 (106,.3,26,1.25),(116,.124,26,.92),(134,.172,26,.72),(146,.185,31,.75),
 (156,.414,34,2.31),(166,.378,26,2.02),(175.8,.217,26,2.31),(182,.36,34,2.),
 (190,.194,26,.96),(198,.254,26,1.37),(207.83,.47,26,1.15),(222,.46,26,2.49),
 (243,.31,26,2.42),(255,.26,24,1.61),(268,.14,28,.81),
 (298,.321,26,1.18),(309,.218,26,1.01),(331.5,.339,26,.42),(341,.36,28,2.39),
 (346.5,.269,26,1.),(352,.28,34,1.35),(365,.239,28,.73),(374.5,.285,26,1.1),
 (384,.336,34,1.55),(395,.26,26,1.65),(405,.26,34,.88),(416,.34,29,2.15),
 (421,.245,28,.63),(425.22,.296,33,.51),(427.9,.36,33,.52)]:
    reverse(ts,d,mag*.302,.29)
    hit(ts,mag,k)
for ts in [15.54,47.58,70.,94.53,106,146,166,207.74,222.33,243,298.,341.,384.,405.,416.]:
    wind(ts-.25,3.2,42,170,.043,-.28,.27,2.31)
    wind(ts-.12,2.,890,4780,.022,.66,.218,1.68)
def rain(start,d,gain=.63):
    for pn in (-.88,.85):
        wind(start,d,1250,7040,gain*.021,pn,.6,2.1)
        wind(start,d,210,1333,gain*.026,pn,.83,1.12)
        wind(start,d,45,254,gain*.024,pn,.5,2.07)
    for j in range(int(d*24)):
        x=u(0,d)
        y=T(u(.039,.161))
        f=u(400,2290)
        body=sn(w*f*y*(1+u(.34,1.5)*y))*.62+hiss(len(y),391,6810)*.6
        add(start+x,body*shape(y,.001,.014)*np.exp(-74*y)*gain*u(.002,.037)*min(1,x,d-x),u(-1,1))
def step(at,gain):
    wind(at,.174,122,329,gain*.32,-.16,.016,.15)
    wind(at+.042,.169,320,4142,gain*.14,.21,.048,.11)
    y=T(.148)
    add(at,sn(w*y*(88-103*y))*.47*gain*shape(y,.006,.13)*np.exp(-13*y))
rain(0,17.2,.93)
rain(309,23.,.55)
rain(346.5,9.,.63)
for j in range(11):step(.72+.791*j,.139+.061*math.sin(math.pi*j/11))
for t in (318,322.5,327):
    for j in range(5):step(t+.374+.762*j,.13)
    chime(t+.17,79,.071,.63)
for j in (0,1):
    wind(4.31+j*.64,5.13,61,352,.045,j*1.55-.82,1.8,2.58)
    wind(8.23+j*.5,4.25,261,3563,.028,j*1.41-.61,1.2,2.24)
# Instantaneous cut from the nested theatre to a single listener.
out[N(430.76):N(431)]*=np.linspace(1.,0.,N(.24),dtype='float32')[:,None]
out[N(431):]=0
for tt,n in ((431.4,1.),(435.5,.88),(439.61,.95),(444.73,.81),(450.86,.54),(455.91,.61),(461.9,.72)):
    wind(tt,1.31,351,2030,.027*n,-.21,.87,.46)
    wind(tt,1.2,831,4310,.011*n,.22,.73,.48)
    wind(tt+1.61,1.91,175,940,.023*n,.04,.3,1.57)
    wind(tt+1.61,1.76,790,2341,.015*n,-.16,.63,1.14)
for j in range(12):
    drum(431.3+j*1.24,.086,.0,33)
    drum(431.51+j*1.24,.045,.0,31)
rain(442.53,25.07,.57)
for j in range(16):step(444+.776*j,.072+.098*math.sin(.192*j))
motif(447.41,2.12,lead,.067)
key(460.57,62,.071,.31,6.71)
key(463.1,76,.033,-.39,5.)
wind(468.25,.49,171,461,.049,.03,.05,.42)
chime(468.28,86,.036,.2)
key(471.57,50,.068,0)
key(473.57,62,.067,0)
key(473.57,76,.034,.31)
sub(473.57,26,5.61,.067)
# Low-noise tail, -2.56dB soft peak ceiling, AAC stereo 48k.
out[-N(1.6):]*=np.linspace(1.,0.,N(1.6),dtype='float32')[:,None]
amp=float(sys.argv[1]) if len(sys.argv)>1 else 2.45
file='work/score-tmp.m4a'
cmd='ffmpeg -v error -nostdin -y -f f32le -ar 48000 -ac 2 -i pipe:0 -c:a aac -b:a 224k -movflags +faststart'
p=sp.Popen(cmd.split()+[file],stdin=sp.PIPE)
for b in range(0,L,S*4):
    v=out[b:b+S*4]
    v[:]=np.tanh(v*(amp/.744))*.744
    p.stdin.write(v)
p.stdin.close();assert p.wait()==0
os.replace(file,'work/score.m4a')
print('Encoded 480.000 s stereo / 48 kHz; amplitude',amp,'post limiter',np.min(out),np.max(out))
