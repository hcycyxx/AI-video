"""Soundtrack: 'Undertow / 潮声未绝'. Composed at 48 kHz; opening underwater
suspense in D and three notes (D - Eb - A) which resolve to D - E - A.
This script + orchestra.py synthesize every voice and acoustic space offline.
No sound libraries, samples or input WAV required. Run: python score.py
"""
from orchestra import *
import gc
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.signal import sosfiltfilt

# Separate orchestral and action returns with continuous underwater noise and a
# rhythmic, bright metal flight under each entrance. Like a string band, not a
# hard-cut loop: section leaders have independent breaths and bow directions.
def breath(at,d,m,g,p=0,open=.5):
    t=tt(d); f=note(m)
    fm=unit(fbc(noise(t),6))
    z=np.zeros_like(t)
    for j in range(5):
        a=uni(0.,6.28);b=uni(0.,6.28)
        q=TAU*(f*(1+uni(-.0046,.0046))*t+uni(-.12,.12)+
             .059*sin(t*uni(19.,27.)+b)+.01*fm+.063*sin(t*5+a))
        z+=(sin(q)+.337*sin(q*2+a)+.262*sin(q*3+b)+.09*sin(q*4)+.109*open*sin(q*6))*(1.+.08*sin(4.2*t+a))
    z=fbc(z,min(f*4.4+234,3800))+unit(fbc(noise(t),670,3400))*.058
    env=fade(t,d,min(d*.42,.83),min(1.53,d*.41))*(.82+.174*sin(3.43*t/d))
    add(at,unit(z)*env,g,p,.8,.0071*p)

def bow(at,d,m,g,p=.0,soft=False):
    # An interleaved, perpetually rebowed ensemble: a rosin bite, a vibrato
    # that starts late, resonant corpus bands, three offset players.
    t=tt(d);u=t/d;f=note(m);z=np.zeros_like(t)
    for j in range(3 if d<1.7 else 4):
        wt=uni(27.3,36.1);k=uni(0.,6.2832);pitch=f*uni(.995,1.005)
        p0=TAU*(pitch*t+.097*(pitch/500)**.62*sin(wt*t+k)*smooth(u,.04,.47)+uni(.02,.98)+.138*exp(-66*t))
        x=np.zeros_like(t)
        for h in range(1,min(15,int(7400/f))):
            freq=pitch*h
            gain=(1.13+1.22*exp(-.5*((freq-535)/168.)**2)+1.64*exp(-.5*((freq-1840)/371.)**2)
                  +.951*exp(-.5*((freq-3070)/315.)**2))/(h**(1.32 if soft else 1.06))
            x+=gain*sin(h*p0+uni(-.77,.77))
        z+=x*(.72+.23*sin(t*uni(3,9)+k))
    z+=unit(fbc(noise(t),1473,4895))*(.083+.52*exp(-t*62.))
    z=fbc(z,2933 if soft else 5517)
    env=fade(t,d,min((.266 if soft else .081),d*.289),min(.435,d*.297))*(.817+.135*sin(u*3.14))
    add(at,unit(z)*env,g,p,.62,.011*p)
def glass(at,m,g,p=.0,d=4.3):
    # Felt hammers and a slightly stretched upper register, with two detuned
    # sympathetic strings. The long decay can float into the next note.
    t=tt(d);f=note(m);z=np.zeros_like(t)
    for j,offset in enumerate([.999,1.000367]):
        for k,vel in enumerate([.83,.531,.275,.087,.069,.045,.018,.017,.008],1):
            partial=f*offset*k*(1.+.000111*k*k)
            z+=vel*sin(t*TAU*partial+uni(-.81,.4))*exp(-(1.01+.199*k+.012*k*k)*t*(f/391.995)**.327)
    z+=.211*unit(fbc(noise(t),139,2780))*exp(-61*t)
    add(at,z*fade(t,d,.007,min(.68,d*.27)),g,p,.84,.01*p)
def whale(at,d,m,h,g,p):
    # Long, bowed formant portamento, with a sub-octave and a quiet breath
    # behind the focus. No human voices.
    t=tt(d);a=t/d
    bend=smooth(a,.052,.73)-.234*smooth(a,.732,.986)
    fq=note(m+(h-m)*bend+.17*sin(t*5.18)+.81*exp(-t*4.1)+.055*unit(fbc(noise(t),6)))
    phase=np.cumsum(fq,dtype=np.float64)*(TAU/sr)
    z=sin(phase+.218*sin(phase*2+.133))+.281*sin(.5*phase)+.352*sin(2*phase)+.113*sin(3*phase)
    z+=.241*unit(fbc(noise(t),103,416))+.041*unit(fbc(noise(t),523,901))
    add(at,unit(z)*fade(t,d,d*.33,d*.556),g,p,.97,.015*p)
