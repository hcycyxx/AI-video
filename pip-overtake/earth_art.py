"""Bakes the spherical surface from public-domain Natural Earth coastline data and seeded noise.
A single pass offline: the scene itself never uses Python or a network request."""
import os,math,gzip,json
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
np.seterr(over='ignore',divide='ignore')
rng=np.random.default_rng(17755)
W,H=3072,1536
def raster(x):return np.clip(x*255.+.5,0,255).astype('uint8')
def sat(x):return np.clip(x,0,1)
def gauss(x):return np.exp(-x*x)
def rgb(a):return a[:,:,None]
def save(arr,name,quality=96):Image.fromarray(raster(arr)).save('art/'+name+'.jpg',quality=quality,subsampling=0,optimize=True)
def fuzz(s,asp=1):
 w=max(2,int(W/s)); h=max(2,int(H/s*asp))
 a=rng.standard_normal((h,w),dtype=np.float32)
 return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
def fBm(scales,amp=.67,asp=1):
 a=np.zeros((H,W),np.float32); m=1.
 for s in scales:a+=m*fuzz(s,asp);m*=amp
 return a/a.std()
def warp(a,dx,dy):return map_coordinates(a,[Y+dy,X+dx],order=1,mode='reflect',prefilter=False)
def mask():
 m=Image.new('L',(W,H),0);p=ImageDraw.Draw(m)
 for g in json.load(gzip.open('art/ne50.gz'))['features']:
  g=g['geometry']
  for rings in g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]:
   for i,pts in enumerate(rings): p.polygon([((x/360+.5)*W,(.5-y/180)*H) for x,y in pts],fill=255 if i==0 else 0)
 return np.asarray(m).astype('float32')/255
def planet():
 m=mask()
 temp=fBm([120,55,27,13,7,4,2,1],.81)
 fine=fBm([22,9,5,3,1],.91)
 m=warp(m,temp*.86,fine*.65);shallows=gaussian_filter(m,10);coast=gaussian_filter(m,2.15)
 lat=np.abs(.5-Y/H)*2
 heat=sat((.76-lat)*2+.1*temp)
 desert=sat((.185-np.abs(.27-lat))*6+temp*.09)*sat(.8+fuzz(150)*.4)
 dry=np.array([.65,.455,.26],np.float32);green=np.array([.145,.285,.17],np.float32)
 highland=rgb(desert)*dry+rgb(1-desert)*green
 hc=(.84+.11*temp+.061*fine+np.maximum(fine-.35,0)*.05)
 # relief
 ridge=np.abs(fBm([28,15,6,3,2,1],.92,1.6)); ridge=warp(ridge,fuzz(12)*2.5,fuzz(26)*2.1)
 slope=np.clip(np.roll(ridge,1,axis=1)-np.roll(ridge,-1,axis=1),-1.7,1.7)
 hc*=1+.225*slope*sat(temp+.47)
 ice=sat((lat-.745-.055*fine-.08*temp)*13+(1-heat)*.21+np.maximum(ridge-2.22,0)*.6)
 continents=highland*rgb(hc*(1-ice))+rgb(ice)*np.array([.82,.89,.96],np.float32)
 ocean=np.array([.024,.098,.193],np.float32)+rgb(.55*shallows+.16*coast)*np.array([.019,.641,.71],np.float32)
 ocean+=rgb(temp*.011+fine*.006)
 planet=rgb(m)*continents+rgb(1-m)*ocean
 save(planet,'terrain')
 # cyclonic low pressure systems
 del planet,ocean,continents,highland,ice,shallows
 coarse=fBm([160,87,41,18,9,5,3,1],.76,1.75)
 finecloud=fBm([26,12,6,3,2,1],.86,1.6)
 cy=Y+fuzz(122)*13+fuzz(42)*4.
 cx=X+fuzz(97)*15+fuzz(23)*3.
 for a,b,sz,sg in [(.51,.29,170,1),(.689,.369,190,-1),(.54,.532,180,1),(.813,.667,145,-1),(.43,.657,165,1),(.23,.377,130,1),(.907,.317,160,-1),(.39,.328,178,-1),(.573,.71,195,1),(.242,.681,220,-1)]:
  x=int(W*a);y=int(H*b);idx=np.s_[max(0,y-2*sz):y+2*sz,max(0,x-2*sz):x+2*sz]; ax=cx[idx]-x;ay=(cy[idx]-y)*1.2
  ph=sg*2.97*np.exp(-1.3*(ax*ax+ay*ay)/sz**2)
  cx[idx]=x+np.cos(ph)*ax+np.sin(ph)*ay; cy[idx]=y+(np.cos(ph)*ay-np.sin(ph)*ax)/1.2
 cloud=warp(coarse*.945+finecloud*.375,cx-X+fuzz(12)*2.0,cy-Y+fuzz(13)*1.4)
 cloud=sat((cloud-.11)*.69)*(.88+.08*finecloud)
 city=sat((np.maximum(fine-.12,0)**2.7)*(.4+fuzz(36)*.26)*(.08+rng.random((H,W),dtype=np.float32)**4)*1.85)*m
 city*=sat(1.17-lat)*sat(.25+np.abs(m-coast)*5+.38*temp)
 for la,lo in [(25,113),(41,-74),(35,137),(45,12),(28,78),(51,1),(29,30),(36,128),(1,105),(57,37),(41,30),(31,120),(-27,27),(-23,-47),(-7,106),(33,-118)]:
  y,x=round((.5-la/180)*H),round((.5+lo/360)*W);idx=np.s_[y-40:y+40,x-40:x+40]
  city[idx]+=sat(rng.random((80,80),dtype=np.float32)**5*gauss((X[idx]-x)/19)*gauss((Y[idx]-y)/19))*m[idx]
 save(np.stack([cloud,m,city],axis=-1),'clouds',98)
Y,X=np.indices((H,W),dtype=np.float32)
planet()
