import skia as K, numpy as np, os,sys,time
from math import *
from sheet import D
def clamp(x):return max(0,min(x,1))
def ease(a,b,x):
 u=clamp((x-a)/(b-a));return u*u*(3-u*2)
def span(a,b,c,d,t):return ease(a,b,t)*ease(d,c,t)
fdir='/usr/share/fonts/truetype/artifacts/'
cn=K.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc',2) or K.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',2)
mono=K.Typeface.MakeFromFile(fdir+'dm-mono/DMMono_400Regular.ttf')
bold=K.Typeface.MakeFromFile(fdir+'inter/Inter_700Bold.ttf')
white=0xEDF6FE;orange=0xFFB85A; ice=0x72DDFF
def paint(cl,a=1,w=0):
 p=K.Paint(Color=(round(clamp(a)*255)<<24) | cl,AntiAlias=True)
 if w!=0:
  p.setStyle(K.Paint.kStroke_Style);p.setStrokeWidth(w)
 return p
def line(x,y,xx,yy,cl,a=1,w=1):C.drawLine(x,y,xx,yy,paint(cl,a,w))
def dot(x,y,r,cl,a=1,w=0):C.drawCircle(x,y,r,paint(cl,a,w))
def txt(x,y,s,sz,cl=white,a=1,ty=mono,align=-1,space=0,shadow=0):
 if a<.009:return
 font=K.Font(ty,sz);font.setSubpixel(True);font.setHinting(K.FontHinting.kSlight)
 ll=font.measureText(s)+max(len(s)-1,0)*space
 if align>=0:x-=ll*(.5+.5*align)
 p=paint(cl,a)
 if shadow:
  C.drawString(s,x,y+3,font,paint(0x030813,.43*a,4))
  C.drawString(s,x,y+1,font,paint(0x030813,.6*a,2))
 if space:
  for ch in s:
   C.drawString(ch,x,y,font,p);x+=space+font.measureText(ch)
 else:C.drawString(s,x,y,font,p)
def path(points):
 p=K.Path();p.moveTo(*points[0])
 for point in points[1:]:p.lineTo(*point)
 p.close();return p
def title(t,ending):
 te=(t-114 if ending else t-8);e=ease(0,.9,te);q=(1-ease(5.3,6,te) if ending else 1-ease(7.52,8.86,te));f=.81+.21*e+.025*sin(te*.96)
 a=e*q
 if a<=.01:return
 C.save();C.translate(960,540);C.scale(f*(1-q*.02),f*(1-q*.02))
 # Custom-cut wordmark, a broad angular grotesk built as outline polygons
 A=[[(0,102),(59,0),(78,0),(137,102),(111,102),(68.5,27),(26,102)],[(50,85),(60.5,66),(75,66),(86,85)]]
 S=[[(112,0),(104,21),(31,21),(24,28),(24,35),(30,40),(92,40),(110,54),(110,86),(94,102),(0,102),(8,81),(82,81),(88,75),(88,68),(82,62),(20,62),(2,48),(2,16),(18,0)]]
 T=[[(0,0),(126,0),(116,22),(73,22),(73,102),(49,102),(49,22),(0,22)]]
 R=[[(0,0),(98,0),(115,17),(115,53),(100,68),(87,68),(119,102),(88,102),(38,47),(87,47),(92,42),(92,27),(86,21),(23,21),(23,102),(0,102)]]
 spread=1+.024*te+(1-e)*.52+(1-q)*.45
 for i,(x,poly) in enumerate(zip([-370,-209,-64,93,233],[A,S,T,R,A])):
  j=ease(.06+.081*i,.79+.078*i,te)*q
  C.save();C.translate((x+65)*spread-65,-52+45*(1-j))
  if te<1.24:
   C.clipRect(K.Rect.MakeXYWH(-2,-6,155,120*j))
  m=paint(white,j);m.setShader(K.GradientShader.MakeLinear([(0,-8),(60,116)],[K.Color(225,254,255,round(255*j)),K.Color(255,255,255,round(255*j)),K.Color(156,191,226,round(255*j))],[0,.39,1.]))
  for l in poly:
   P=path(l)
   if te<1.14:
    C.save();C.translate(sin(i*7+te*12)*23*(1-j),0);C.drawPath(P,paint(ice,.8*(1-j)));C.restore()
   C.drawPath(P,m)
  C.restore()
 txt(6,-101,'GPT-6.3',26,white,a,bold,0,13)
 line(-201,-111,-124,-111,ice,.67*a,1);line(124,-111,201,-111,ice,.67*a,1)
 txt(6,131,'MAX',37,orange,a,bold,0,17)
 C.restore()
