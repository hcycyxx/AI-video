"""1:1 indexed replay of the Three.js frames and GLSL using an offscreen GL 3.3 rasterizer."""
from pathlib import Path
import os,sys,math,json,time,subprocess as sp
import numpy as np
from PIL import Image
import moderngl as gl
root=Path(os.getenv('WORK','work'))
rev=Path('review');rev.mkdir(exist_ok=True)
W=int(os.getenv('W',1920));H=W*9//16
ctx=gl.create_standalone_context(backend='egl',require=330)
print('Device',ctx.info['GL_RENDERER'],W,H,flush=True)
def shader(s):return Path('src/'+s).read_text()
def program(a,b=None):
 return ctx.program(vertex_shader=shader(a+'.vert'),fragment_shader=shader(b or (a+'.frag')))
def put(z,k,v):
 if k in z:
  if hasattr(v,'__len__')and len(v)>4:z[k].write(np.asarray(v,'f').tobytes())
  else:z[k].value=v
def bind(z,s):
 for k in ['vp','iv','p','lens','cam','t','u']:put(z,k,s[k])
 put(z,'seq',s['j']);put(z,'width',float(W))
hero=program('hero')
shards=ctx.program(vertex_shader=shader('shard.vert').replace('#version 330','#version 330\n'+shader('crater.glsl')),fragment_shader=shader('shard.frag'))
def icos():
 phi=(1+math.sqrt(5))/2
 v=np.array([(0,a,b*phi)for a in(-1,1)for b in(-1,1)]+[(a,b*phi,0)for a in(-1,1)for b in(-1,1)]+[(a*phi,0,b) for a in(-1,1)for b in(-1,1)],'f')
 return np.asarray([v[[i,j,k]]*.53 for i in range(12)for j in range(i)for k in range(j)if max(np.linalg.norm(v[a]-v[b])for a,b in[(i,j),(i,k),(j,k)])<2.02],'f')
rock=ctx.vertex_array(shards,[(ctx.buffer(icos().tobytes()),'3f','pos')])
stream=program('stream');ribbons=ctx.vertex_array(stream,[])
spray=program('spray');droplets=ctx.vertex_array(spray,[])
grade=program('image','grade.frag');post=ctx.vertex_array(grade,[])
atlas={'waves':'ripples.png','clouds':'cloudbank.png','stars':'stardust.png','land':'terrain.jpg','mist':'clouds.jpg','moon':'regolith.png','jupiter':'bands.jpg','bending':'bending.png','dialTex':'clock.png','speedTex':'velocity.png'}
maps=[]
for n,f in enumerate(atlas.values(),1):
 a=Image.open('art/'+f).convert('RGBA')
 tex=ctx.texture(a.size,4,a.tobytes());tex.build_mipmaps()
 tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);maps.append(tex);tex.use(n)
layers={}
def getbg(k):
 if k not in layers:
  z=ctx.program(vertex_shader=shader('image.vert'),fragment_shader='#version 330\n'+shader('common.glsl')+shader('crater.glsl')+shader(k+'.glsl'))
  put(z,'colormap',0)
  for n,s in enumerate(atlas,1):put(z,s,n)
  layers[k]=(z,ctx.vertex_array(z,[]))
 return layers[k]
def surface(w,h):
 l=ctx.texture((w,h),4);l.repeat_x=l.repeat_y=False;l.filter=(gl.LINEAR,gl.LINEAR)
 return l,ctx.framebuffer([l],ctx.depth_renderbuffer((w,h)))
