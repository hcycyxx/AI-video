"""A Schwarzschild null-geodesic lookup table. Units: event-horizon radius.
 Integrate w(φ)=1/r, w''=1.5w²-w with RK4. Once w=0 the photon escaped;
 w>=1 means it entered the horizon. Two equatorial intersections are used.
 Disk emission, observed color and the flight are art direction, not predictions."""
from pathlib import Path
import numpy as np
from PIL import Image
X,Y=3584,800
s=np.arange(X,dtype='float64')/(X-1)
impact=2.5980762114*5.5*s**2
u=np.zeros(X);v=1./np.maximum(.01,impact)
mask=np.ones(X,bool);departure=np.zeros(X)
h=2*np.pi/(Y-1)
field=np.zeros((Y,X,4),np.uint8)
def force(u):return u*(1.5*u-1.)
for n in range(Y+640):
 if n<Y:
  depth=np.minimum(1.,np.maximum(0.,u)*1.87)
  vals=np.rint(depth*65535).astype(np.uint16)
  field[n,:,0]=vals//256;field[n,:,1]=vals%256
 a,b=v,force(u)
 c,d=v+.5*h*b,force(u+.5*h*a)
 e,f=v+.5*h*d,force(u+.5*h*c)
 g,j=v+h*f,force(u+h*e)
 q=u+h/6.*(a+2*c+2*e+g)
 v[mask]+=h/6.*(b+2*d+2*f+j)[mask]
 end=(q<=0)&mask
 departure[end]=(n+u[end]/(u[end]-q[end]))*h-np.pi
 u[mask]=np.minimum(1.,np.maximum(0.,q[mask]))
 mask&=(u>0)&(u<1)
field[:,:,2]=np.rint((.5+.5*np.cos(departure))*255).astype('uint8')[None,:]
field[:,:,3]=np.rint((.5+.5*np.sin(departure))*255).astype('uint8')[None,:]
Image.fromarray(field).save('art/bending.png')
print('Rays',X,'escaped',int(np.count_nonzero(departure)),'shadow b',impact[departure==0].max(),'Rs; theory',3**1.5/2)