def shard(at,m,g,pan,d=.39):
    t=tt(d);f=note(m)
    r=noise(t);z=.26*unit(fbc(r,280,1813))*exp(-57.*t)
    for n,k in [(1,.739),(2.049,.382),(3.354,.173),(5.067,.108),(8.71,.07)]:
        z+=k*sin(TAU*f*n*t+.307*exp(-81*t))*exp(-t*(5.+2.*n))
    add(at,z*fade(t,d,.0011,d*.29),g,pan,.488)
def vein(at,d,g,pan):
    t=tt(d);x=unit(fbc(noise(t),97,531))*.66+unit(fbc(noise(t),436,1303))*.27+unit(fbc(noise(t),1600,6100))*.117
    add(at,x*fade(t,d,.16*d,.58*d)*(.84+.09*sin(t*27.1)+.07*sin(t*37.8)),g,pan,.44)
def braam(at,d,m,g,p=0):
    t=tt(d);x=np.zeros_like(t)
    f=note(m)
    for i in range(3):
        q=t*uni(.992,1.008)*f
        a=TAU*(q+.188*exp(-13.77*t)+.025*sin(19.71*t)+uni(.041,.91))
        x+=fbc(.71*sin(a)+.291*sin(2.01*a)+.721*clip(2.56*sin(a+.49*sin(a))),1160)
    add(at,unit(x)*fade(t,d,.083,.49*d),g,p,.65)
def rail(at,g,pan):
    t=tt(.245)
    z=unit(fbc(noise(t),144,1124))*exp(-44*t)+.551*unit(fbc(noise(t),1447,7311))*exp(-73*t)
    z+=sin(TAU*(93*t+.611*(1.-exp(-50*t))))*exp(-25*t)
    z+=.39*sin(TAU*(3142.6*t+.031*sin(17*t)))*exp(-28.8*t)
    add(at,z*fade(t,.245,.00081,.084),g,pan,.56)
def cave_echo(x,dA,dB,r):
    for i,j in [(0,1),(1,0)]:
        delay=round([dA,dB][i]*sr)
        x[delay:,i]+=r*x[:-delay,j].copy()

print('I / eyes',flush=True)
# Sound bed: the same physical space never cuts out at a music edit.
for c in [-.64,.64]:
    t=tt(50);k=sin(t*1.37+3*c)+sin(t*.664)
    m=unit(fbc(noise(t),54,147))*.39+unit(fbc(noise(t),122,537))*.25+unit(fbc(noise(t),857,3207))*.05
    travel=.45+.54*smooth(t,0.,3.)+.523*smooth(t,14.,17.45)-.81*smooth(t,26.3,30.)
    add(0,m*travel*(1.+.08*k)*fade(t,50,.035,2.2),.027,c,.33)
    del t,m,travel,k
for at,d,m,g,p in [(.01,4.82,38,.037,-.071),(.031,5.13,57,.025,.48),(.618,3.851,63,.013,-.52),
             (1.61,2.86,69,.017,-.21),(1.91,2.68,70,.012,.53)]:
    breath(at,d,m,g,p)
boom(.019,.554,.94);hide(.049,84,.45,-.31,True)
glass(.083,50,.081,-.14,3.8)
shard(.17,86,.043,.29);air(.192,.77,.237,-.26);shard(.41,81,.039,-.68)
sweep(.61,1.5,.38,.27,True)
lowdrum(1.520,.815);lowdrum(1.673,.393,True,.16)
ping(1.521,587.33,.583,-.34);ping(1.664,622.25,.443,.38)
glass(1.538,75,.059,-.35,2.6);glass(2.16,69,.064,.22,2.6)
for pos in [2.174,2.759]:
    lowdrum(pos,.51);lowdrum(pos+.126,.325,True,.106)