mir,ref=surface(W//2,H//2);img,frame=surface(W,H);out=ctx.simple_framebuffer((W,H),components=4)
grade['beauty'].value=11
vals=json.loads((root/'frames.json').read_text());script=vals['script'];parts=[]
mat=np.memmap(root/'motion.bin',dtype='f',mode='r').reshape(3600,-1,16)
with (root/'mesh.bin').open('rb') as f:
 for r in vals['meta']:
  v=ctx.buffer(f.read(r['nv']*48));ii=ctx.buffer(f.read(r['ni']*4))
  g=ctx.vertex_array(hero,[(v,'3f 3f 3f 8x 1f','pos','nor','col','kind')],ii)
  parts.append((g,r['id']))
def draw_rider(i,y):
 hero['reflectY'].value=y
 for g,idx in parts:
  hero['model'].write(mat[i,idx].tobytes());hero['rim'].value=int(idx in (0,1));g.render()
def shot(i):
 s=script[i];j=s['j'];t=s['t']
 key=['sea','sea','sea','orbit','lunar','lunar','lunar','planets','planets','hole','hole','tunnel','tunnel','lunar','sea'][j]
 bg,fullscreen=getbg(key)
 bind(hero,s);bind(bg,s);bind(grade,s)
 if key=='sea' and s['p'][0]>-8:
  ref.use();ref.clear(0,0,0,0);ctx.enable(gl.DEPTH_TEST);draw_rider(i,s['p'][0])
 frame.use();frame.clear(0,0,0,1);mir.use(0)
 ctx.disable(gl.DEPTH_TEST)
 fullscreen.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 if key=='lunar' and t>17.85:
  bind(shards,s);rock.render(instances=495)
 if j>1:
  bind(stream,s);ctx.enable(gl.BLEND);frame.depth_mask=False
  ctx.blend_func=(gl.SRC_ALPHA,gl.ONE,gl.ZERO,gl.ONE)
  stream['mode'].value=0;ribbons.render(vertices=8*42*6)
  stream['mode'].value=1;ribbons.render(vertices=(900 if j<10 else 1920)*6)
  ctx.disable(gl.BLEND);frame.depth_mask=True
 draw_rider(i,0.)
 ctx.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE);frame.depth_mask=False
 ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
 if key=='sea' and s['p'][0]>-25:
  bind(spray,s);droplets.render(gl.POINTS,vertices=3120)
 frame.depth_mask=True;ctx.disable(gl.BLEND|gl.PROGRAM_POINT_SIZE|gl.DEPTH_TEST)
 out.use();img.build_mipmaps(0,5);img.filter=(gl.LINEAR_MIPMAP_NEAREST,gl.LINEAR);img.use(11)
 post.render(vertices=3)
 return out.read(components=4)
def test(ids):
 ts=time.time()
 for j,i in enumerate(ids):
  image=Image.frombytes('RGBA',(W,H),shot(i)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
  image.save(rev/('shot-%04d.jpg'%i),quality=94,subsampling=0)
  print('Still',i,'s/frame',round((time.time()-ts)/(j+1),3),flush=True)
def valid(f):
 if not f.exists():return False
 try:
  r=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','csv=p=0',str(f)])
  return r.strip()==b'1920,1080,60/1,120'
 except:return False
def reel(j):
 assert W==1920 and H==1080
 f=root/f'reel-{j:02d}.mp4'
 if valid(f):
  print('verified existing',j,flush=True);return
 tmp=f.with_suffix('.part.mp4')
 p=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','60','-i','-','-filter_threads','1','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-threads','2','-c:v','libx264','-preset',os.getenv('PRESET','veryfast'),'-crf','15.5','-g','120','-bf','2','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-maxrate','34M','-bufsize','56M','-y',str(tmp)],stdin=sp.PIPE)
 start=time.time()
 for i in range(j*120,j*120+120):
  p.stdin.write(shot(i))
  if i%30==29:print('Frame',i+1,'reel',j,'fps',round((i%120+1)/(time.time()-start),2),flush=True)
 p.stdin.close();assert p.wait()==0 and valid(tmp),str(f)
 tmp.replace(f)
if __name__=='__main__':
 if sys.argv[1]=='test':test([int(i)for i in sys.argv[2:]])
 else:
  for j in range(int(sys.argv[1]),int(sys.argv[2])):reel(j)
