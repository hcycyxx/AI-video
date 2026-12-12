import numpy as n, scipy.ndimage as d
R=n.random.default_rng(1936); D=n.float32
W,H=3584,2160
x=n.arange(W,dtype=D)[None,:]/H;y=n.arange(H,dtype=D)[:,None]/H
xx=(x+x*0+y*0);yy=(y+x*0)
def noise(nf,dx=0,dy=0,method=1):
 k=int(n.ceil(nf*W/H));j=n.ceil(nf).astype(int);z=R.normal(size=(j,k)).astype(D);z=d.gaussian_filter(z,.44,mode='wrap')*1.46
 return d.map_coordinates(z,[(yy+dy)*nf,(xx+dx)*nf],order=method,mode='grid-wrap',prefilter=method>1)
def fb(n0=3,count=7,fall=.56,dx=0,dy=0):
 return sum(noise(n0*2**i,dx,dy,3 if i<3 else 1)*fall**i for i in range(count))
def sat(v):return n.clip(v,0,1)
def save(file,*fields):
 n.dstack([n.clip(255*k,0,255).astype('uint8') for k in fields]).tofile(file+'.raw')
 print('wrote',file,flush=True)
e=(x-.73)*.35+(y-.47)+.13*n.sin(x*5.9+4)
xxd=fb(2,4);yyd=fb(2.7,4)
v=fb(4,9,.59,xxd*.105,yyd*.129);p=fb(4,9,.62,v*.023-.1*yyd,.07*xxd+v*.015)
striation=n.exp(-abs(v+.3)*4)
cloud=n.exp(-abs(e+.11*xxd)*3)*sat((v*1.6+1.85-p*.93)*.29)**1.2
core=(.62*cloud+.96*sat(.6-p*.32)*n.exp(-abs(e-.1*v-.036*p)*8))**1.41
dust=sat(.74+xxd*.2-.15*v-.3*p)
b=core*dust;warm=core*(1-dust)
r=.32*b+.86*warm+striation*.043*core;g=b*.70+.35*warm;bl=b+.33*warm+striation*.24*core
m=R.integers(0,H,size=90000);k=R.integers(0,W,size=len(m));s=(R.random(len(k))**9)*(.16+core[m,k]*.65)
for a in [r,g,bl]:n.add.at(a,(m,k),s)
save('nebula',r,g,bl,n.zeros_like(r))
v=fb(1.9,11,.66)
c=fb(3,10,.62,.085*v,.048*yyd)
cr=fb(3,9,.62,.04*c-.02*v,.015*c-.049*xxd)
h=v+.25*abs(c)+.19*cr
dc=sat((h+.8)*2.5);ocean=sat(.5-h*12)
ridges=(1-abs(h*1.5-n.rint(h*1.5))*2)**.76
earth=sat((.34+ridges*.23+.13*c+.11*v)*(1-ocean)+ocean*(.12+.05*cr))
clouds=sat((c*.42+.37+.35*cr)*.99)**2.4
albedo=sat(earth*(1-clouds*.7)+clouds*.63)
z=albedo+.17*clouds+.42*sat(.44*h)*(1-ocean)
m=(z-n.roll(z,2,1))*.67+(z-n.roll(z,3,0))*.72
hills=sat(.52+m*7.)
lights=(n.exp(-7*abs(h-.24))*sat(cr*.71+.56)*n.power(sat(R.normal(.2,.36,size=h.shape).astype(D)),6))**.59
save('planet',albedo,hills,lights,ocean)
