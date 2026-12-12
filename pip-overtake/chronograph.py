"""Draw the spectrometer dial, recessed gold horological chapter ring and counter."""
import math
from PIL import Image,ImageDraw,ImageFont
import os,subprocess
def font(face,size):
 path=subprocess.check_output(['fc-match','-f','%{file}',face]).decode()
 return ImageFont.truetype(path,size)
S=2048;m=Image.new('RGB',(S,S));d=ImageDraw.Draw(m)
silver=(223,242,251);blue=(77,207,244);brass=(251,174,92);ivory=(255,233,189);dim=(97,113,131)
def p(th,r):return (1024+int(r*math.sin(th)),1024-int(r*math.cos(th)))
def ring(r,c,w):d.ellipse((1024-r,1024-r,1024+r,1024+r),outline=c,width=w)
for a,c,w in [(989,dim,3),(973,brass,5),(962,brass,1),(953,ivory,3),(901,brass,2),(851,dim,3),(794,brass,3),(773,brass,1),(617,brass,3),(604,ivory,2),(589,dim,2),(523,dim,2),(395,dim,2),(264,brass,1),(121,brass,4),(94,dim,2)]:ring(a,c,w)
for i in range(240):
 a=i*math.tau/240
 d.line([p(a,952),p(a,862 if i%20==0 else 887 if i%4==0 else 922)],fill=ivory if i%20==0 else blue if i%4==0 else brass,width=7 if i%20==0 else 4 if i%4==0 else 2)
 if i%4==0:d.line([p(a,568),p(a,522 if i%20==0 else 551)],fill=brass,width=5 if i%20==0 else 3)
for n,r in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
 a=n*math.tau/12
 d.text(p(a,689),r,font=font('Liberation Serif',122),fill=ivory,anchor='mm',stroke_width=1)
 d.polygon([p(a,791),p(a+.022,826),p(a,859),p(a-.022,826)],fill=blue if n%3==0 else brass)
 d.polygon([p(a,348),p(a+.017,436),p(a,481),p(a-.017,436)],fill=brass)
 d.line([p(a,133),p(a,301)],fill=dim,width=2)
for i in range(120):
 a=i*math.tau/120;d.line([p(a,260),p(a,232 if i%5==0 else 246)],fill=brass,width=3)
for i in range(8):
 a=i*math.tau/8
 d.polygon([p(a,365 if i%2==0 else 252),p(a+.41,56),p(a,124),p(a-.41,56)],outline=dim,width=4)
m.save('art/clock.png')
s=Image.new('RGB',(1536,160));g=ImageDraw.Draw(s)
for j,a in enumerate('0123456789.c'):g.text((j*128+64,80),a,fill=(255,255,255),font=font('DejaVu Sans Mono',143),anchor='mm')
s.save('art/velocity.png')
