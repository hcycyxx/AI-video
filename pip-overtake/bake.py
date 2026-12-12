"""Seeded planetary textures. No frame bitmaps or third-party samples."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as blur,map_coordinates,zoom
R=np.random.default_rng(508641)
def noise(w,h):
 return R.standard_normal((h,w),dtype='f')
def mesh(s):
 global x,y,W,H
 W,H=s;y,x=np.mgrid[:H,:W].astype('f')
def resz(s,ax=1):
 a=noise(max(2,int(W/s)),max(2,int(H/s*ax)))
 return np.array(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
def fbm(top,p=.62,ax=1):
 a=0
 for i in range(int(np.log2(top))+1):a=a+resz(top/2**i,ax)*p**i
 return a/(a.std()+1e-7)
def norm(a):return np.clip(a,0.,1.)
def store(name,*c,jpg=False):
 a=norm(np.stack(c,axis=-1))
 pic=Image.fromarray((255*a+.5).astype('uint8'))
 if jpg:pic.save('art/'+name+'.jpg',quality=95,subsampling=0)
 else:pic.save('art/'+name+'.png',compress_level=2)
def warp(a,X,Y):return map_coordinates(a,[Y,X],order=1,mode='wrap')
def gauss(a):return np.exp(-a*a)
def moon():
 mesh((2048,1024))
 # maria, ridged edges, dust
 flat=fbm(130,.64)
 alt=fbm(98,.82)
 val=norm(.60+.3*flat-.14*fbm(48,.84))
 height=.069*fbm(50,.76)+.016*fbm(6,.852)
 tone=0*height
 for diameter,count in [(145,12),(94,90),(33,320),(19,1220),(8,9500)]:
  for n in range(count):
   cx,cy=R.uniform(0,W),R.uniform(0,H);r=diameter*R.uniform(.43,1.22)*.5
   margin=int(r*1.78+1)
   b=np.s_[max(0,int(cy)-margin):int(cy)+margin,max(0,int(cx)-margin):int(cx)+margin]
   d=(np.hypot((x[b]-cx)*R.uniform(.87,1.04),y[b]-cy)+alt[b]*.05*r)/r
   rim=gauss((d-.95)*6.8);inside=norm((1.-d)*5)*(1.-np.power(np.minimum(d,1),3))
   v=(r/20)**.57
   height[b]+=(rim*.31-inside*.461+gauss(d*6)*.156)*v
   tone[b]+=.094*rim-.062*inside+.026*gauss(.78*d)
 for cx,cy,r in [(925,338,280),(1314,723,235),(450,728,152),(1617,261,219)]:
  dx=x-cx;dy=y-cy
  q=np.hypot(dx,dy)/r
  a=np.arctan2(dy,dx)
  corona=np.zeros_like(x)
  for j in [3,7,17,51,72]:corona+=np.sin(j*a+R.random()*6.28+alt*.058)
  tone+=np.maximum(corona,0)*.096*gauss(q*1.75)
 t=.377+val*.379+alt*.059+tone+.036*noise(W,H)
 dx=np.gradient(height,axis=1)
 dy=np.gradient(height,axis=0)
 store('regolith',t,.50+1.89*dx,.5+1.89*dy)
def water():
 mesh((1024,1024))
 kx=np.fft.fftfreq(W)[None,:];kz=np.fft.fftfreq(H)[:,None]
 k=np.sqrt(kx*kx+kz*kz)
 a=np.fft.fft2(noise(W,H))
 p=(.001+k)**(-2.09)*np.exp(-(.008/(k+.00005))**2-(k/.247)**2)*(.24+(.91*kx-.32*kz)**2/(k*k+.00001))
 h=np.fft.ifft2(a*p).real.astype('f')
 h=h/h.std()
 dx,dy=np.gradient(h);dx/=dx.std();dy/=dy.std()
 cap=np.roll(h,1,0)+np.roll(h,1,1)+np.roll(h,-1,0)+np.roll(h,-1,1)-4*h
 cap/=cap.std()
 store('ripples',.5+dx*.171,.5+dy*.171,.5+h*.159,.5+cap*.154)
 # Seamless clouds covering a toroidal FBM field.
 def tile(z,aspect=1):
  a=0
  for i in range(z):
   v=2**(i+2)
   a+=map_coordinates(noise(v,v*aspect),[y*(v*aspect/H),x*(v/W)],order=1,mode='grid-wrap')*.683**i
  return a/a.std()
 t=tile(9);d=tile(8);l=tile(9)
 m=map_coordinates(t,[y+d*45+l*7,x+l*32+t*11],order=1,mode='grid-wrap')
 n=tile(8,2)
 shape=-np.gradient(blur(m,4,mode='wrap'),axis=0)
 store('cloudbank',.5+m*.19,.50+shape*6.11,.5+n*.20,.5+d*.166)
def deep():
 mesh((2048,1152))
 m=fbm(220,.668,1.79)
 b=fbm(65,.738)
 g=fbm(12,.84)
 swirls=warp(m,x+55*b+8*g,y+29*b)
 d=(y+.32*x-H*.785+49*swirls+14*b)/H
 a=gauss(d*6)*norm(.633+.243*swirls+.105*b+.071*g)
 r=gauss(d*2.7)*norm(.42+b*.18+.16*swirls)
 dark=norm(gauss(d*16.2)*(.81+.39*m+.36*b+.1*g))
 a=a*(1-dark)
 mist=gauss((d+.071)*4.3)*norm(.434+.12*b+.036*g)
 star=np.zeros_like(x)
 for cnt,lum in [(19500,.39),(3600,1),(550,1.84)]:
  p=R.integers(0,H,cnt);q=R.integers(0,W,cnt)
  star[p,q]=lum*R.random(cnt)**1.33
 st=blur(star,.55)+blur(star,1.7)*1.5+blur(star,4)*1.2
 u=(x/W-.53)
 star2=np.zeros_like(x)
 for k in range(105):
  xx=R.integers(0,W);yy=R.integers(0,H);rad=R.uniform(.51,1.50)
  sl=np.s_[max(0,yy-19):yy+20,max(0,xx-31):xx+32]
  dx=(x[sl]-xx)/rad;dy=(y[sl]-yy)/rad
  star2[sl]=star2[sl]+gauss(np.hypot(dx,dy)/1.35)+.41*gauss(np.hypot(dx,dy)/4)+.46*gauss(dy*2.6)*gauss(dx*.128)+.43*gauss(dx*2)*gauss(dy*.29)
 st=st*1.07+star2*.81
 red=norm(.32+.7*u+swirls*.185)
 wav=.045*fbm(185,.59)
 cold=.46*a+.19*r+.11*mist
 warm=.39*a+.07*r
 store('stardust',.011+warm*red+.092*cold+.08*r+st*(1.0+wav),.018+.527*cold+.061*warm+st,.048+cold*.88+.29*warm+st*(1.04-wav),jpg=False)
def jupiter():
 mesh((1536,768))
 terms=fbm(240,.663,4)
 lines=fbm(245,.76,15)
 stri=fbm(48,.76,2)
 fine=fbm(10,.76)
 X=x+21*terms;Y=y+4*lines+6*terms+1.1*stri
 for cx,cy,r in [(920,526,99),(688,464,51),(1071,146,48),(331,346,38),(1178,561,35),(111,247,51),(515,169,59)]:
  dx=x-cx;dy=(y-cy)*1.86
  d=np.hypot(dx,dy)/r
  th=5.2*gauss(.75*d)
  X+=(np.cos(th)-1)*dx+np.sin(th)*dy;Y+=.54*((np.cos(th)-1)*dy-np.sin(th)*dx)
 flow=warp(stri,X,Y)
 stripe=np.sin(Y*.065+.7*np.sin(.038*Y))+np.sin(Y*.18)*.26+np.sin(Y*.62)*.088+.14*flow+.06*fine
 grain=.52+.58*stripe
 eye=gauss((np.hypot((X-920)/96,(Y-526)/48))**2)
 store('bands',.75+.22*grain+.027*fine,.492+.358*grain+.052*fine-.217*eye,.31+.42*grain+.053*fine-.257*eye,jpg=True)
for f in (water,moon,deep,jupiter):print('Baking',f.__name__,flush=True);f()