scream(2.541,1.85,46.31,.673,-.157);braam(2.93,1.58,26,.056,.1)
sweep(2.24,4.197,1.15,.31,True);sweep(3.34,4.177,1.,-.66)
bellow(2.921,1.67,38,.52,-.16)
for j,k in enumerate([2.94,3.208,3.439,3.629,3.79,3.921,4.025,4.12]):
    hide(k,89+j*7,.243+j*.055,(-1)**j*.417)
    rail(k+.024,.035+j*.004,(-1)**j*.569)
# Acceleration: all beats fit a camera event, not a single metronome.
# Each bar continues the same rhythmic cell across the picture cut.
timing=[(4.25,6.14,5,26),(6.14,7.32,3,26),(7.32,8.88,4,22),(8.88,10.58,4,21),
        (11.91,13.07,3,26),(13.07,14.30,3,26),(14.30,15.28,3,22),(15.28,16.33,3,24),(16.33,17.45,3,21),
        (17.45,19.53,6,26),(19.53,22.27,8,22),(22.27,24.52,7,24),(24.52,27.70,10,21)]
# Sustained parts glide under the pursuit. The high Eb reappears over
# A as a b5 before resolving one semitone at the cave's end.
for a,b,low,chord in [
 (3.77,7.68,38,[50,57,62,65]), (6.95,9.41,34,[50,58,62,65]),
 (8.37,10.94,33,[52,57,61,67]),(10.42,12.47,33,[52,58,61]),
 (11.69,14.76,38,[50,53,57,62]), (13.87,15.68,34,[50,53,58,62]),
 (14.94,16.67,36,[48,55,60,64]), (15.97,17.83,33,[49,52,57,64]),
 (17.12,19.87,38,[50,57,62,65]), (19.06,22.84,34,[50,53,58,65]),
 (21.87,25.01,36,[48,55,60,64]), (23.94,27.94,33,[49,52,57,64]),
]:
    for j,n in enumerate(chord):breath(a+.023*j,b-a,n,.012+.003*(j in [1,2]),[-.59,.6,-.31,.31][j])
    bow(a,b-a,low,.023,.23,True)
print('II / pursuit',round(perf_counter()-s0,2),flush=True)
cells={26:[0,7,12,0,1,12,0,7,0,7,12,1,0,7,3,0],22:[4,7,12,4,0,12,0,7,0,4,7,16,12,4,7,0],
       24:[0,7,12,0,4,12,0,7,0,7,12,4,0,7,2,4],21:[0,7,12,0,4,12,0,7,0,7,12,4,0,7,13,0]}
offset=0
for m,(a,b,n,root) in enumerate(timing):
    beat=(b-a)/n
    strength=[.85,.82,.99,.87,.84,.849,.963,.92,1.08,1.06,.98,1.04,1.09][m]
    if m in [0,4,9,11]:
       boom(a,.771,1.24);crash(a,.72,.43);crash(a+.014,.62,-.52)
       braam(a,1.409,root+12,.074,-.18)
    else:
       crash(a+.006,.452,-.46,.9);hide(a+.026,131,.57,.57)
    bellow(a,beat*(2.375 if m<8 else 3.144),root+12,.62,.21*(-1)**m)
    if m>=9:bellow(a+beat*3.28,beat*1.778,root+19,.582,.089)
    for i in range(n):
        t=a+i*beat
        if m==3 and i>=3:continue
        if m==12 and i>=8:continue
        q=offset+i; heavy=(i==0 or q%4==2)
        if heavy or m>=8 or i==n-1:
            lowdrum(t,strength*(.93 if i==0 else .719))
            if i==0:
                hide(t+.013,73.3,1.07,-.34,True)
                hide(t+.032,110,.79,.39)
        if q%4 in [1,3]:
            crack(t+.006,.668 if m<9 else .83,.09)
            hide(t+.027,137,.576,-.45)
        if q%2==0 or m>5:
            hide(t+.5*beat,98.2,.624,.475*(-1)**q)
        if q%4==3:lowdrum(t+.728*beat,.437,True,-.094)
        for frac,vel,p in [(0.,.66,-.47),(.5,.386,.46)]:
            rail(t+frac*beat,strength*vel*.116,p)
            if m>=9:rail(t+frac*beat+.072,.024,-p)
        bass(t,beat*.935,root,strength*(.92 if heavy else .763))
        for j in range(2):
            kk=(q*2+j)%16;v=t+.5*beat*j
            nn=root+24+cells[root][kk]
            inten=(.91 if kk%4 in [0,3] else .5 if j else .754)*strength
            sing(v+uni(.001,.006),.521*beat,nn,.832*inten,-.61,True)
            if j==0 or m>=7:
                sing(v+.012,beat*.534,nn+(12 if kk%3==0 else -12),.571*inten,.55,True)
            if kk%4 in [1,3] or m>=7:
                hats(v+.007,.468,.31*(-1)**q)
            if m>=9 and kk%4 in [0,3]:
                hats(v+.25*beat,.28,-.49,.052)
            if kk%4==0:shard(v+.013,nn+19,.04,.31,.349)
        if i==0 or i%4==3:
            vein(t-.07,.276,.023,.69*(-1)**q)
    offset+=n
    if m in [0,2,5,7,8,9,10,11]:sweep(b-.769,b-.011,.691,.44*(-1)**m)
