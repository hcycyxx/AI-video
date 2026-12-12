import skia as sk, ctypes as c, numpy as np, os,sys,time,subprocess as sp
from PIL import Image,ImageDraw
from sheet import D
from math import *
W,H=1920,1080
buf=np.zeros((H,W,4),np.uint8)
surface=sk.Surface(buf,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
C=surface.getCanvas()
renderer=c.CDLL('./frame.so').render
renderer.argtypes=(c.c_float,c.c_void_p);renderer.restype=None
import text;post=lambda t:text.post(C,t)
def render(t):
 renderer(t,buf.ctypes.data)
 post(t)
 surface.flushAndSubmit()
 return buf
def thumb(times,cols=2,scale=672,name='preview'):
 st=time.perf_counter();rows=ceil(len(times)/cols);h=scale*9//16;out=Image.new('RGB',(scale*cols,rows*(h+19)), '#131923');d=ImageDraw.Draw(out)
 for i,q in enumerate(times):
  b=render(q);im=Image.frombytes('RGB',(W,H),b.tobytes(),'raw','BGRX').resize((scale,h),Image.Resampling.LANCZOS)
  x=i%cols*scale;y=i//cols*(h+19);out.paste(im,(x,y));d.text((x+8,y+h+2),str(q),fill='white')
 out.save('frames/'+name+'.jpg',quality=94)
 print(name,round((time.perf_counter()-st)/len(times),3),'sec/thumb')
if __name__=='__main__':
 if sys.argv[1]=='thumb':thumb([float(x) for x in sys.argv[3:]],name=sys.argv[2])
 if sys.argv[1]=='snap':
  t=float(sys.argv[2]);b=render(t);Image.frombytes('RGB',(W,H),b.tobytes(),'raw','BGRX').save('frames/snap.png')
 if sys.argv[1]=='speed':
  for q in sys.argv[2:]:
   a=time.perf_counter()
   for i in range(15):render(float(q)+i/60)
   print(q,round(15/(time.perf_counter()-a),2),flush=True)
 if sys.argv[1]=='movie':
  start,end,fps=float(sys.argv[2]),float(sys.argv[3]),60;file=sys.argv[4];preset=sys.argv[5] if len(sys.argv)>5 else 'veryfast'
  opts=['-vcodec','libx264','-preset',preset,'-crf',sys.argv[6] if len(sys.argv)>6 else '18','-threads','2','-filter_threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart']
  p=sp.Popen(['ffmpeg','-hide_banner','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-framerate',str(fps),'-i','-']+opts+[file],stdin=sp.PIPE)
  at=time.perf_counter()
  for i in range(round(start*fps),round(end*fps)):
   p.stdin.write(render(i/fps).data)
   if i%(fps*1)==0:print(i/fps,'fps=',round((i-start*fps)/(time.perf_counter()-at),1),flush=True)
  p.stdin.close();sys.exit(p.wait())
