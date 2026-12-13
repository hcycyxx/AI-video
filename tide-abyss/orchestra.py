from pathlib import Path
from math import cos,sqrt,pi
from time import perf_counter
import os
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
import soundfile as sf
import subprocess,sys,json
s0=perf_counter()
folder=Path(__file__).parent
sr=48000
TAU=2*pi
note=lambda n:440*2**((n-69)/12)
rng=np.random.default_rng(117938)
sin=np.sin; exp=np.exp;uni=rng.uniform
def tt(d):
    return np.arange(int(sr*d),dtype='f') / sr
def noise(t):
    return rng.standard_normal(len(t),dtype=np.float32)
def smooth(x,a,b):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u**2*(3.-2.*u)
def fbc(x,a,b=0):
    h=butter(2,[a,b] if b else abs(a),fs=sr,btype='bandpass' if b else 'lowpass' if a>0 else 'highpass',output='sos')
    return sosfilt(h,x).astype('f')
def unit(x):
    return x/(float(np.sqrt(np.mean(x*x)))+.0000001)
def fade(t,d,a=.01,r=.12):
    return smooth(t,0,min(a,d))*(1.-smooth(t,max(0,d-r),d))
def clip(x,lim=1.):
    return lim*np.tanh(x/lim)
room=np.zeros((50*sr,2),'f')
direct=room.copy()
pulse=np.ones(len(room),'f')
def add(at,x,g,pan=0.,send=.23,delay=0):
    st=round(at*sr)
    for c,p in enumerate([1.-pan,1.+pan]):
        i=st+(0 if not delay else (int(max(delay,0)*sr) if c==0 else int(max(-delay,0)*sr)))
        if i<0:raise ValueError('start')
        n=min(len(x),len(direct)-i)
        if n<=1:continue
        v=x[:n]*(g*sqrt(p))
        direct[i:i+n,c]+=v
        if send:room[i:i+n,c]+=v*send
def dip(at,d=.224,a=.24):
    t=tt(d)
    n=round(at*sr)
    pulse[n:n+len(t)]*=1-a*fade(t,d,.004,d-.004)
def lowdrum(at,g=1,high=False,pan=0):
    d=.51 if not high else .321
    t=tt(d)
    f=(55.12 if not high else 76.3)*uni(.989,1.02)
    p=TAU*(f*t+1.744*(1-exp(-38*t))+1.243*(1-exp(-131*t))-.24*t*t)
    tone=(sin(p)+.23*sin(2.041*p)+.15*sin(3.792*p))*exp(-8.2*t)
    hit=unit(fbc(noise(t),1240,5160))*exp(-172*t)+.61*unit(fbc(noise(t),211,721))*exp(-61*t)
    a=.66 if not high else .42
    add(at,clip(tone*1.3+hit*.47,.91)*fade(t,d,.0014,.114),g*a,pan,.056)
    dip(at,a=.17*g)
def hide(at,f,g,pan,deep=False):
    d=.8 if deep else .451
    t=tt(d)
    p=TAU*f*(t+.00232*(1-exp(-210*t))+.01151*(1-exp(-21*t)))
    v=sum(a*sin(r*p+ph)*exp(-k*t/(1.25 if deep else 1.)) for a,r,ph,k in [(1,1,0,5.8),(.53,1.493,.19,7.1),(.227,2.1471,1.5,9.31),(.192,2.61,.147,14.81),(.275,3.21,1.,16.8),(.162,4.38,.2,17.9),(.264,5.168,1.11,25.3),(.14,7.45,.2,24.58)])
    v+=(unit(fbc(noise(t),570,2900))*.64+unit(fbc(noise(t),4865,7780))*.238)*exp(-61*t)
    add(at,clip(v)*fade(t,d,.00081,.083),.354*g,pan,.432,.00171*pan)
def crack(at,g,pan=.11):
    d=.39;t=tt(d)
    sharp=unit(fbc(noise(t),2124,11800))*.87+unit(fbc(noise(t),960,2120))*.34
    tilt=TAU*(178*t+1.03*(1-exp(-72*t)))
    v=.64*sharp*exp(-16.2*t)+.25*noise(t)*exp(-59*t)+sin(tilt)*exp(-24*t)+.38*sin(2.4*tilt)*exp(-20*t)
    add(at,clip(v)*fade(t,d,.00078,.047),.371*g,pan,.35,.00094*pan)
def metal(at,f,g,pan,d=.33):
    t=tt(d);p=TAU*f*t
    x=0
    for a,r in enumerate([1,1.382,1.719,2.677,3.211,4.839,6.113,7.741]):
        if f*r>14800:break
        x+=.74**a*sin(p*r+uni(.02,.9))*exp(-t*(6.+1.64*a)/d)
    x+=unit(fbc(noise(t),2200,8150))*exp(-96*t)*.3
    add(at,clip(x)*fade(t,d,.00085,.074),g*.21,pan,.51,.0017*pan)
def hats(at,g,p,d=.093):
    t=tt(d);x=unit(fbc(noise(t),6420,13500))
    add(at,x*fade(t,d,.0014,.016)*exp(-3.44*t/d),g*.094,p,.15)
def crash(at,g,pan,d=2.31):
    t=tt(d)
    x=unit(fbc(noise(t),3370,11080))*.68+unit(fbc(noise(t),867,2987))*.28
    add(at,x*fade(t,d,.008,.65)*exp(-2.661*t),g*.088,pan,.53)