# Legato theme over the ostinato. Notes deliberately overlap by a few frames.
for at,k,score in [
 (4.25,.378,[(74,2),(75,1),(69,2)]),(6.14,.39333,[(72,1),(70,1),(69,1)]),
 (7.32,.39,[(74,1),(75,1),(77,1),(81,1)]),(8.88,.425,[(76,2),(73,1),(70,.526)]),
 (11.91,1.16/3,[(62,1),(63,1),(57,1)]),(13.07,.41,[(69,1),(74,2)]),
 (14.30,.98/3,[(70,1),(72,1),(74,1)]),(15.28,.35,[(79,1),(76,2)]),
 (16.33,1.12/3,[(76,1),(77,1),(81,1)]),
 (17.45,2.08/6,[(74,2),(75,1),(81,1),(77,1),(76,1)]),
 (19.53,2.74/8,[(74,2),(77,1),(81,1),(82,2),(81,1),(77,1)]),
 (22.27,2.25/7,[(79,2),(81,1),(84,1),(86,1),(84,1),(79,1)]),
 (24.52,.318,[(81,1),(82,1),(85,1),(88,1),(89,1),(88,1),(85,1),(81,2)])]:
    for n,num in score:
        d=k*num
        bow(at,d+.113,n,.037,.37)
        bow(at+.016,d+.16,n-12,.026,-.352)
        at+=d
# Breath and claws pass outside the strings. Lower pitch the closer the mouth.
scream(4.036,1.91,55.17,.631,-.297);sweep(5.378,6.128,.622,.26,True)
air(6.142,.761,.497,-.59);sweep(6.73,7.314,.861,.267,True)
scream(7.36,1.46,55.43,.73,.254)
scream(8.869,1.61,45.9,1.07,-.23)
sweep(9.163,10.535,1.111,.31,True);sweep(9.891,10.56,1.06,-.48)
# Contact and tensile failure are physically distinct: a wet, low blow behind
# the camera; metal strains audibly for 400 ms; an axle cracks at screen right.
boom(10.58,1.263,.643);lowdrum(10.58,1.436)
hide(10.591,91.2,1.21,-.54,True);hide(10.622,132.9,.784,.061)
crack(10.589,.86,-.41);vein(10.578,.721,.084,-.38)
metal(10.594,234.21,1.02,-.31,.503);metal(10.628,412.89,.59,-.46,.43)
for f,v,k in [(117.,.042,-.293),(248.,.031,.15),(511.,.024,.29),(739.,.011,.38),(1116.,.008,-.09)]:
    d=.41;t=tt(d)
    sweepf=f*(1.-.43*t/d+.111*sin(29*t)+.017*unit(fbc(noise(t),81)))
    phase=np.cumsum(sweepf,dtype='d')*TAU/sr
    add(10.59,clip(sin(phase)+.289*sin(phase*2.15))*fade(t,d,.061,.032),v,k,.42)
boom(10.98,1.159,.55);lowdrum(10.98,.829);crack(10.98,1.21,.29);crack(11.007,.81,.63)
metal(10.981,677.,1.624,.331,.917);metal(10.998,1413.,.817,-.314,.627)
for j in range(33):
    t=uni(0.,.691)
    metal(10.992+t,uni(612.,3471.),uni(.233,.587)*exp(-2.3*t),.538-.906*t,.181)
