# All material maps are synthesized from a reproducible seed.
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
from pathlib import Path as P
P('work').mkdir(exist_ok=True)
rng=np.random.default_rng(77031)
f=np.float32
def noise(y,x,a,b=None):
 if b is None:b=a
 src=rng.standard_normal((a,b),dtype=f)
 return map_coordinates(src,[y*a,x*b],order=1,mode='grid-wrap')
def fb(y,x,a,b,k,fall=.68):
 v=f(0)
 for j in range(k):
  v=v+noise(y,x,a*2**j,b*2**j)*(fall**j)
 return v
def starfield():
 N=4096
 y,x=np.mgrid[:N,:N].astype(f)/N
 sky=np.empty((N,N,3),f)
 for n in range(3):sky[:,:,n]=[2.,4.,8.][n]
 v=(y-.5)+(x-.5)*.51
 w=fb(y,x,9,11,5)*.013
 e=fb(y,x,14,14,8,.73)
 a=fb(y+w,x+w*.75,28,18,7,.77)
 # Deep sky: dust clouds and a broken spiral-arm filament
 l=np.exp(-((v+.065+w*1.3)/.082)**2)*np.exp(-((x-.63)/.31)**2)
 neb=(.33+np.exp(np.clip(e*.65,-2,1.7))*.59)*(1+.14*a)
 ridge=1.25*np.exp(-((v+.068+w)/.029)**2)*np.exp(-((x-.61)/.27)**2)
 d=np.exp(-((v+.062+w*1.28+a*.004)/.012)**2)
 cloud=np.maximum(.2,1-a*.32)*np.exp(-((v+.05+w*.8)/.1)**2)
 dust=(l+ridge)*neb*(1-.64*d)
 radiance=np.maximum(0,neb*(.3+cloud*.65)+dust*1.1)
 for k in range(3):
  sky[:,:,k]+=np.maximum(0,3+e+1.3*a)*[.68,1.1,1.8][k]+radiance*[4.8,7.9,12.8][k]+np.maximum(0,ridge*e*a)*[2.6,1.7,.82][k]
 del e,cloud,l,a,d,dust,x,y,v,w,neb
 print('gas complete',flush=True)
 for s,count,lum in [(.32,550000,15),(.46,141000,39),(.59,21000,100),(.74,3300,255),(1.05,340,465)]:
  xx=rng.integers(0,N,count); yy=rng.integers(0,N,count)
  q=rng.random(count); tint=rng.random(count)
  w=np.maximum(0,lum*q**2.6*(1+.8*np.log1p(radiance[yy,xx])))
  col=np.array([[.74,.84,1.],[1.,.83,.66],[.89,.97,1.]])[rng.choice(3,count,p=[.39,.16,.45])]
  for k in range(3):
   points=np.zeros((N,N),f)
   points[yy,xx]=w*col[:,k]*(s*s*6.28)
   sky[:,:,k]+=gaussian_filter(points,s,truncate=3,mode='wrap')
   if s>.58:
    sky[:,:,k]+=.32*gaussian_filter(points,s*2.5,truncate=2)
    sky[:,:,k]+=.7*gaussian_filter(points,s*6,truncate=2)
    if s>.8:sky[:,:,k]+=.14*gaussian_filter(points,(.5,6),truncate=3)
 img=np.clip(sky,0,255).astype(np.uint8)
 Image.fromarray(img).resize((1000,1000)).save('work/sky.jpg',quality=95)
 np.concatenate([img,np.zeros((N,N,1),np.uint8)],2).tofile('work/sky.rgba')
 print('sky complete',flush=True)
def torus():
 N=4096;M=2048
 y,x=np.mgrid[:M,:N].astype(f)/np.array((M,N),f)[:,None,None]
 # co-moving radius x azimuth, turbulently sheared near inner edge
 d=fb(y,x,14,8,6)*.0065
 dy=fb(y+d,x,60,24,5)*.00215
 ax=x+1.44*y+d*.42
 m=fb(y+d*.54+dy,ax,80,16,5,.69)
 e=fb(y+d*.12+dy*.4,ax,400,28,3,.64)
 n=fb(y+d*.75+dy,ax,16,9,5)
 bands=(.72+.3*np.sin(152*y+e*.35)+.14*np.sin(412*y)+.08*np.sin(2102*y))
 flux=np.maximum(.08,.9+.23*m+.13*e+.19*n+bands*.36)
 flux*=np.exp(.23*e+.12*m)
 Image.fromarray(np.minimum(flux*105,255).astype(np.uint8)).resize((900,350)).save('work/disk.jpg',quality=95)
 flux.astype(f).tofile('work/plasma.raw')
 print('plasma complete',flush=True)
torus();starfield()