def bellow(at,d,n,g,pan=.0,root=False):
    # Four independent reeds against a lip resonance; slight fall at the release.
    for i in range(4):
        f=note(n+[-12,0,0,7][i])*(1+uni(-.003,.003))
        t=tt(d);u=t/d
        p=TAU*(t*f+.069*sin(t*TAU*uni(4.41,5.18))+.211*(1-exp(-16*t))-.199*u**3)
        z=sin(p+.051*sin(3.07*p))+.357*sin(2*p+.07)+.261*sin(3*p+.48)+.158*sin(4*p+.726)+.167*sin(5*p+.26)+.129*sin(7*p+.327)
        y=clip(z*(1.56-.7*u),.994)+.273*sin(2.023*p)+.053*unit(fbc(noise(t),323,1617))
        v=fbc(y,1215 if not root else 731)
        vel=[.576,1,.74,.31][i]
        add(at+.018*i,v*fade(t,d,.044+i*.021,d*.352)*(1.-u*.44),.137*g*vel,pan+[-.05,-.34,.34,.11][i],.47)
def boom(at,g=1,d=1.37):
    t=tt(d)
    p=TAU*(32.47*t+4.31*(1-exp(-11.31*t))+1.882*(1-exp(-34*t)))
    y=sin(p)+.53*sin(2.012*p)+.25*sin(3.03*p)+.088*sin(4.93*p)+.38*unit(fbc(noise(t),42,112))
    add(at,clip(y)*fade(t,d,.007,d*.37)*exp(-2.19*t),g*.42,0,.25)
def sweep(start,end,g,pan,tonal=False):
    d=end-start
    t=tt(d);u=t/d
    w=unit(fbc(noise(t),112,1768))*.36 + .26*unit(fbc(noise(t),1743,8021))*u**2 + .38*unit(fbc(noise(t),38,200))
    if tonal:
        # A water rush, not a motor: blurred partials converge into D.
        fr=73.416
        p=TAU*fr*(t+.077*sin(u*1.818))
        drift=(sin(p+.12*sin(3*p))*.21+sin(1.5031*p)*.103+sin(2.013*p)*.084)
        w+=drift+.097*unit(fbc(noise(t),68,411))*(.32+.68*u)
        w+=.15*unit(fbc(noise(t),352,1744))*sin(.67*p)
    add(start,w*fade(t,d,.1*d,.034)*u**1.52,g*.173,pan,.262)
def shiver(at,d,f,g,pan):
    t=tt(d)
    v=sin(TAU*f*t+.16*sin(29.*t))
    z=v+.47*sin(1.4991*TAU*f*t)+.23*sin(2.02*TAU*f*t+.1)
    add(at,z*fade(t,d,d*.46,d*.21)*(.53+.42*t/d),.067*g,pan,.57)
def sing(at,d,n,g,pan,spic):
    # The motive has a scrape, transient and tail. Separate desks vibrate
    # on different pitches, rather than sharing one tremolo oscillator.
    t=tt(d);u=t/d
    f=note(n)
    x=0
    for k in range(3):
        p=TAU*(t*f*uni(.994,1.006)+uni(-.14,.14)+.059*sin(t*uni(31,38)+k)+.039*exp(-67*t))
        x+=sin(p+.385*sin(p+.04))+.162*sin(2*p+.3)+.114*sin(3.*p)+.211*sin(4*p+.32)+.115*sin(6*p)+.064*sin(7*p+.015)+.054*sin(9*p+.72)
    x=fbc(x,112,3870)
    x+=unit(fbc(noise(t),1232,4733))*.19*exp(-22.*t)
    env=fade(t,d,.012 if spic else .089,.47*d)*(.52+.42*exp(-u*4.32) if spic else 1.)
    add(at,clip(x*.57,1.4)*env,.157*g,pan,.35,.0079*pan)
def bass(at,d,n,g):
    f=note(n)
    t=tt(d)
    p=TAU*(f*t+.124*(1-exp(-75*t)))
    w=clip(sin(p*2.004+.08*sin(5*p))+.61*sin(p*3.017+.31)+.41*sin(4.02*p)+.29*sin(5.1*p)+.198*sin(p*6),.84)
    add(at,(.69*sin(p)+.59*fbc(w,581)+.11*sin(2*p))*fade(t,d,.007,min(d*.31,.085)),g*.259,0,.04)
def scream(at,d,f,g,pan):
    t=tt(d);u=t/d
    p=TAU*f*(t+.055*sin(u*5.27)+.011*sin(t*11.)+.091*u*u)
    a=(sin(p+.77*sin(2.11*p))+.64*sin(1.987*p+.71*sin(1.51*p))+.37*sin(3.13*p+.07)+.56*sin(.5*p)+.11*sin(7.73*p))
    a+=unit(fbc(noise(t),311,863))*.35
    z=clip(a*(.9+.4*sin(t*43.+.56*sin(t*9.6))))+.17*unit(fbc(noise(t),826,2333))
    add(at,z*fade(t,d,d*.231,d*.52),.184*g,pan,.62)
def ping(at,f,g,pan=.07):
    t=tt(1.37)
    a=TAU*(t*f-.211*(1.-exp(-14.*t))+.0211*sin(t*12.7))
    z=sin(a+.206*sin(a*1.472))+.34*sin(1.991*a)+.073*sin(4.03*a)
    add(at,z*exp(-4.35*t)*fade(t,1.37,.016,.49),.193*g,pan,.62)
def klax(at,f,g,pan):
    t=tt(.31)
    p=TAU*(f*t-1.84*exp(-19*t)+7*t*t)
    add(at,(sin(p)+.21*sin(p*2.013)+.38*sin(.751*p))*fade(t,.31,.041,.17),g*.064,pan,.24)
def air(at,d,g,p=.15):
    t=tt(d)
    w=fbc(noise(t),434,3400)
    add(at,unit(w)*fade(t,d,.023,d*.81),.059*g,p,.61)
