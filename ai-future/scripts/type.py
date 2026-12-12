"""Type and edit list preparation. Outputs uncompressed film textures."""
import os,sys,pathlib,struct,subprocess,itertools
import numpy as np
from PIL import Image, ImageFont, ImageDraw,ImageFilter
from scipy.io import wavfile
from script import V
from pathlib import Path
Path('work').mkdir(exist_ok=True)
def raw(id,a):
 h,w,c=a.shape
 with open('work/'+id+'.raw','wb') as f:f.write(struct.pack('<iii',w,h,c)); f.write(a.tobytes())
def sprite(id,txt,pt=35,ft="mb",gap=0,subs=False):
 fonts={'bold':'/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','cn':'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','cserif':'/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc','mb':'/usr/share/fonts/truetype/artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf','dm':'/usr/share/fonts/truetype/artifacts/dm-mono/DMMono_400Regular.ttf','reg':'/usr/share/fonts/truetype/artifacts/dm-sans/DMSans_400Regular.ttf','classic':'/usr/share/fonts/truetype/artifacts/cormorant-garamond/CormorantGaramond_400Regular.ttf'}
 f=ImageFont.truetype(fonts[ft],pt,index=2 if ft in ('cn','bold','cserif') else 0)
 m=18
 img=Image.new('L',(int(f.getlength(txt)+len(txt)*(gap+2))+2*m,int(pt*2+2*m)))
 d=ImageDraw.Draw(img)
 if gap:
  x=m
  for ch in txt:
   d.text((x,m),ch,font=f,fill=255);x+=f.getlength(ch)+gap
 else:d.text((m,m),txt,font=f,fill=255)
 a,b,c,e=img.getbbox();tmp=img.crop((a-15,b-15,c+15,e+15))
 if subs:
  shadow=tmp.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
  g=np.asarray(tmp,dtype=np.float32);a=(g+(255-g)*np.asarray(shadow)*.92/255).clip(0,255).astype(np.uint8)
 else:a=np.asarray(tmp)
 raw(id,np.stack([np.asarray(tmp),a],axis=2))
def when(t):
 t=round(t*1000);return f'00:{t//60000:02d}:{(t//1000)%60:02d},{t%1000:03d}'
def titles():
 sprite('headline','如果有一天，AI 不再等待人类下达指令',72,'cserif',3)
 sprite('en','WHEN AI STOPS WAITING',28,'reg',11)
 sprite('astra','GPT-6.3 Astra',88,'mb',2)
 sprite('astra2','从聊天机器人到智能协作时代',35,'cn',8)
 sprite('final','未来，由我们共同创造。',64,'cserif',8)
 sprite('finalen','THE FUTURE IS BUILT TOGETHER.',30,'reg',8)
 for j,(c,en) in enumerate([('诞生','ORIGIN'),('进化','EVOLUTION'),('协作','COOPERATION  /  A FUTURE SCENARIO'),('边界','BOUNDARIES'),('未来','TOMORROW')]):
  sprite('a'+str(j),f'0{j+1}   /   '+c,25,'cn',5)
  sprite('b'+str(j),en,16,'dm',3)
 for j,c in enumerate(('研究','分析','编程','设计','审核','整合','理解','信任','责任','控制','创造','等待确认','未来设想','设计草案','待验证','重新设计','第一方案','步行距离','最短路径','无障碍通行','缓坡方案','轮椅通行','指令','交付','跨海湾步行桥','方案推演','人行桥','目标','需要确认','台阶','一个目标','六个工作间','海湾两岸')):
  sprite('c'+str(j),c,38,'cn',5)
 for j,txt in enumerate(('T I D E','F L O W','S C R I P T','D E S I G N','R E V I E W','M E R G E','A S T R A','D R A F T    0 1','P A U S E','C H E C K','R E V I S I O N    0 2','W A L K W A Y','G O A L','F U T U R E   S T U D Y','A S T R A   /   S T U D I O')):
  sprite('e'+str(j),txt,24,'dm')
 for j,txt in enumerate(('def simulate(paths):','    for path in paths:','        mesh = sweep(path)','        check(mesh)','dist = sum(segment.length)','shape = curve(points)','if not verified:','    return draft','while goal.pending:','    redraw(arc)','001   101   010   110','alpha( t ) = 0.82','if accessible(route):','    revisit(proposal)','P = ( x, y, z )','height = tide(t)','return simulation','mesh.normals.update()')):
  sprite('code'+str(j),txt,32,'dm')
 for j,ch in enumerate('ABCDEF0123456789{}<>.+-=!?'):sprite('glyph'+str(j),ch,38,'dm')
 for j,(t,txt,*_) in enumerate(V):sprite('S'+str(j),txt,44,'cn',0,True)
def write():
 slots=[];srt=[];votxt=''
 acts=['I  诞生','II  进化','III  协作','IV  边界','V  未来']
 prev=-1
 for j,(t,txt,s,rd,id) in enumerate(V):
  file=Path(f'audio/voice{j:02}.wav')
  nxt=V[j+1][0] if j<len(V)-1 else 187.7
  dura=3
  if file.exists():
   sr,y=wavfile.read(file); idx=np.flatnonzero(np.abs(y)>210)
   dura=(idx[-1]-idx[0])/sr+.14
  dur=min(nxt-t-.14,max(1.4,dura+.19))
  end=t+dur;start=t-.10
  slots.append(f'{j} {start:.3f} {end:.3f}')
  srt+=[f'{j+1}\n{when(start)} --> {when(end)}\n{txt}\n']
  act=sum([t>=x for x in (30,65,110,145)])
  if act!=prev:votxt+='\n'+acts[act]+'\n\n';prev=act
  votxt+=f"[{when(t)[3:8]}] {'设计师' if id==46 else 'Astra'}：{txt}\n"
 Path('work/subs.txt').write_text('\n'.join(slots)+'\n')
 Path('deliver/GPT63_Astra_AI_Future.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
 Path('deliver/旁白与对白.txt').write_text('如果有一天，AI 不再等待人类下达指令\nWHEN AI STOPS WAITING\nGPT-6.3 Astra：从聊天机器人到智能协作时代\n'+votxt+'\n[03:07] 片尾字卡（无声）：THE FUTURE IS BUILT TOGETHER.\n未来，由我们共同创造。\n',encoding='utf-8-sig')
def plates():
 for file in Path('assets').glob('*.png'):
  dst=Path('work/'+file.stem+'.raw')
  if dst.exists():continue
  # Decode source plates, preserving film textures at native size.
  w,h=Image.open(file).size
  src=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(file),'-threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
  raw(file.stem,np.frombuffer(src,dtype=np.uint8).reshape(h,w,3))
if __name__=='__main__':
 if len(sys.argv)<2:titles()
 write(); plates()