def radio(t,a,loc='STATION    03'):
 x=99;y=113;txt(x+91,y,loc,20,white,a,mono,-1,3)
 for i in range(17):
  k=.18+.82*abs(sin(t*9+i*.81))**1.7*abs(sin(.196*i))
  line(x+i*3.7,y-8-k*16,x+i*3.7,y-8+k*16,orange,a,2)
def post(ctx,t):
 global C
 C=ctx
 if 98<t<105 or 64<=t<84:
  a=(span(98,99.1,104.5,105,t) if t>=98 else .75*span(64.26,64.7,83.55,83.94,t))
  p=K.Paint(Shader=K.GradientShader.MakeLinear([(0,831),(0,1024)],[0x0004060a,K.Color(4,6,10,round(192*a))]))
  C.drawRect(K.Rect.MakeXYWH(0,830,1920,250),p)
 if 0<t<7.8:radio(t,span(.14,.51,6.93,7.42,t))
 if 8<=t<17.1 or t>=114:title(t,t>=114)
 if 99.21<t<104.6:radio(t,span(99.26,99.6,104.07,104.56,t))
 for start,end,speaker,s in D:
  if start-.13<t<end:
   a=span(start-.13,start+.075,end-.17,end,t)
   cnm=0xffe1ba if speaker else 0xf8fbff
   txt(960,984,s,43,cnm,a,cn,0,0,True)
 if 22<t<29.7:
  a=span(22.14,22.9,27.62,29.23,t)
  txt(960,363,'永 夜 城',65,white,a,cn,0,0,True)
  txt(964,410,'NIGHTFALL   /   03',20,ice,a,mono,0,4)
 if 30<=t<40:
  a=span(30.08,30.68,38.8,39.73,t)
  txt(1810,124,'潮汐锁定',36,white,a,cn,1,8)
  txt(1810,164,'TIDAL LOCK',19,white,a*.82,mono,1,3)
 if 40<=t<48:
  a=span(43.8,44.13,47.73,47.91,t)
  radio(t,a)
 if 48<=t<54:
  a=span(48.0,48.52,53.47,53.94,t)
  txt(1770,948,'光路模拟',31,ice,a,cn,1,4)
  txt(1770,984,'RAY TRACING',18,white,.84*a,mono,1,3)
 if 54<=t<64:
  a=span(54.1,54.49,63.71,63.97,t)
  e=t-54
  txt(101,827,'NIGHTFALL   /   TOPOGRAPHY',22,ice,a,mono,-1,2)
  if e>2.68:
   q=0 if e<5.34 else (1 if e<8.14 else 2)
   name=['01   /   OCCLUDED','02   /   OVERSHOOT','03   /   RELAY'][q]
   col=[0xFF7255,orange,ice][q]
   txt(100,890,name,29,col,a*ease(2.67,3.56,e),mono)
 if 104.5<=t<114:
  a=span(104.59,105.1,112.82,113.86,t)
  back=K.Paint(Shader=K.GradientShader.MakeLinear([(0,0),(940,0)],[K.Color(2,5,13,round(222*a)),0x0002060a]))
  C.drawRect(K.Rect.MakeXYWH(0,0,950,1080),back)
  codes=['struct Ray { origin: vec3, dir: vec3 };','fn reflect(incoming: vec3, normal: vec3) {','  return incoming - 2.0 * normal','         * dot(incoming, normal);','}','','fn sunrise(time: f32) {','  let azimuth = radians(90.0);','  let edge = smoothstep(0.0, 1.0, time);','  let target = normalize(city - mirror);','  let source = normalize(star - mirror);','  let axis = normalize(source + target);','  rotate_panels(axis, edge);','  trace_light(azimuth);','}']
  txt(120,133,'ASTRA   /   FIRST LIGHT',25,orange,a,mono,-1,2)
  p=ease(104.7,111.8,t)*sum(len(c) for c in codes)
  for i,ch in enumerate(codes):
   if p<=0:break
   txt(120,225+41*i,ch[:int(p)],26,(white if i not in [0,1,6] else ice),.94*a,mono,-1,0,True)
   p-=len(ch)