sweep(11.31,11.898,.962,.11,False);scream(11.75,1.41,53.9,.923,-.22)
shard(11.918,55,.234,.34,.55);lowdrum(11.906,.749)
scream(13.156,1.373,73.41,.617,.169);scream(14.519,1.718,55.,.743,.28)
scream(15.936,1.523,38.,1.136,-.261);sweep(15.117,17.424,.877,.208,True)
sweep(16.391,17.409,1.26,-.32)
bellow(16.488,.964,33,.718,.25);metal(17.452,311.,.941,.31,1.03)
lowdrum(17.467,.593);air(17.451,1.121,.521,.15)
# Alternating rock ribs, early reflections and an air lock that opens on A.
for j,at in enumerate(np.linspace(17.524,27.096,33)):
    pan=.71*(-1)**j
    vein(at,.27,.021,pan)
    if j%2==0:metal(at+.018,620.+uni(-21,21),.361,pan,.263)
sweep(20.55,22.24,.692,-.42,True);sweep(23.553,24.48,.89,.31,True)
sweep(24.742,27.349,.89,-.343,True);sweep(26.19,27.439,.63,.53)
for j,at in enumerate([26.496,26.69,26.864,27.005,27.114,27.203,27.279,27.34]):
    hide(at,114+j*7,.43+j*.025,(-1)**j*.33);crack(at,.391,-.1)
print('III / gravity',round(perf_counter()-s0,2),flush=True)
now=tt(50.)
def duck(a,b,c,d,g):
    return 1.-smooth(now,a,b)*(1.-smooth(now,c,d))*(1.-g)
# Only the dry chase signal ducks: leave the room and bow reverb in the gaps
# so every transient belongs to one continuous performance.
level=duck(4.046,4.182,4.21,4.25,.268)*duck(10.369,10.499,10.56,10.58,.273)
level*=duck(10.885,10.926,10.972,10.981,.582)*duck(11.595,11.757,11.831,11.909,.446)
level*=duck(17.362,17.398,17.416,17.45,.551)
level*=1.-.826*smooth(now,27.092,27.689)
direct*=level[:,None]
# Acoustic perspective: 120 ms cross-slap only while inside the tunnel.
slap=direct*(smooth(now,17.434,17.979)*(1.-smooth(now,26.732,27.649)))[:,None]
cave_echo(slap,.108,.146,.22);cave_echo(slap,.239,.286,.104)
direct+=slap-direct*(smooth(now,17.434,17.979)*(1.-smooth(now,26.732,27.649)))[:,None]
del slap
# Whalesong mirrors the same D and A. The opening half step rises by a
# whole step now: D major instead of Phrygian. The bass stabilizes on D.
for at,d,m,g,p in [(25.47,6.09,57,.029,.29),(26.17,5.54,64,.028,-.57),
                   (26.81,6.91,74,.018,.51),(26.892,6.74,50,.035,.096)]:
    breath(at,d,m,g,p)
swell=tt(3.61)
add(26.378,unit(fbc(noise(swell),711,3800))*fade(swell,3.61,1.34,2.33),.027,.41,.92)
glass(27.703,74,.133,.197,5.04);glass(27.747,62,.096,-.31,4.92)
glass(27.804,69,.058,.613,4.73);ping(27.72,1174.65,.139,.37)
whale(29.06,3.66,50,45,.038,-.36)
whale(31.921,5.764,50,57,.056,.43)
whale(36.93,4.756,57,54,.051,-.369)
whale(42.046,5.716,52,50,.033,.29)
# Single long answer high above the train, in a delayed second register.
for at,d,m,h,g,p in [(33.12,3.761,62,69,.016,.63),(35.592,3.68,69,66,.017,-.55),
                      (40.613,4.66,62,54,.013,-.37)]:
    whale(at,d,m,h,g,p)
def chord(at,b,m,tones):
    d=b-at
    for j,n in enumerate(tones):
        p=[-.67,.26,-.36,.59,.121][j]
        breath(at-.61+.037*j,d+1.846,n,.0167,p,.721)
        if j in (0,2,3): bow(at-.269+.013*j,d+1.132,n,.0128,p,True)
    breath(at-.59,d+1.863,m,.029,.012)
    glass(at,m,.069,-.11,d+1.207)
    for j,n in enumerate(tones):
        glass(at+.022+.041*j,n,.038-.0024*j,[-.31,.34,-.49,.44,.15][j],d+1.63)
