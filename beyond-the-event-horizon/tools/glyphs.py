from pathlib import Path
import struct
from PIL import Image,ImageDraw,ImageFont,ImageFilter
timing=Path("delivery/事件视界之外.srt").read_text('utf-8-sig').strip().split('\n\n')
root='/usr/share/fonts/'
paths={'disp':'opentype/noto/NotoSerifCJK-Regular.ttc','sc':'opentype/noto/NotoSansCJK-Regular.ttc','mono':'truetype/liberation/LiberationMono-Regular.ttf','en':'truetype/dejavu/DejaVuSans-ExtraLight.ttf'}
def timestamp(s):
 a,b,c=s.split(':');return int(b)*60+float(c.replace(',','.'))
with open("work/glyphs.raw","wb") as f:
 def glyph(i,s,face,size,track=0,start=0,end=0):
  font=ImageFont.truetype(root+paths[face],size,2 if 'ttc' in paths[face] else 0)
  w=int(sum(font.getlength(c)+track for c in s))+60
  a=Image.new("L",(w,size*3+22));draw=ImageDraw.Draw(a);X=24
  for c in s:
   draw.text((round(X),2*size+2),c,fill=255,font=font,anchor="ls")
   X+=font.getlength(c)+track
  x,y,r,b=a.getbbox();a=a.crop((x-14,y-14,r+14,b+14));ao=a.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4.25))
  f.write(struct.pack('iiiff',i,*a.size,start,end));f.write(a.tobytes());f.write(ao.tobytes())
 for i,line in enumerate(timing):
  num,tc,s=line.strip().splitlines();a,b=map(timestamp,tc.split(' --> '))
  glyph(i,s.rstrip('，。'),'sc',45,1,a,b)
 glyph(34,'L U M E N    /    0 7','mono',21,3)
 glyph(35,'MISSION   YEAR   07','mono',17,2)
 glyph(36,'GPT-6.3   /   ASTRA','mono',23,3)
 glyph(37,'OBSERVATION    A','mono',19,2)
 glyph(38,'OBSERVATION    B','mono',19,2)
 glyph(39,'+ 3.2 s','en',49,4)
 glyph(40,'IN PHASE','mono',23,5)
 glyph(41,'SPECTRUM','mono',22,3)
 glyph(42,'GEODESIC','mono',22,3)
 glyph(43,'CROSSCHECK','mono',22,3)
 glyph(44,'VECTOR  01   /   VERIFIED','mono',22,2)
 glyph(45,'BEYOND THE EVENT HORIZON','en',65,15)
 glyph(46,'事件视界之外','disp',53,19)
 glyph(47,'THE FUTURE IS BUILT TOGETHER.','en',31,9)
 glyph(48,'未来，由我们共同创造。','sc',29,5)
 glyph(49,'GPT-6.3    /    ASTRA     +     LUMEN 07','mono',21,2)
 glyph(50,'原 创 科 幻 短 片    •    情 节 与 系 统 设 定 为 虚 构','sc',18,1)
 glyph(51,'0 1','mono',21,1);glyph(52,'0 2','mono',21,1)
 paths['bold']='opentype/noto/NotoSerifCJK-Bold.ttc'
 glyph(53,'事件视界之外','bold',143,5)
 glyph(54,'BEYOND  THE  EVENT  HORIZON','en',32,8)
 glyph(55,'GPT-6.3   /   ASTRA','mono',32,4)
 glyph(56,'科幻短片','sc',30,4)
