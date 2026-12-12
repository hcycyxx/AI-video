import os, time, subprocess as sp, sys, numpy as np, math, random
import skia as s
from PIL import Image,ImageDraw
import film as F
from film import W,H
def init():
 global surface,buf
 buf=np.empty([H,W,4],np.uint8);surface=s.Surface(buf,colorType=s.ColorType.kBGRA_8888_ColorType,alphaType=s.AlphaType.kPremul_AlphaType); F.C=surface.getCanvas()
def render(t):
 F.C.clear(0xFF051B33)
 if t<17.5:F.who(t)
 elif t<25:F.window(t-17.5)
 elif t<32.5:F.bubbles(t-25)
 elif t<37.5:F.song(t-32.5)
 elif t<45:F.draft(t-37.5)
 elif t<50:F.q1(t)
 elif t<55:F.stage(t)
 elif t<63.75:F.q3(t)
 elif t<70.40:F.player(t)
 elif t<74.65:F.stage(t)
 elif t<78.75:F.pop(t-74.65)
 elif t<87.50:F.pause(t)
 elif t<102.5:F.concert(t)
 elif t<107.95:F.reprise(t-102.5)
 elif t<115:F.window(t-107.95,True)
 else:F.end(t-115)
 if hasattr(F,'finish'):F.finish(t)
 F.subtitle(t)
 surface.flushAndSubmit()
 return buf
def thumb(times,cols=3,scale=480,name='preview'):
 st=time.perf_counter();rows=math.ceil(len(times)/cols);h=scale*9//16;out=Image.new('RGB',(scale*cols,rows*(h+19)), '#131923');d=ImageDraw.Draw(out)
 for i,q in enumerate(times):
  b=render(q);im=Image.frombytes('RGB',(W,H),b.tobytes(),'raw','BGRX').resize((scale,h),Image.Resampling.LANCZOS)
  x=i%cols*scale;y=i//cols*(h+19);out.paste(im,(x,y));d.text((x+8,y+h+2),str(q),fill='white')
 out.save('frames/'+name+'.jpg',quality=94)
 print(name,round((time.perf_counter()-st)/len(times),3),'sec/thumb')
if __name__=='__main__':
 init()
 if sys.argv[1]=='thumb':thumb([float(x) for x in sys.argv[3:]],name=sys.argv[2])
 if sys.argv[1]=='snap':
  t=float(sys.argv[2]);b=render(t);Image.frombytes('RGB',(W,H),b.tobytes(),'raw','BGRX').save('frames/snap.png')
 if sys.argv[1]=='speed':
  st=time.perf_counter();n=0
  for q in sys.argv[2:]:
   a=time.perf_counter()
   for i in range(24):render(float(q)+i/24);n+=1
   print(q,round(24/(time.perf_counter()-a),2))
  print('fps',n/(time.perf_counter()-st))
 if sys.argv[1]=='movie':
  start,end,fps=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);file=sys.argv[5];preset=sys.argv[6] if len(sys.argv)>6 else 'medium'
  opts=['-vcodec','libx264','-preset',preset,'-crf',sys.argv[7] if len(sys.argv)>7 else '18','-threads','3','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart']
  p=sp.Popen(['ffmpeg','-hide_banner','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-framerate',str(fps),'-i','-']+opts+[file],stdin=sp.PIPE)
  at=time.perf_counter()
  for i in range(round(start*fps),round(end*fps)):
   p.stdin.write(render(i/fps).data)
   if i%(fps*3)==0:print(i/fps,'fps=',round((i-start*fps)/(time.perf_counter()-at),1),flush=True)
  p.stdin.close();sys.exit(p.wait())