for data in [(27.7,30.54,38,[50,57,62,64,66]),
             (30.54,33.38,35,[50,54,59,62,69]),
             (33.38,36.22,31,[47,55,57,62,67]),
             (36.22,39.06,33,[49,52,57,62,64]),
             (39.06,41.90,35,[50,54,57,62,66]),
             (41.9,44.74,31,[47,50,55,62,69]),
             (44.74,46.16,33,[45,52,57,59,64]),
             (46.16,50.78,38,[50,57,62,64,66])]:
    chord(*data)
for j,ns in enumerate([[None,76,81,None],[78,None,76,74],
                      [71,74,None,78],[76,None,73,69],
                      [74,76,81,78],[79,None,78,74],
                      [76,73,74,None]]):
    for k,n in enumerate(ns):
        if n is None:continue
        at=27.7+(4*j+k)*.71
        if abs(at-46.16)<.001:continue
        glass(at+uni(-.012,.009),n,.091 if k==0 else .068,-.27+.19*k)
        if k in (0,2):glass(at+.04,n-12,.041,-.21)
for a,d,m,v,p in [(28.41,1.661,76,.021,-.25),(29.12,1.963,81,.017,.35),(30.54,2.41,78,.019,.29),
                    (32.197,2.131,74,.023,-.41),(33.429,2.85,71,.019,-.21),
                    (35.483,2.231,69,.024,.24),(37.24,2.511,73,.023,-.21),
                    (39.06,2.931,74,.018,.33),(40.431,2.451,81,.017,-.38),
                    (41.923,2.731,79,.018,.32),(44.419,1.797,76,.018,-.28),(46.133,3.814,74,.016,.37)]:
    bow(a,d,m,v,p,True)
for a,n,pan in [(32.11,81,.53),(36.48,86,-.45),(41.95,83,.41),(45.75,81,-.27),(46.16,74,.02)]:
    glass(a,n,.047 if n>78 else .087,pan)
    glass(a+.026,n+12,.016,-pan)
    vein(a-.42,1.64,.009,pan)
for j in range(45):
    at=28.1+j*.479
    rail(at,.022-.011*smooth(at,28.1,43),.34*(-1)**j)
# Reflections carry the same timbre across attack and release. Larger and
# less enclosed after the aperture: longer tails, less metallic slap.
for c in [0,1]:
    for post in [False,True]:
        rt=tt(3.746 if post else 1.934)
        ir=fbc(noise(rt),182,5700 if not post else 7720)*exp((-2.03 if post else -3.29)*rt)*smooth(rt,.012,.043)
        ir*= (.492 if post else .38)/np.sqrt(np.sum(ir*ir))
        for i,v in [(.037,.17),(.066,.131),(.111,.103),(.189,.094)]:
            ir[round((i+.01151*c)*sr)]+=v
        win=smooth(now,25.69,28.19)
        feed=room[:,c]*.81+room[:,1-c]*.19
        direct[:,c]+=fftconvolve(feed*(win if post else 1.-win),ir,'full')[:len(direct)]
    direct[:,c]=fbc(fbc(direct[:,c],-27.),16130)
# Sparse water mass under the whale, silent at the very final cut.
raw=direct
sec=np.sqrt(np.mean(raw.reshape(50,-1)**2,axis=1))
print('raw RMS',np.round(20*np.log10(sec+1e-8),1),flush=True)
env=np.sqrt(np.maximum(1e-7,uniform_filter1d(np.mean(raw**2,1),int(sr*.576))))
gain=(.118/np.maximum(env,.030))**.488
gain=np.clip(gain,.467,1.54)
gain*=.93+.061*smooth(now,3.19,4.248)+.043*smooth(now,16.81,17.45)-.12*smooth(now,26.83,28.09)
gain*=1.-smooth(now,47.26,49.969)
gain*=smooth(now,.0,.009)
master=raw*gain[:,None]
# Ten-ms look-ahead peak guard with a thirty-ms release; do not flatten
# or hard-clip the wide final chords. The delivery mix is 24-bit stereo.
master*=1.17
peak=maximum_filter1d(np.max(np.abs(master),axis=1),int(sr*.052))
lim=np.minimum(1.,.816/(peak+.00001))
lim=uniform_filter1d(lim,int(sr*.028))
master*=lim[:,None]
print('peak',np.max(np.abs(master)), 'RMS',np.round(10*np.log10(1e-8+np.mean(master.reshape(50,-1)**2,axis=1)),1),flush=True)
sf.write(folder/'undertow.wav',master,sr,'PCM_24')
print('finished',round(perf_counter()-s0,2),flush=True)
