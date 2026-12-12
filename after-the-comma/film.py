from sheet import *
from math import *
import os, sys, time, random, functools
from contextlib import contextmanager
from functools import lru_cache as lru
import skia as s, numpy as np
# 海风动画 / The comma keeper
W,H=1920,1080
K='092038'; BLACK='07192D'; INK='123451'; TEAL='27859A'; SEA='2476AB'; ICE='88D9E4'; SNOW='E9F8F6'; WH='FFF3CF'; GOLD='FFC359'; SAND='E8AC69'; PEACH='FF935E'; RED='F4503C'; BROWN='683047'; BG='06182F'
def clamp(x): return max(0,min(1,x))
def smo(x): x=clamp(x); return x*x*(3-2*x)
def sm(t,a,b): return smo((t-a)/(b-a))
def lerp(a,b,f): return a+(b-a)*f
def bend(t,a,b,overshoot=1.5):
 x=clamp((t-a)/(b-a))-1
 return 1+x*x*((1+overshoot)*x+overshoot)
def ck(t,a,b,span=.4): return sm(t,a,a+span)*sm(t,b,b-span)
def quad(x): return 1-(1-clamp(x))**3
def sine(x): return .5+.5*sin(x)
@lru(32768)
def cc(code,alpha=255): return int(code,16)|(max(0,min(255,alpha))<<24)
def col(code,a=1): return cc(code,round(a*255))
def mix(c,d,t): return ''.join('%02X'%round(lerp(int(c[i:i+2],16),int(d[i:i+2],16),clamp(t))) for i in [0,2,4])
@lru(8192)
def brush(c,alpha=255,w=0):
 pp=s.Paint(AntiAlias=True,Color=cc(c,alpha))
 if w:
  pp.setStyle(s.Paint.kStroke_Style); pp.setStrokeCap(s.Paint.kRound_Cap); pp.setStrokeJoin(s.Paint.kRound_Join); pp.setStrokeWidth(w)
 return pp
def p(c,a=1,w=0): return brush(c,round(a*255),w) if type(c)==str else c
def grad(x,y,u,v,clrs,pts=None,a=1):
 return s.Paint(AntiAlias=True,Shader=s.GradientShader.MakeLinear([(x,y),(u,v)],[col(k,a) if type(k)==str else col(*k) for k in clrs],pts))
def vgrad(y0,y1,*clrs,a=1): return grad(0,y0,0,y1,clrs,a=a)
def glow(x,y,r,c,a=.4,z=None):
 if a<.002 or r<.1:return
 pp=s.Paint(AntiAlias=True,Shader=s.GradientShader.MakeRadial((x,y),r,[col(z or c,a),col(c,.57*a),col(c,.10*a),col(c,0)],[0,.28,.69,1]))
 C.drawCircle(x,y,r,pp)
def rect(x,y,w,h,c,a=1,r=0,st=0):
 bb=s.Rect.MakeXYWH(x,y,w,h)
 if r:C.drawRoundRect(bb,r,r,p(c,a,st))
 else:C.drawRect(bb,p(c,a,st))
def oval(x,y,rx,ry,c,a=1,w=0):
 C.drawOval(s.Rect.MakeXYWH(x-rx,y-ry,rx*2,ry*2),p(c,a,w))
def disc(x,y,r,c,a=1,w=0): C.drawCircle(x,y,r,p(c,a,w))
def line(x,y,u,v,c,w=2,a=1):C.drawLine(x,y,u,v,p(c,a,w))
def path(points,c,a=1,w=0,close=True):
 q=s.Path(); q.moveTo(*points[0])
 for pt in points[1:]:
  if len(pt)==2:q.lineTo(*pt)
  elif len(pt)==4:q.quadTo(*pt)
  elif len(pt)==6:q.cubicTo(*pt)
  else:q.moveTo(pt[0],pt[1])
 if close:q.close()
 C.drawPath(q,p(c,a,w))
 return q
def poly(pts,c,a=1,w=0):
 q=s.Path();q.addPoly(pts,True);C.drawPath(q,p(c,a,w));return q
def stroke(points,c,w=2,a=1):return path(points,c,a,w,False)
def curve(points,c,w=2,a=1):
 q=s.Path();q.addPoly(points,False);C.drawPath(q,p(c,a,w))
@contextmanager
def xf(x=0,y=0,k=1,rot=0,sy=None):
 C.save();C.translate(x,y)
 if rot:C.rotate(rot)
 if k!=1 or sy is not None:C.scale(k,k if sy is None else sy)
 yield
 C.restore()
@contextmanager
def frame(x=960,y=540,k=1,r=0):
 with xf(x,y,k,r):
  C.translate(-960,-540)
  yield
@contextmanager
def opacity(a):
 if a>.9999:
  yield
 else:
  C.saveLayer(None,s.Paint(Alphaf=clamp(a)));yield;C.restore()
@contextmanager
def clip(q):C.save();C.clipPath(q,doAntiAlias=True);yield;C.restore()
@contextmanager
def cliprect(x,y,w,h):C.save();C.clipRect(s.Rect.MakeXYWH(x,y,w,h));yield;C.restore()
@lru(20)
def face(which):
 pth='/usr/share/fonts/truetype/artifacts/'
 f={'latin':'cormorant-garamond/CormorantGaramond_700Bold.ttf','it':'cormorant-garamond/CormorantGaramond_400Regular_Italic.ttf','lab':'dm-mono/DMMono_400Regular.ttf','pen':'caveat/Caveat_700Bold.ttf','bold':'space-grotesk/SpaceGrotesk_700Bold.ttf','roman':'bodoni-moda/BodoniModa_400Regular.ttf'}
 if which in f:
  typ=s.Typeface.MakeFromFile(pth+f[which])
 else:
  typ=s.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/Noto'+('Sans' if 'ss' in which else 'Serif')+'CJK-'+('Bold' if 'b' in which else 'Regular')+'.ttc',2)
 assert typ,which
 return typ
@lru(450)
def font(which,size):
 f=s.Font(face(which),size)
 f.setSubpixel(True);f.setEdging(s.Font.Edging.kAntiAlias);f.setHinting(s.FontHinting.kNone)
 return f
def word(x,y,st,sz,fill=WH,f='cj',a=1,anchor='center',w=0,track=0):
 ft=font(f,sz);wid=ft.measureText(st)+track*(len(st)-1)
 if anchor=='center':x-=wid*.5
 if anchor=='right':x-=wid
 pp=p(fill,a,w)
 if track:
  for ch in st:
   C.drawString(ch,x,y,ft,pp);x+=ft.measureText(ch)+track
 else:C.drawString(st,x,y,ft,pp)
 return wid
def star(x,y,r,c=WH,a=1,rot=0,ratio=1.25):
 if r<.1:return
 with xf(x,y,1,rot,ratio):
  m=.16*r
  path([(0,-r),(m,-m,r,0),(m,m,0,r),(-m,m,-r,0),(-m,-m,0,-r)],c,a)
def note(x,y,k,c=WH,a=1,rot=-9,doub=False):
 with xf(x,y,k,rot):
  with xf(0,0,1,-22):oval(0,0,14,9,c,a)
  rect(9,-49,5,48,c,a,2)
  if doub:
   with xf(34,-6,1,-22):oval(0,0,14,9,c,a)
   rect(43,-55,5,48,c,a,2)
   poly([(9,-49),(48,-55),(48,-43),(9,-37)],c,a)
  else:path([(12,-49),(18,-36,43,-38,23,-12),(31,-30,14,-27,12,-35)],c,a)
def ring(x,y,r,t,c=GOLD,k=.26,a=1):
 if 0<=t<1:
  rx=r*(.05+.95*t)**.57
  oval(x,y,rx,rx*k,c,a*(1-t)**1.4,4*(1-.7*t))
  if t>.13: oval(x,y,rx*.73,rx*k*.73,c,a*(1-t)**1.2,2)
def drop(x,y,r,c='80D3EA',angle=0,kt=1,halo=False):
 if halo:glow(x,y,r*3,c,.28)
 with xf(x,y,r/100,angle,r/100*kt):
  q=path([(0,-183),(-29,-100,-102,-69,-99,1),(-97,143,95,124,99,3),(104,-59,41,-103,0,-183)],vgrad(-141,100,mix(c,SNOW,.25),c,mix(c,INK,.37)))
  C.drawPath(q,p(WH,.65,3))
  path([(-43,-81),(-85,-36,-95,5,-72,28),(-61,31,-46,8,-42,-40),(-24,-96,-29,-103,-43,-81)],'FFFFFF',.83)
  disc(-54,47,10,SNOW,.8)
  stroke([(13,73),(59,64,71,27)],SNOW,7,.64)
def burst(x,y,t,r=150,n=12,c=GOLD,a=1):
 if not 0<=t<1:return
 for i in range(n):
  an=tau*i/n+(.3 if i%2 else 0)
  qr=r*(.7+.12*(i%4))*(.38+.75*quad(t)); dx=cos(an)*qr;dy=sin(an)*qr
  if i%3==1:star(x+dx,y+dy,16*a*(1-t),c,rot=i*8+22)
  elif i%3==2:disc(x+dx,y+dy,7*(1-t),c,a)
  else:line(x+dx*(.55+.39*t),y+dy*(.55+.39*t),x+dx,y+dy,c,6*(1-.8*t),a*(1-t))
def starfield(t,n=72,seed=61,moving=2,a=.65,y1=900):
 R=random.Random(seed)
 for i in range(n):
  x=R.uniform(15,1900)+sin(t*.17+i)*moving*3;y=R.uniform(0,y1)+cos(t*.23+i)*moving
  f=R.uniform(.08,.8)+.4*sine(i+t*.82)
  r=R.uniform(.75,3.8); co=WH if i%4 else GOLD
  if i%11==1:star(x,y,(6+2*sin(t*1.4+i))*f,co,a)
  else:disc(x,y,r,co,min(1,a*f))
def rain(t,n=130,speed=1,a=.4,seed=274,x0=-18,x1=1930,y0=-60,y1=1100):
 R=random.Random(seed)
 for i in range(n):
  z=R.uniform(.45,1.3)
  px=R.random();py=R.random()
  x=lerp(x0,x1,(px-t*speed*.068*z)%1);y=lerp(y0,y1,(py+t*speed*1.28*z)%1)
  line(x,y,x-2.8*z,y+25.7*z,SNOW,z*2,a*R.uniform(.2,.85))
def ellipse_shadow(x,y,rx,ry,a=.45,c=BLACK):
 with xf(x,y,1,0,ry/rx):glow(0,0,rx,c,a)
# Watercolour city layers, seeded architecture.
def sky(t,palette=0):
 if palette==0:colors=['071830','123355','246284','70A5A5','E1B58F']
 if palette==1:colors=['081731','1C4166','596891','FC9D6A','FBC775']
 if palette==2:colors=['071933','0A3356','185B74','3F838B','87B9AA']
 if palette==3:colors=['112943','2A617B','66B1BA','FACC93','FF975A']
 rect(-50,-50,2020,1180,vgrad(-35,970,*colors))
def city_strip(seed,width,height,near=0,warm=.3):
 R=random.Random(seed); x=-50;k=[.48,.82,1.16,1.55][near];
 main=['397487','254E69','153955','0C243D'][near]; bright=['478393','32617A','244A64','13334E'][near];dark=['31667A','1A425B','112E4A','081D34'][near]
 while x<width+20:
  w=R.uniform(96,266)*k; h=R.uniform(114,366)*k; y=height-h+sin(x/203+seed)*30+cos(x/352)*54
  fa=mix(main,bright,R.random());wincol=mix(fa,WH,.21)
  roof=R.randrange(4); roofh=(w*R.uniform(.22,.45) if roof in [0,1,3] else 0)
  rect(x,y,w,750,fa);rect(x,y,w*.23,760,main)
  if R.random()<.66:
   rect(x+.75*w,y-roofh-27*k,w*.092,roofh+39*k,dark);rect(x+.73*w,y-roofh-27*k,w*.133,8*k,main)
  if roof in [0,1,3]:
   path([(x-w*.1,y),(x+w*.18,y-roofh*.18,x+w*.41,y-roofh),(x+w*.67,y-roofh),(x+w*.83,y-roofh*.2,x+w*1.1,y)],dark)
   stroke([(x-w*.1,y),(x+w*.18,y-roofh*.18,x+w*.41,y-roofh),(x+w*.67,y-roofh),(x+w*.83,y-roofh*.2,x+w*1.1,y)],bright,k*3)
   if near>=1:
    for j in range(12):
     d=.48+j*.032
     line(x+w*d,y-roofh+5*k,x+w*(d*1.88-.61),y,dark,4*k,.7)
  else:
   if R.randrange(2):
    ax=x+w*.73;line(ax,y,ax-2,y-82*k,dark,2.1*k)
    for j in range(3):
     line(ax-18*k,y-(74-j*12)*k,ax+18*k,y-(74-j*12)*k,dark,1.8*k)
  rect(x-w*.07,y,w*1.14,9*k,dark);rect(x,y+9*k,w,8*k,BLACK,.17)
  cols=3 if w>130*k else 2
  for j in range(cols):
   for l in range(4 if near<2 else 3):
    wx=x+(j+.21)*w/cols; wy=y+k*(35+l*59); ww=w*.57/cols; wh=29*k
    if R.random()<warm:
     wc=R.choice(['F6CB88','FFD27B','F9A265','FFE4AF']);q=.8 if near>0 else .55
     rect(wx,wy,ww,wh,wc,q)
     if near>0:glow(wx+ww/2,wy+wh/2,ww*1.7,wc,.19)
    else:rect(wx,wy,ww,wh,dark,.8)
    if near>0:
     line(wx+ww*.53,wy,wx+ww*.53,wy+wh,fa,2*k)
     rect(wx-3*k,wy+wh,ww+6*k,4*k,dark)
  x+=w+R.uniform(-3,9)
@lru(16)
def strip(seed,near):
 global C
 old=C;sf=s.Surface(2820,1130);C=sf.getCanvas();C.clear(0);city_strip(seed,2820,760,near);C=old
 return sf.makeImageSnapshot()
def city(t,base=800,dr=10,near=2,ix=0,k=1):
 for i in range(near+1):
  xx=-395-dr*(1+.66*i)
  yy=base-760+i*164
  with xf(xx,yy,k):
   C.drawImage(strip(2532+i*225+ix,i),0,0)
def lights(t,seed=813,amount=32):
 R=random.Random(seed)
 for i in range(amount):
  x=R.uniform(-160,2100)+30*sin(t/4+i);y=R.uniform(245,1080)+26*cos(t/5+i)
  c=R.choice([GOLD,ICE,PEACH,'FE786B',SNOW]); rr=R.uniform(8,54);a=.1+.18*sine(i+t)
  disc(x,y,rr,c,a);glow(x,y,rr*2,c,a*.66)
def atmosphere(t,season=0):
 sky(t,season);starfield(t,55,a=.52,y1=520)
 glow(1410,272,355,'F9E9AD',.23);disc(1410,272,87,'FEE4AE'); glow(1410,272,188,'FCDB95',.36)
 hills(t)
 city(t,845,18*sin(t*.24),2)
def hills(t):
 for n,(h,c) in enumerate([(635,'3B7386'),(712,'22607A')]):
  pts=[]
  for j in range(60):
   x=j*40-120; y=h+74*sin(.006*x+3*n)+14*sin(.03*x+n)-31*cos(.017*x+3*n)+7*sin(.5*x+t*.03)
   pts.append((x,y))
  poly(pts+[(2200,1130),(-200,1130)],c,.64)


# Astra: ceramic body, cobalt boots, scarf and a compass star.
def astra(t,x,y,k=1,tilt=0,look=0,pose='normal',mood='normal',wash=0,wind=1,blink=0):
 glow(x,y-26*k,222*k,'FFD47E',.19)
 with xf(x,y,k,tilt):
  # two flyaway tails 
  f=sin(t*4.7);r=sin(t*3.8+.6)
  for i in [1,0]:
   pts=[]
   for j in range(25):
    u=j/24;u2=u*sin(t*3.5-u*7.2+i)
    a0=-42-(144+i*23)*u
    b0=63+u*(34+46*i+wash*61)-u*75*wind+35*u2*wind
    pts.append((a0,b0))
   last=pts[-1];bot=[(u,v+21+(18-6*i)*j/24) for j,(u,v) in enumerate(pts)]
   poly(pts+[(last[0]+18,last[1]+16)]+bot[::-1],['FC663B','CC353B'][i])
   curve([(j,v+5) for j,v in pts],['FFAC58','E4523C'][i],3)
   for jj in [19,21]:
    u,v=pts[jj];line(u,v+3,u,bot[jj][1]-2,GOLD,3)
  # body
  for sign in [-1,1]:
   u=sign*35;v=130-11*sign*sin(t*5) if pose!='sit' else 133
   stroke([(u,106),(u+sign*8,140,u+sign*16,v+13)],K,13)
   with xf(u+sign*22,v+18,sign,8*sin(t*7),1):
    path([(-14,-16),(9,-16),(15,-4,33,-12,37,4),(32,16,15,15,-12,13),(-19,8,-14,-16)],K)
    line(-9,10,26,10,TEAL,4);line(15,-2,24,-2,ICE,2)
  path([(-56,49),(-77,104,-48,135,2,134),(63,133,64,83,49,43)],vgrad(51,129,'FFC857','F4A341','E66A31'))
  oval(-14,103,20,22,'FBA341');line(14,83,13,128,BROWN,2,.4)
  for j in [96,113]:disc(23,j,5,BROWN);disc(22,j-1,2,WH)
  stroke([(-49,111),(-31,118,-22,108),(-26,93)],BROWN,3,.44)
  # animated arms
  for sign in [-1,1]:
   lift=0
   if pose in ['wave','happy'] and sign==1:lift=1
   if pose in ['up','surprise']:lift=1
   if pose=='baton' and sign==-1:lift=.78
   if pose=='point' and sign==1:lift=.4
   ex=(92+lift*45+lift*(8*sin(t*9.5)))*sign;ey=108+sin(5.2*t+sign)*5-lift*(116+11*cos(t*9.5))
   stroke([(49*sign,84),((79+lift*28)*sign,107-lift*34,ex,ey)],K,22)
   stroke([(48*sign,83),((77+lift*30)*sign,100-lift*31,ex,ey-3)],'FCA634',17)
   with xf(ex,ey,1,(0 if lift else sign*-24)):
    disc(0,0,17,INK);disc(0,-2,15,SNOW)
    disc(-sign*10,8,8,'93C3DA');disc(-sign*10,5,7,WH)
    if pose=='baton' and sign==-1:
     with xf(0,0,1,-46+31*sin(t*5.027)):
      line(0,-9,0,-109,'9D4D43',7);line(-1,-9,-1,-110,GOLD,4);star(0,-117,14,WH);glow(0,-117,25,GOLD,.6)
  # ceramic head
  path([(0,-144),(-71,-113,-113,-70,-111,-13),(-116,62,-75,83,-6,84),(58,87,109,59,109,-9),(109,-67,64,-113,0,-144)],INK,1,11)
  path([(0,-144),(-71,-113,-113,-70,-111,-13),(-116,62,-75,83,-6,84),(58,87,109,59,109,-9),(109,-67,64,-113,0,-144)],vgrad(-146,86,'FFF3CF','FFFBE4','CBE5D8','68AEC1'))
  path([(-93,-26),(-95,-41,-78,-81,-54,-93),(-45,-96,-43,-89,-51,-79),(-65,-66,-77,-46,-78,-28),(-82,-18,-90,-14,-93,-26)],'FFFFFF',.9)
  # sleepy antenna
  ax=20*sin(t*3.8)-53*wash;ay=-196+6*cos(t*3.1)+35*wash
  stroke([(1,-140),(13,-158,ax,ay)],GOLD,7);disc(0,-143,11,PEACH)
  glow(ax,ay,64,GOLD,.6)
  star(ax,ay,29,'FFB44C',1,13*sin(t*3));star(ax,ay,18,WH,1,13*sin(t*3))
  # scarf collar
  path([(-78,48),(-28,70,36,72,80,46),(82,52,84,70,76,80),(32,100,-26,98,-73,85),(-91,74,-85,58,-78,48)],vgrad(48,95,'FF9752','FE5B39','BD3940'))
  stroke([(-77,57),(-36,73,34,78,78,55)],'FFBF67',4,.74)
  oval(-70,72,22,24,'E3453E');star(-68,70,12,WH,1,12)
  # face 
  with xf(look*21,-9):
   for side in [-1,1]:
    u=side*40
    oval(side*69,25,17,9,'FD8266',.52)
    if mood=='happy' or mood=='shy':
     stroke([(u-13,3),(u,-17,u+13,3)],K,7)
    elif mood=='squint':
     stroke([(u+side*11,-8),(u-side*11,0),(u+side*11,9)],K,6)
    else:
     bb=(t+.04)%3.87; b0=max(1-sm(abs(bb-.14),.012,.105),blink)
     if b0>.89:line(u-10,2,u+11,2,K,5)
     else:
      oval(u,0,13+(mood=='shock')*3,(23+(mood=='shock')*5)*(1-b0),K)
      disc(u-3+look*4,-8*(1-b0),5.4*(1-b0),SNOW)
      disc(u+5,9*(1-b0),2.3*(1-b0),ICE)
    if mood=='shock':stroke([(u-13,-34),(u,-40,u+11,-35)],K,4)
   if mood=='shock':oval(0,24,10,14,K)
   elif mood=='squint' or mood=='shy':stroke([(-11,22),(0,14,11,22)],K,4.5)
   else:stroke([(-12,17),(0,33,12,17)],K,5.2)
  if wash: 
   with opacity(wash):
    path([(-78,-78),(-32,-160,51,-136,92,-60),(89,-32,79,-20,75,-40),(69,-74,32,-69,18,-81),(21,-64,-1,-28,-2,-82),(-39,-80,-58,-75,-78,-78)],'96DCE3',.9)
    drop(85,-45,10)
 # end
def floating(t,x,y,k,**kwargs):
 astra(t,x+13*k*cos(t*1.85),y+20*k*sin(t*2.6),k,**kwargs)
def comma(x,y,r,t,rot=0):
 glow(x,y,r*2.1,GOLD,.62)
 with xf(x,y,r/100,rot):
  path([(5,-66),(-66,-63,-80,22,-31,41),(-8,52,11,48,19,41),(15,67,-14,86,-41,103),(-51,114,-39,124,-28,120),(43,95,83,29,66,-23),(57,-48,30,-68,5,-66)],vgrad(-66,118,WH,'FFCF63','F89849'))
  stroke([(-30,-28),(-21,-48,5,-46)],SNOW,7,.83)
  star(45,-51,13+5*sin(t*3),WH)
def staple(x,y,k,c=WH,rot=0):
 with xf(x,y,k,rot):
  line(-50,0,-12,0,c,1.8);line(12,0,50,0,c,1.8);star(0,0,7,c,ratio=1.1)
def subtitle(t):
 for n,(xx,st,_,_) in enumerate(VOICES):
  end=min(xx+DURATIONS[n]+.28,VOICES[n+1][0]-.05 if n<len(VOICES)-1 else 119.08)
  if t<xx-.11 or t>end:continue
  if n in [6,10,26]:continue
  q=ck(t,xx-.11,end,.18)
  rect(-22,790,1980,290,vgrad(790,1080,(BLACK,0),(BLACK,.13*q),(BLACK,.72*q)))
  if 17.5<t<25 or 108<t<115:rect(0,800,1920,280,vgrad(800,1080,(BLACK,0),(BLACK,.38*q),(BLACK,.70*q)))
  y=984+10*(1-q)
  word(960,y+4,st,50,BG,'ss',a=q*.8,w=6)
  word(960,y,st,50,'FFF8E5','ss',a=q)
def skyline(t,mode=0):
 sky(t,mode);starfield(t,n=125);hills(t);city(t,890,17*sin(t*.2))
def eaves(t,final=False):
 sky(t,2 if not final else 0)
 # broad dusk depth 
 hills(t); city(t,876,45*(t/8-.5),1)
 rect(-50,-50,2100,1200,vgrad(-20,910,('237B90',.09),('1A536D',.65),('103650',.72)))
 lights(t,amount=70)
 rain(t,116,.64,.34)
 # shelter
 with xf(12*t-42,0):
  path([(-200,-140),(2070,-95),(2080,37),(1230,111,926,225),(530,323,85,392,-200,422)],BLACK)
  for j in range(-1,12):
   u=j*193;v=397-.19*u
   with xf(u,v,1,-10):
    path([(-116,-390),(109,-390),(91,-14),(84,78,-80,79,-90,-16)],vgrad(-218,42,'102537','27506A','3C7E86'))
    rect(-94,-215,187,205,'0A253B',.32)
    oval(-1,-11,86,61,'69B6BA'); oval(0,-14,83,57,'0E2238')
    oval(0,-14,73,48,'234C65');oval(0,-13,62,41,'22405C')
    oval(0,-14,54,35,'162E48');star(0,-13,26,'30566B',.81,0,.79)
    if j%3==0:drop(-2,55+3*sin(j+t*4),9,'7CCCD7')
    stroke([(-83,10),(-56,42,12,58,56,32)],ICE,2,.86)
 # roof puddle
 path([(-220,784),(240,753,477,686,1238,712),(1760,726,2120,633,2160,688),(2130,1210),(-270,1220)],vgrad(698,1090,'7EBDC3','185875','0B3853','0B233C'))
 R=random.Random(67)
 for i in range(34):
  x=R.uniform(0,1910);y=R.uniform(773,1080)
  line(x,y,x+R.uniform(14,144),y+R.uniform(-2,4),ICE,R.uniform(1.3,4.3),.25)
  if i%4==0:ring(x,y+16,62,(t*.93+i*.351)%1,ICE,.19,.85)
 rain(t,28,1.2,.34,205)
def splash(x,y,age,sca=1,c=WH):
 if not 0<=age<1:return
 with xf(x,y,sca):
  R=random.Random(287)
  for i in range(14):
   a=R.uniform(-168,-12);u=R.uniform(72,245);r=R.uniform(4,15)*(1-age)
   xx=cos(radians(a))*u*age*1.27; yy=(sin(radians(a))*u*2*age+152*age**2)
   if yy>20:continue
   if i%4==1:star(xx,yy,r*1.35,c,1,age*49)
   else:oval(xx,yy,r,r*1.17,c,1-age*.6)
def drop_start(t,final=False):
 # first cue
 eaves(t,final)
 x=950+12*(min(t,1.7)-1.7)
 q=clamp((t-1.66)/.84)
 y=279+35*sm(t,.02,1.78)+q*q*432
 if t<2.5:
  if t<1.76:
   qg=sm(t,0,1.76)
   path([(x-25,236),(x+24,233),(x+4,260,x+30,y-15),(x-20,y-16),(x-7,269,x-25,236)],'FFE099')
  drop(x,y,35+16*sm(t,0,1.55),GOLD,0,.83+.25*sin(2*t)+q*.28,True)
 else:
  d=t-2.5
  ring(952,746,590,d/2.6,'FFDF86',.183);ring(952,746,880,d/3.4,WH,.153,.72)
  splash(952,742,d/.87,1.64)
  ellipse_shadow(956,751,382,85,.55*sm(d,3.9,.05),GOLD)
def who(t):
 scene=sm(t,4.3,6.83)
 if t<6.83:
  with frame(962,539,1.03+.014*min(3,t)):
   drop_start(t)
 if t>4.3:
  with opacity(scene):
   sky(t);starfield(t,170,17,y1=773);hills(t);city(t,993,32*sin(.2*t),2)
   glow(760,480,670,'3A98A9',.48)
   # washed trailing arcs
   for j in [1,2,3]:
    with xf(957,569,1,-16):
     oval(0,0,810-j*52,216-28*j,ICE,(.08+.06*sine(t*2+j))*sm(t,9,7),1.6)
 if 2.53<t<7.34:
  q0=sm(t,2.52,4.74);q1=sm(t,6.67,7.34)
  y=765-303*quad((t-2.54)/2.86)+13*sin(t*2.2)
  comma(952,y,(31+120*q0)*(1-q1)+.001,t,12*sin(t*2)*(1-q1)+q1*238)
 if t>6.68:
  fact=bend(t,6.68,7.43,1.27);slide=sm(t,8.85,10.85)
  x=954-396*slide;y=500+20*slide
  if t<8.23:burst(x,y,(t-6.82)/1.24,396,15)
  scale=(1.33+.09*sin(t*1.4)+slide*.06)*fact
  if scale>.003:floating(t,x,y,scale,tilt=(-35*(1-fact)+5*sin(t*2.2)),look=.74*slide,pose='wave' if 10.33<t<13.7 else 'normal',mood='happy' if 11.15<t<12.6 else 'normal')
  if t>9.48:
   f=sm(t,9.48,10.85)
   with xf(1248,518+36*(1-f)):
    line(-337,-139,-135,-139,GOLD,2,f*.9);line(135,-139,337,-139,GOLD,2,f*.9)
    word(0,-126,'GPT-6.3',40,WH,'lab',f,track=5)
    word(-127,67,'Astra',211,'FFF4D3','latin',f)
    star(148,23,13,GOLD,f)
    word(292,63,'Max',124,WH,'it',f)
    word(0,188,'逗 号 后 面',52,WH,'cj',sm(t,10.95,11.75),track=5)
    if t<14.34:
     v=sm(t,10.9,13.7)
     u=-379+798*v;h=110-43*sin(v*pi)+10*cos(2*pi*v)
     if 0<v<1:star(u,h,18,GOLD,sm(t,13.7,13.35),t*110);glow(u,h,55,GOLD,.63*sm(t,13.7,13.35))


def finish(t):
 # iris star and rain wipes on structural cuts
 for c,xx,yy,clr in [(17.5,581,262,'FFDB91'),(32.5,967,366,'FFE5B1'),(37.5,1350,340,'194563'),(63.75,967,400,'FFD180'),(78.75,969,560,'FFE3AE'),(87.50,934,514,'FFE4A1'),(107.95,957,395,'FCD38B'),(115,1293,331,'10334E')]:
  if abs(t-c)<.49:
   f=sm(abs(t-c),.47,.01)**2
   if f>.0005:
    disc(xx,yy,f*1740,clr,.23)
    disc(xx,yy,f*1543,clr)
    disc(xx,yy,f*1457,WH,.20)
    star(xx,yy,204*sqrt(f),WH,.54,f*90)
 if t>119.3:rect(0,0,W,H,'071828',sm(t,119.33,119.98))


def pencil(x,y,k,rot=-24):
 with xf(x,y,k,rot):
  path([(0,0),(33,-12),(228,-12),(228,12),(33,12)],vgrad(-12,12,'FFE8B3','D28256'))
  path([(27,-11),(42,-6,31,0),(47,5,29,12),(191,12),(194,-12)],vgrad(-10,10,'FFD87D','F6A530','DB603B'))
  poly([(0,0),(12,-5),(12,5)],K)
  rect(188,-12,20,24,'539BA7');rect(204,-12,24,24,RED,1,3)
  for j in [188,194,200]:line(j,-12,j,12,WH,1.5)
def desk_lamp(t):
 # sidelit brass lamp 
 oval(1545,820,144,19,BLACK,.46);oval(1545,798,109,25,'9E4E39')
 oval(1545,792,108,20,'E58649');oval(1545,781,83,13,'F8AF56')
 for w,c in [(35,'793742'),(19,'DB8050'),(5,'FFBB69')]:stroke([(1545,790),(1663,513),(1490,324)],c,w)
 for u,v in [(1661,513),(1545,772),(1489,322)]:
  disc(u,v,35,'8F4040');disc(u,v,28,'F7AA56');disc(u,v,13,'9F5050')
 path([(1455,394),(1518,487),(1642,872),(743,873)],grad(1431,416,1234,824,[(GOLD,.67),('FFC66F',.19),('FEAC4F',0)]))
 glow(1383,455,342,GOLD,.38)
 with xf(1440,391,1,29):
  rect(-42,-114,84,77,'A2483F',1,24)
  path([(-150,63),(-121,-130,117,-130,152,63)],vgrad(-78,86,'FD9654','EE503B','B6373C'))
  stroke([(-112,37),(-104,-8,-72,-38,-45,-41)],'FEC578',10,.8)
  oval(0,63,151,35,'713545');oval(0,63,141,29,'FFD685')
  oval(0,66,42,35,'FFFAAD');glow(0,65,277,'FFC366',.6)
def plant(x,y,k,t):
 with xf(x,y,k):
  for i in range(11):
   with xf(0,0,.83+.26*sin(5*i),-59+i*11+4*cos(i+t)):
    off=47*sin(i*81)
    stem=-140-53*sin(i*3)
    path([(0,0),(-55,-55,-34,stem+26,off,stem),(55,stem+55,26,-31,0,0)],vgrad(stem,-25,['5FC49E','7ABDB6','217E88'][i%3],'104862'))
    stroke([(0,0),(6,stem*.6,off*.6,stem*.86)],WH,2,.45)
  path([(-72,-20),(-55,83),(-51,103,50,103,57,81),(71,-20)],vgrad(-16,107,'E57943','A54236','653146'))
  rect(-76,-20,152,22,'FF9D59',1,4)
  for j in [-1,0,1]:star(32*j,35,12,WH,1)
def window(t,finish=False):
 # window scene, reappears on the final landing
 s0=t+108 if finish else t+17.5; q=sm(t,0,7.5)
 with frame(960-56*q,540+7*q,1.02+.086*q):
  atmosphere(s0,3 if finish else 1)
  if not finish:rain(s0,233,.56,.58)
  # upper and side wall 
  windowwidth=385+sm(t,.7,3.99)*188
  rect(0,-90,142,930,INK);rect(136,0,109,843,'683649')
  rect(148,-20,44,766,'BE684A');rect(188,-20,16,768,'953C40')
  rect(1456,-50,590,940,grad(1456,100,1930,100,['451F36','673448','482439']))
  rect(1424,-20,32,780,'BA6441')
  rect(1522,-20,190,963,'522638')
  rect(-20,-150,2130,204,vgrad(-5,57,'673747','A25F4F'))
  for side in [-1,1]:
   cx=837+windowwidth*side;stop=1444 if side==1 else 192
   left,right=min(cx,stop),max(cx,stop)
   rect(left,51,right-left,710,'38728D',.37)
   for j in range(3):rect(left,87+209*j,right-left,17,'683A44')
   rect(cx-19,53,40,707,'93464A');rect(cx-18,60,5,712,'EE9E62')
   rect(cx-8,442,24,56,GOLD,1,6)
   for j in [20,61]:
    if right-left>j:
     line(left+j,67,left+j,730,'633545',6)
  for j in range(6):
   with xf(1690,200+112*j,.9):
    # vintage wallpaper
    star(95,0,18,'B16A58',.27);star(159,56,18,'B16A58',.27)
  string_x=1184
  line(string_x,49,string_x,152,K,4)
  with xf(string_x,151,1,11*sin(t*.92)):
   path([(-40,73),(-37,-31,36,-27,41,73)],'95CFD6',.66)
   oval(0,76,46,9,WH,.68);line(0,36,0,142,SAND,3)
   disc(0,66,8,RED);rect(-13,136,26,73,RED,1,3);star(0,159,10,GOLD)
  ty=684
  rect(-80,ty,2110,467,vgrad(ty,1109,'D8834D','B75D48','803440','59253A'))
  rect(-80,ty,2110,25,'F1A457');line(-20,719,2011,719,'713140',7)
  R=random.Random(311)
  for j in range(67):
   u=R.uniform(-70,1960);v=R.uniform(734,1108)
   line(u,v,u+R.uniform(50,247),v+R.uniform(-6,6),'702D34',2,.34)
  plant(323,649,1.35,t)
  # flying hero
  ellipse_shadow(748,817,247,58)
  desk_lamp(t)
  rect(570,832,756,165,'76373D',1,9)
  with xf(958,906,1.23,-3,.73):
   rect(-329,-141,658,254,'F5D89E',1,10);rect(-329,-143,658,242,'FFF0CA',1,8)
   for i in [-1,1]:
    path([(0,-125),(i*175,-162,i*327,-141),(i*329,91),(i*153,70,0,100)],grad(i*311,0,0,0,['FFF0CB','FFEFCC','F0CE9C']))
    for j in range(6):line(i*23,-92+j*32,i*300,-92+j*32,'9A9894',1.6,.45)
   if finish:
    for j in range(8):
     note(-266+j*32,-5+21*sin(j*1.6),.62,K)
    for j in range(4):line(31,-84+j*39,120+(j%3)*66,-84+j*39,K,6,.72)
  pencil(1253,903,1.43,-38)
  oval(1441,960,117,18,BROWN,.52)
  oval(1455,923,125,23,'9AB6AC');oval(1455,918,113,19,WH)
  oval(1531,865,45,38,WH,1,14);rect(1364,805,164,116,vgrad(804,921,WH,'F5C98C'),1,35)
  oval(1446,810,81,22,WH);oval(1446,810,74,17,'733341');star(1445,864,26,RED)
  for i in range(3):
   stroke([(1422+i*21,791),(1398+sin(t*2.1+i)*15+i*21,726,1442+i*21,731,1415+i*21,680+12*sin(i+t*1.9))],WH,3,.45)
  if not finish:
   floating(s0,781-131*q,471-46*q,1.04+.08*q,look=.66,pose='wave' if t<2 else 'normal',mood='happy' if t<1.9 else 'normal',tilt=6*sin(t*2))
   if t>4.18:
    amt=bend(t,4.18,5.16,1.15)
    with xf(1045,325,max(amt,.01),-5):
     path([(-224,68),(-248,131,-309,136),(-209,155,-158,92)],WH)
     rect(-285,-106,579,211,WH,1,83)
     txt='我想把这场雨，'
     for j,ch in enumerate(txt):
      a0=sm(t,4.94+.214*j,5.25+.214*j)
      word(-195+j*69,23+(1-a0)*19,ch,63,RED if j==6 else K,'cjb',a0)
  else:
   floating(s0,856,409,1.3,look=-.28,pose='baton',mood='happy' if t>3 else 'normal',tilt=8*sin(t*2))
   # illustrations drawn out of the notebook
   for j in range(15):
    age=(t*.42+j*.38)%1
    xx=803+j*28+sin(age*6.28+j*1.26)*145
    yy=802-665*age
    if 670<xx<1030 and 200<yy<536:continue
    if j%3==2:star(xx,yy,12,GOLD,ck(age,0,1,.18),age*80)
    else:note(xx,yy,.42+.32*age,WH,ck(age,0,1,.27),24*sin(t*1.7+j),j%3==0)
 # end
def envelope(x,y,k,rot):
 with xf(x,y,k,rot):
  rect(-84,-53,168,106,INK,1,6);rect(-80,-49,160,98,'FACC8C',1,6)
  poly([(-79,-47),(0,11),(80,-47)],'FFF3CD');stroke([(-79,-47),(0,11),(80,-47)],PEACH,3)
  line(-79,46,-14,3,PEACH,3);line(79,46,14,3,PEACH,3);disc(0,10,15,RED);star(0,10,8,WH)
def bottle(t):
 k=sin(t*3)
 with xf(0,0,1.13,5*k):
  q=path([(-39,-144),(-36,-73),(-108,-55,-113,-6,-112,86),(-112,137,-63,141,0,141),(85,141,111,129,111,86),(113,4,103,-52,37,-73),(38,-144)],vgrad(-129,143,'E5F9DD','8CD9CE','40B3C3','27748A'))
  with clip(q):
   path([(-138,33),(-31,-52*k,29,78*k,138,16),(156,172),(-152,179)],vgrad(21,151,'1BB5CC','327BA2','16537C'))
   for j in range(8):
    xx=sin(77*j)*81;yy=114-(t*39+j*39)%121
    disc(xx,yy,2+j*.92,SNOW,.5,2)
   star(-30,53,29,WH,1,22);star(38,97,13,GOLD,1,22)
   stroke([(-80,63),(-80,6,-79,-18,-47,-34)],WH,13,.86)
  C.drawPath(q,p(INK,1,6))
  rect(-35,-174,70,60,'A35B3E',1,5);rect(-34,-174,67,14,'F2B565',1,5)
  rect(-49,-151,98,34,'B1DFCA',1,8);rect(-49,-151,98,34,INK,1,8,5)
  stroke([(-41,-85),(4,-101,41,-88)],RED,8)
  with xf(27,-92,.72,18):star(12,33,22,RED)
def bubbles(t):
 sky(t,0);hills(t);city(t,956,12*t);starfield(t,136);lights(t,519,25)
 for i,(cx,at) in enumerate([(488,.24),(1430,2.67)]):
  f=max(.001,bend(t,at,at+.78,1.31)*(1-sm(t,6.25+.28*i,6.75+.28*i)))
  y=441+13*sin(2*t+i*4.5)
  if f<.012:continue
  with xf(cx,y,f):
   glow(0,0,467,'78D8DD' if not i else 'FFC76F',.25)
   disc(0,0,262,WH,1,6);disc(0,0,279,ICE,.58,2)
   if not i:
    disc(0,0,252,vgrad(-255,273,'3A7E95','A0DAC4'))
    rain(t,24,.58,.62,x0=-149,x1=163,y0=-155,y1=165)
    bottle(t)
   else:
    q=s.Path();q.addCircle(0,0,254)
    with clip(q):
     rect(-283,-262,555,538,vgrad(-243,180,'E47448','FFD879','FDE4AB'))
     disc(113,-103,70,'FFF2C4');glow(113,-103,146,'FFD374',.58)
     for j in range(3):
      path([(-265,0+70*j),(-65,89+52*j,132,-127+103*j,317,23+69*j),(319,276),(-275,277)],['ED9B51','D45D42','7B3541'][j])
     with xf(95,145,.76): 
      for j in range(2):
       with xf(j*55,-12*j,1,-13+j*27):
        line(0,29,0,-89,BROWN,10)
        for v in [-1,1]:
         for w in range(3):path([(0,-85),(v*45,-125+w*21,v*67,-98+w*24),(v*63,-141+w*24,0,-96)],BROWN)
     envelope(-66+31*sin(t*2),-38+13*sin(t*2),1,-23+9*sin(t*2))
   for j in [1,2]:
    disc((286+38*j)*(1-2*i),79+32*j,24-5*j,WH,.88)
  if t>6.15:burst(cx,y,(t-6.25-.28*i)/.86,380,10,WH)
 # center
 look=lerp(-1,1,sm(t,2.44,2.85))*(1-sm(t,5.15,5.59))
 f=sm(t,5.64,5.95)*sm(t,6.88,6.53)
 astra(t,959+27*sin(15*t)*f,641+sin(2.5*t)*26,1.05+.45*sm(t,6.42,7.53),tilt=sin(t*4)*4+12*sin(t*14)*f,look=look,pose='surprise' if t>6.8 else 'normal',mood='squint' if f>.1 else 'normal')
def song(z):
 sky(z,1);hills(z);city(z,985,20*z);starfield(z,145)
 glow(1060,401,569,'FFD180',.29)
 for i in range(5):
  pts=[(x,630+73*sin(.0045*x+z*.86)+22*i) for x in range(-80,2040,26)]
  curve(pts,WH,2,.73)
 for j in range(13):
  x=((j*181+z*151)%(2220))-110
  y=659+73*sin(.0045*x+z*.86)+32*cos(71*j)
  note(x,y,1.17 if j%3==1 else .92,GOLD if j%3 else WH,.93,14*sin(j+z*2),j%4==2)
 for i in range(42):
  x=((i*791+z*86)%(2060))-70;y=659+102*sin(.0033*x+z*1.15)+74*cos(71*i)
  star(x,y,9*sine(i+2.7*z)+3,WH,.89,72*sin(z+i))
 if z<3.9:
  fade=sm(z,4.21,3.29)
  for j,ch in enumerate('写成一首歌'):
   fac=bend(z,.11+.16*j,.78+.16*j,.74)
   word(588+j*184,422+81*(1-fac)+10*sin(z*2+j),ch,145 if j<4 else 152,WH,'cj',fac*fade)
  with opacity(sm(z,.4,1.33)*fade):
   word(967,238,'A Song for the Rain',62,GOLD,'it')
 floating(z+32.5,320+419*z,594-74*sin(z*3)-112*sm(z,3.25,4.9),.61+.11*sm(z,3.1,4),tilt=12+8*sin(z*3),mood='happy',pose='up')


def gear(x,y,r,n,rot,c=GOLD,a=1):
 with xf(x,y,r/100,rot):
  for j in range(n):
   with xf(0,0,1,j*360/n):
    rect(-121/n*1.24,-101,242/n*1.24,24,c,a,3)
  disc(0,0,77,c,a,19);disc(0,0,28,c,a,14)
  for j in range(6):
   with xf(0,0,1,j*60):rect(-9,-73,18,51,c,a,3)
def blueprint(t,shine=False):
 rect(-50,-50,2020,1180,vgrad(-80,1140,'0F3958','1E5B78','154B66','09253F'))
 for j in range(-5,53):
  x=j*40+(t*12)%200;line(x,-60,x,1140,ICE,1.8 if j%5==0 else .95,.14 if j%5==0 else .073)
 for i in range(-3,31):
  y=i*40-3*t;line(-30,y,1950,y,ICE,1.8 if i%5==0 else .95,.14 if i%5==0 else .073)
 for cx in [31,1889]:
  for cy in [31,1049]:
   line(cx-17,cy,cx+17,cy,ICE,1,.56);line(cx,cy-17,cx,cy+17,ICE,1,.56)
 if shine:lights(t,374,14)
def clockface(x,y,r,t,dim=False):
 with xf(x,y,r/120,-6+6*sin(t*.4)):
  disc(0,0,121,INK)
  disc(0,0,119,WH,1,5);disc(0,0,104,ICE,.59,1.5)
  for j in range(60):
   with xf(0,0,1,j*6):
    line(0,-94,0,-77 if j%5==0 else -88,WH if j%5==0 else ICE,4 if j%5==0 else 1.5,.87)
  for turn,length in [(t*19,57),(t*96,89)]:
   with xf(0,0,1,turn):
    line(0,-length,0,14,GOLD,6)
  disc(0,0,11,RED)
def draft(z):
 blueprint(z);glow(939,471,570,ICE,.18)
 with frame(960-78*sm(z,0,7),540,.99+.04*sm(z,0,7),-1.6*sin(z*.61)):
  gear(1745,87,286,24,z*14,ICE,.19);gear(1453,403,169,16,-z*21,ICE,.21)
  gear(106,900,210,20,z*20,ICE,.19)
  # prototype of five roof tiles rendered by a moving pencil 
  x=1057;y=492
  rect(x-565,y-342,1130,635,ICE,.48,24,2)
  word(x-493,y-258,'RAIN  /  01',33,GOLD,'lab',.9,anchor='left',track=3)
  word(x+493,y-258,'雨声实验室',35,WH,'cj',.92,anchor='right',track=3)
  for i in range(4):
   u=x+(i%2*2-1)*511;v=y+(-291 if i<2 else 252)
   disc(u,v,5,ICE,.65)
  line(x-502,y-216,x+502,y-216,ICE,1.5,.72)
  d=sm(z,.2,3.45)
  x0=x-455+950*d
  with cliprect(148,51,x0-145,896):
   for j in range(5):
    u=x-341+171*j;v=y+87
    for r in [75,57]:oval(u,v,r,52*r/75,WH,.8,3)
    path([(u-75,v),(u-45,v-135),(u-24,v-188,u+30,v-173,u+45,v-135),(u+75,v)],WH,.9,3,False)
    star(u,v,25,ICE,.79)
    for l in range(4):
     line(u-51+31*l,v-53+sin(l*1.11)*-22,u-38+22*l,v-110-sin(l*1.11)*20,ICE,1.5,.67)
    pd=(z*.99-j*.267)%1 
    drop(u-19,y-189+115*pd,12,ICE,0,1,False)
   for j in [-1,1]:
    u=x+j*418;line(u,y+161,u,y+226,WH,1.3,.84);line(u,y+201,u-j*22,y+212,WH,2)
   line(x-418,y+201,x+418,y+201,WH,2)
   rect(x-59,y+174,118,54,'1B536F')
   word(x,y+212,'× 5',34,WH,'lab')
  if z<4.4:
   with opacity(sm(z,4.4,3.86)):
    pencil(x0+13,y-8+132*sin(z*10),1.33,-34-16*sin(z*6))
   floating(z,290,633,.87,tilt=12,look=1)
  if z>3.44:
   f=sm(z,3.4,4.65)
   rect(-120,-70,2270,1320,K,f*.69)
   for i,center in enumerate([465,1056,1648]):
    h=bend(z,3.75+.33*i,4.74+.33*i,.78)
    if h<.01:continue
    with xf(center,482,h):
     disc(0,0,237,INK);disc(0,0,230,'27647A');disc(0,0,220,ICE,1,3)
     disc(0,0,211,INK);star(0,-214,13,GOLD)
     if i==0:clockface(0,-6,135,z)
     elif i==1:
      for l in range(5):line(-135,l*31-72,133,l*31-72,ICE,1.7)
      note(-71,63,2.79,WH,1,-6,True);note(97,-9,1.67,GOLD,1,1)
     else:
      for l in range(-5,6):
       h0=(117-abs(l)*14)*(.45+.56*sine(z*6+3*l))
       line(l*28,-h0,l*28,h0,GOLD if l%2 else WH,13,.97)
     word(0,310,['时 机','音 高','力 度'][i],59,WH,'cjb')
     word(0,-285,'0'+str(i+1),33,GOLD,'lab')
def tag(num,en,zh,t,xx=105,yy=129):
 # etched labels
 with xf(xx,yy):
  line(-17,-46,-17,38,GOLD,4)
  word(9,-18,'0'+str(num)+'   '+en,25,ICE,'lab',.96,'left',track=3)
  word(7,50,zh,51,WH,'cjb',1,'left',track=5)
KEYS=['38969E','3682A1','306596','6C6B9C','A05467']
def tile(x,y,k,idx,lit=0,write=True):
 c=KEYS[idx]; dk=mix(c,BG,.54);lt=mix(c,ICE,.56);hl=mix(c,SNOW,.7)
 with xf(x,y,k):
  # rain tile
  path([(-109,10),(-74,-220),(-65,-278,66,-278,74,-220),(109,10)],grad(-99,-30,95,0,[dk,c,lt,c,dk]))
  for jj in [-1,1]:
   line(93*jj,-34,67*jj,-213,dk,7)
   line(84*jj,-48,60*jj,-201,lt,3)
   stroke([(75*jj,-207),(66*jj,-247,29*jj,-247)],hl,2,.64)
  stroke([(-68,-211),(-55,-260,55,-260,69,-211)],hl,3,.62)
  if lit>.002:glow(0,-118,186,GOLD,.56*lit);oval(0,-107,65,55,GOLD,.31*lit)
  oval(0,5,111,86,dk)
  oval(0,2,111,83,vgrad(-78,105,hl,c,dk));oval(0,4,96,70,INK)
  oval(0,4,80,58,mix(c,GOLD,lit))
  oval(0,4,72,51,dk,.73)
  if write:word(0,26,'宫商角徵羽'[idx],59,mix(WH,GOLD,lit),'cj')
  else:star(0,1,34,GOLD)
  for sx in [-88,88]:disc(sx,4,5,GOLD,.84)
  line(-139,84,139,84,INK,12);line(-124,81,124,81,lt,4)
def rain_hit(t,at,x,y,k,v,idx=0,cc=GOLD,dur=.81):
 # one rendered impact per sound cue 
 age=t-at;v0=v
 if -dur<age<0:
  q=1+age/dur
  rr=(17+18*v)*k
  yy=y-920*(1-q*q*.33-q*.67)
  xx=x+57*(1-q)*k
  line(xx+7,yy-153*k,xx,yy-27*k,cc,5,.35)
  drop(xx,yy,rr,cc,7,.9,True)
 if 0<=age<.98:
  glow(x,y,182*k,cc,max(0,.52*(1-age*2)))
  ring(x,y,134*k,age/.68,WH,.29);splash(x,y,age/.73,k*.72*v,cc)
 if .02<=age<1.57:
  f=age/1.57;xx=x-(48+26*idx)*sin(f*pi*1.4)+15*k
  yy=y-33-295*k*f
  note(xx,yy,(.8+.91*v)*min(1.65,k)*(.83+.24*sin(pi*f)),cc,ck(f,.03,.96,.14),12*sin(f*6),idx%2==0)
def q1(t):
 z=t-45
 blueprint(z,True);rain(t,73,.4,.21)
 tag(1,'TIMING','时机',t)
 with frame(960,540,1+z*.026,-1.5*sin(z)):
  for j in range(3):
   disc(970,579,288+j*110,ICE,.16,2)
  clockface(445,589,198,t)
  for j in [0,1,2]:
   line(636+j*44,588,662+j*44,588,GOLD,4)
  ev=[(a,i,v) for a,i,v in EVENTS if 45<a<50]
  lit=sum(exp(-(t-a)*6) for a,i,v in ev if t>=a)
  with xf(1077,778+lit*18,1,9):
   tile(0,0,1.68,2,lit,False)
  for at,i,v in ev:rain_hit(t,at,1112,582,1.7,v,i,dur=1.08)
  floating(t,1542,576,.99,tilt=-12+sin(t*3)*6,look=-1,pose='baton' if z>2.5 else 'normal',mood='happy' if z>3.5 else 'normal')
def q3(t):
 z=t-55;blueprint(z)
 tag(3,'VELOCITY','力度',t)
 with frame(960,540,1.04+.01*cos(z*2.5)):
  for j,idx in enumerate([1,3]):
   cx=556+j*814
   disc(cx,548,298,INK,.74)
   disc(cx,548,298,ICE,.68,2.5);disc(cx,548,312,ICE,.29,1.5)
   events=[(a,i,v) for a,i,v in EVENTS if 55<a<64 and i==idx]
   lit=sum(exp(-(t-a)*4.1)*v for a,i,v in events if t>=a)
   tile(cx,733+lit*17,1.18,idx,lit)
   if z<3.3:
    f=sm(z,3.3,2.68)
    if f>.001:drop(cx,353+sin(z*4+j)*12,(74-j*45)*f,GOLD,0,.95,True)
   for a,i,v in events:rain_hit(t,a,cx,600,1.18*(1.27-.36*j),v,i,dur=.84)
   # meter bars 
   for f in range(8):
    bright=lit*7>f
    rect(cx+(-360 if j==0 else 294),748-51*f,58,29,GOLD if bright else ICE,1 if bright else .18,5)
  big=t<60.61
  floating(t,961,493,.82,tilt=8*sin(t*3),look=-1 if big else 1,pose='up' if lit>.55 or 59.24<t<60.10 else 'normal',mood='happy' if z>4.36 else 'normal')
def instrument(t,evts,storm=False):
 # pavilion music instrument. Origin of keys at y=667 with strike plane y=538.
 rect(225,702,1470,81,'8D4141',1,13)
 rect(211,713,1498,17,'D77849',1,5)
 rect(181,686,1558,32,'D99850',1,8)
 rect(152,671,1616,27,'FFCE73',1,7)
 for j in range(8):
  with xf(277+196*j,759,1):
   star(0,-4,13,GOLD,ratio=1.05)
   for side in [1,-1]:line(side*19,-4,side*78,-4,PEACH,2)
 for j in [-1,1]:
  x=960+706*j
  rect(x-45,782,90,355,'572740');rect(x-26,782,49,355,'B44843');rect(x-24,793,16,345,'EF8058')
  rect(x-98,778,196,21,'40243A',1,8);rect(x-72,796,144,24,'C0533D',1,9)
  line(x-44,834,x+44,834,GOLD,7)
  with xf(x+70*j,690,j,0,1):
   path([(0,0),(88,-141),(139,-51,195,-154,220,-171),(216,-65,175,9,85,12)],'296986')
   stroke([(63,-110),(114,-35,195,-154,220,-171),(216,-65,175,9,85,12)],'7FC3C0',7)
   disc(207,-173,22,GOLD)
   line(149,9,148,77,WH,3)
   with xf(149,73,1,17*sin(t*2.86)):
    path([(-38,67),(-19,49,-36,2,0,-2),(36,2,19,49,38,67)],'FFB958')
    oval(0,67,41,9,'A45D40')
    line(0,44,0,87,BROWN,4);disc(0,85,9,RED)
  # scarves below
 for i in range(5):
  x=960+268*(i-2);y=606
  lit=min(1,sum(exp(-6.4*(t-a))*v for a,ii,v in evts if ii==i and t>=a))
  tile(x,y+lit*27,1.18,i,lit)
  for a,ii,v in evts:
   if i==ii and -.94<=t-a<1.63:rain_hit(t,a,x,472,1.17 if not storm else .74,v,ii,WH if storm and ii%2 else GOLD,dur=.78 if not storm else .48)
def stage(t):
 storm=t>65
 if not storm: 
  atmosphere(t,0);skyShade=0
  rain(t,88,.58,.26)
 else:
  sky(t,0);hills(t);city(t,920,14)
  glow(955,378,679,'A881C3',.6)
  rain(t,218,1.3,.69)
  skyShade=sm(t,70.9,73.7)
 evts=[e for e in EVENTS if (70<e[0]<75 if storm else 50<e[0]<55)]
 z=t-(70.4 if storm else 50)
 shake=skyShade*sm(z,3.7,3.49)
 with frame(958+shake*28*sin(t*38),533+shake*22*sin(t*47),1+.14*skyShade+.025*sin(z*1.1),shake*1.8*sin(t*23)):
  instrument(t,evts,storm)
  xx=952+min(686,(z-2.84)*410) if not storm else 982
  if storm:
   with xf(955,234):
    for j in [0,1,2]:
     with xf((j-1)*692,0,.65):
      for i in range(18):
       disc(-480+59*i,-390+sin(i*7+t)*36,167,'0B1B32')
  if not storm:
   tag(2,'PITCH','音高',t)
   floating(t,max(416,xx),192,.65,tilt=8*sin(t*3),look=.73,pose='up',mood='happy' if z>2 else 'normal')
  else:floating(t,xx+sin(t*13)*60*shake,245+31*skyShade,.92,tilt=shake*15*cos(t*17),pose='surprise',mood='shock',wash=skyShade)
  if storm and z>1.54:
   R=random.Random(5)
   for j in range(57):
    x=R.uniform(267,1673);y=R.uniform(375,597);ft=(z*1.35+j*.392)%1
    star(x,y-434*ft,27*sm(z,1.54,2.83)*sin(pi*ft),R.choice([GOLD,WH,ICE,PEACH]),rot=z*189)


def screw(x,y,r=11):
 disc(x,y,r,'884446');disc(x,y-2,r*.92,'FEB367')
 line(x-r*.53,y+r*.32-2,x+.53*r,y-r*.32-2,'853448',.26*r)
def player(t):
 z=t-63.75
 sky(t,1);city(t,859,14,2);lights(t)
 rect(0,816,1920,264,vgrad(816,1078,'CA7548','954543','421F39'))
 for q in range(142,1913,184):line(q,887,q+127,887,'8D4A42',4,.58)
 glow(1441,466,420,GOLD,.37)
 with frame(962-5*z,549,1.08-.009*z):
  with xf(73,194):
   rect(90,577,216,88,'56283D',1,28);rect(1102,577,216,88,'56283D',1,28)
   # brass pipes above computer
   for j in range(3):
    u=1064+j*127
    rect(u-45,-101,81,165,'74333E',1,40)
    rect(u-37,-94,66,162,vgrad(-76,32,'683548','EB6956','FEBC66'),1,36)
    for yy in [-41,-27,-13]:line(u-24,yy,u+17,yy,WH,4,.63)
    rect(u-64,-14,117,44,'64404A',1,7);line(u-57,-12,u+44,-12,GOLD,6)
    glow(u,-21,93,'FB994E',.22+.35*sine(j*4+t*4))
   # case
   rect(0,19,1416,608,'5C2835',1,54);rect(0,-4,1415,604,vgrad(0,596,'E99B60','BB5940','773536'),1,51)
   rect(11,5,1392,578,'733844',1,45,5);rect(23,16,1368,552,'FBD485',1,44,2)
   for q in [49,1365]:
    for v in [41,545]:screw(q,v)
   rect(69,48,898,498,'2E223A',1,67)
   rect(76,47,886,480,'F0BA6A',1,65,7)
   rect(88,62,858,444,vgrad(38,510,'0F384F','12465C','143A4A','0B273F'),1,67)
   for i in range(76,504,7):line(142,i,905,i,BLACK,1.2,.22)
   for j in range(4):
    u=151+j*27;disc(u,117,7,WH if j==0 else ICE,.9 if j==0 else .33)
   word(854,126,'RAIN.PY',30,ICE,'lab',.83,'right',track=4);line(148,157,880,157,ICE,1,.65)
   for jj,txt in enumerate(['def on_hit(tile, drop):','    pitch = tile.note','    play(pitch, drop.size)']):
    tw=44;fr=clamp((z-(.26+1.13*jj))/1.03);tt=txt[:int(fr*len(txt))]
    word(131,254+84*jj,tt,tw,[WH,'80DCCA','FFD074'][jj],'lab',1,'left')
    if (0<fr<1 or jj==2 and fr>=1 and (t%.95<.54)):
     rect(137+font('lab',tw).measureText(tt),220+84*jj,11,42,GOLD,1,4)
   # VU gauge
   rect(1013,74,314,152,'6C3943',1,74)
   rect(1023,83,294,125,'FFE6B2',1,62)
   with xf(1168,201):
    for j in range(-9,10):
     with xf(0,0,1,j*6.7):
      line(0,-105,0,-82 if j%3==0 else -96,BROWN if j<6 else RED,2)
    with xf(0,0,1,27*sin(z*4)+34*sm(z,5.56,6.4)):
     line(0,0,0,-85,RED,6)
    disc(0,-4,14,BROWN)
   for i in range(11):rect(1026+i*27,256,12,82,'4F2837',1,6)
   gear(1070,444,71,13,t*35,GOLD)
   disc(1070,444,31,'533345')
   disc(1245,448,76,'582938');disc(1245,444,67,'FECE76')
   z0=sm(z,5.66,6.1)
   disc(1245,437+12*z0,54,vgrad(377,466,'FF9E65','F75A43','DF3437'))
   poly([(1234,414+12*z0),(1234,460+12*z0),(1271,437+12*z0)],WH)
   if z0>.05:burst(1245,444,(z-5.7)/.88,140,12,GOLD)
  # hero presses button
  h=sin(t*3)
  r0=sm(z,5.2,5.91)*sm(z,6.83,6.24)
  astra(t,1661+16*h-189*r0,477+h*22+61*r0,1.1,tilt=3*h-22*r0,look=-1,pose='normal',mood='squint' if r0>.75 else 'normal')
def popcorn(x,y,r,rot):
 with xf(x,y,r/38,rot):
  path([(-32,-3),(-49,-32,-20,-43,-7,-29),(5,-56,44,-38,31,-17),(59,-4,36,20,21,17),(20,48,-18,44,-23,22),(-52,31,-56,-3,-32,-3)],'B95A45',1,5)
  path([(-32,-3),(-49,-32,-20,-43,-7,-29),(5,-56,44,-38,31,-17),(59,-4,36,20,21,17),(20,48,-18,44,-23,22),(-52,31,-56,-3,-32,-3)],vgrad(-34,31,WH,'FFE8A1','F6AF59'))
  path([(-19,-4),(0,10,18,-16),(11,7,-6,18)],PEACH)
  oval(16,-26,10,6,SNOW,.8)
def pop(z):
 rect(-50,-50,2020,1180,vgrad(0,1030,'552C47','C65E52','FF9C5A','F7BB6E'))
 for i in range(25):
  with xf(963,519,1,360*i/25+z*5):poly([(0,0),(-86,-1421),(86,-1421)],GOLD,.12)
 glow(971,511,510,GOLD,.58)
 R=random.Random(7)
 for j in range(42):
  x=R.uniform(-90,2010);y=((R.uniform(0,1360)-z*(139+4*j)+49*z*z)%1352)-138
  if j%4==0:star(x,y,16,WH,.69,z*39)
  else:popcorn(x,y,R.uniform(10,39),40*j+z*122)
 # unwieldy bowl
 with frame(960,566,1.21-sm(z,0,1.56)*.28,.8*sin(z*3)):
  path([(282,737),(187,612,287,559,494,563),(1344,566),(1665,539,1774,660,1601,786)],K,1,22,False)
  oval(965,742,664,139,'712F43')
  oval(965,747,621,115,'CF684D')
  R=random.Random(755)
  for j in range(33):
   x=R.uniform(434,1482);y=R.uniform(559,789)+.00025*(x-921)**2
   popcorn(x,y,R.uniform(41,90),R.uniform(40,298))
  astra(75+z,944+17*sin(z*3),413+38*sin(z*3.8)*exp(-.73*z),1.62,tilt=8*cos(z*2.65)*exp(-.21*z),look=sin(z*4)*.67,pose='up' if z<1.2 else 'normal',mood='shock' if z<1.82 else 'shy',wash=.22)
  for j in range(19):
   x=R.uniform(451,1515);y=R.uniform(713,826)+22*cos(z*4-86*j)
   popcorn(x,y,R.uniform(27,71),R.uniform(40,298))
  q=path([(310,730),(564,822,1431,834,1628,730),(1537,1062,1289,1154,944,1152),(651,1184,394,1072,310,730)],vgrad(722,1110,'FF8751','D13F3C','922A3B'))
  with clip(q):
   for j in [-4,-3,-2,-1,0,1,2,3,4]:
    with xf(954+156*j,806,1,j*5):rect(-39,-43,78,411,WH,.76)
  stroke([(307,730),(559,822,1431,834,1628,730)],'973540',40)
  stroke([(301,724),(559,818,1431,826,1628,724)],'FFD38A',17)
  if z>1:
   # one last kernel lands on his head
   u=clamp((z-1)/.86)
   popcorn(1031-20*sin(u*pi),-89+u*u*314-49*abs(sin(max(z-1.86,0)*7))*exp(-max(z-1.86,0)*2),48,-18+360*u)
def pause(t):
 z=t-78.75;sky(t,0);starfield(t,183)
 glow(1077,423,650,'1C8BA7',.58);hills(t);city(t,1012,-184+38*z)
 rect(0,0,1920,1080,'06182B',.31)
 size=.88+.08*sm(z,2,5)
 for j in range(5):
  pts=[(-40+i*40,715+21*j+sin(t*.9+i*.2)*40) for i in range(51)]
  curve(pts,ICE,1.6,.19)
 if z<5.39:
  # space between phrases
  f=sm(z,1.8,3.21)
  floating(t,932-464*f,472+43*f,1.27,look=.58*f,tilt=5*cos(t*2),mood='shy' if z<1.48 else 'normal')
  if z>1.87:
   with xf(1228,507,1):
    word(0,-118,'“',165,GOLD,'latin',.79*f)
    for j,ch in enumerate('让它喘口气'):
     d=sm(z,2.39+.27*j,2.99+.28*j)
     word(-298+146*j,49+41*(1-d),ch,116,WH,'cj',d)
    with opacity(f):staple(0,166,1.89,GOLD)
  if z>5.39:rect(0,0,1920,1080,INK,.68*sm(z,4.91,5.39))
 if z>5.39:
  f=bend(z,5.39,6.02,.95)
  with xf(975,525,max(.0001,f),0):
   # metronome and escapement
   gear(-412,17,284,20,-z*22,GOLD,.24);gear(396,73,192,17,z*26,ICE,.19)
   steady=sm(z,6.56,8.15)
   aa=37*sin((t-87.5)*pi/.625)
   for j in range(5):
    xx=-560+j*280
    if j not in [0,4]:continue
    line(xx,-348,xx,249,ICE,2,.47)
    for i in range(4):
     ys=-447+((z*238+i*263)%811)
     drop(xx,ys,14,ICE if i%2 else GOLD,0,1.1,True)
   path([(-216,290),(-61,-340),(57,-340),(217,290)],vgrad(-315,305,'FAB965','E96243','872945'))
   path([(-162,230),(-39,-296),(35,-296),(158,230)],INK)
   for j in range(10):
    yy=-209+j*28
    line(-29-j*6,yy,29+j*6,yy,ICE,3,.72)
   with xf(0,148,1,aa):
    line(0,-511,0,31,'702D44',32)
    line(0,-511,0,31,'F8B75A',22)
    rect(-39,-399,78,67,GOLD,1,8);rect(-39,-397,78,13,WH,1,4)
    glow(0,-484,99,GOLD,.53);star(0,-507,34,WH)
   disc(0,148,69,'733648');disc(0,148,58,'F6B158');screw(0,148,31)
   rect(-242,267,484,57,'933746',1,12);rect(-242,268,484,15,GOLD,1,7)
   for j in range(6):
    d=t-(83.75+.625*j)
    if 0<d<.5:burst((-1)**j*541,-10,d/.5,111,9,GOLD)


def aurora(z):
 # transparent folds, layered sky
 sky(z,0);glow(960,510,667,'10678F',.47)
 for j in range(9):
  def curve0(i):return 417+62*sin(.76*z+i*.13+j*.122)+155*cos(.21*z-.073*i)+j*13
  pts=[(-50+i*30,curve0(i)) for i in range(70)]
  path(pts+[(2100,-155),(-120,-155)],vgrad(-18,617,('23828F',0),('239EA7',.024),('84FEBC',.095)))
  curve(pts,ICE,1.35,.11)
 starfield(z,168,813,17,.93,782)
def lantern(x,y,k,rot):
 with xf(x,y,k,rot):
  glow(0,2,163,PEACH,.48)
  rect(-33,-58,66,126,'8A344D',1,7)
  oval(0,0,58,55,vgrad(-52,56,'EF5050','FD7C47','FFA34D','C6413D'))
  for j in range(-3,4):stroke([(j*9,-48),(j*24,0,j*9,48)],'9D3643',2.4,.41)
  for j in [-1,1]:rect(-37,j*53-5,74,11,GOLD,1,5)
  glow(0,0,69,'FFF6A2',.71)
  line(0,55,0,79,RED,5);disc(0,81,9,GOLD)
  for x0 in [-1,0,1]:line(4*x0,91,6*x0,125,RED,4)
def pc(g):return 120+g
def paperbird(t,x,y,k,rot,flap=0):
 # origami swallow
 with xf(x,y,k,rot):
  d=sin(t*4.1+flap)
  poly([(-84,28),(-21,-12),(-114,-90+d*65),(32,-36),(87,-11),(130,-5),(47,21),(-137,52)],'8FC8DB')
  poly([(-59,22),(96,-9),(126,-2),(37,31),(-184,32)],WH)
  poly([(37,31),(126,-2),(87,-6)],'CE895A')
  poly([(-60,18),(-121,-103+106*d),(76,-3)],'FEF6D6')
  poly([(-60,18),(-35,-41+42*d),(76,-3)],'FABC70')
  line(-60,18,75,-3,SNOW,2)
def concert(t):
 z=t-87.5; evts=[e for e in EVENTS if 87.46<=e[0]<102.5]
 if z<5.02:
  aurora(z)
  disc(1480,214,93,'FFE696');glow(1480,214,256,'FFDE82',.23)
  hills(t);city(t,944,10*z)
  rain(t,127,.57,.32)
  k=1.48-.42*sm(z,0,4.91)
  with frame(946-349*sin(z*1.12),514,k,-3.4*sin(z*1.37)):
   instrument(t,evts)
   for at,i,v in evts:
    if at<t<at+.82:burst(960+(i-2)*268,468,(t-at)/.82,179,13,WH)
  return
 if z<10.02:
  q=z-5; vis=sm(q,0,4.98)
  aurora(z);hills(t)
  glow(417-49*q,246,234,'FFE891',.36)
  disc(417-49*q,246,106,'FFE5AA')
  for j in range(5):
   pts=[(x,417+128*cos(x*.004+q*1.43)+sin(x*.003-1.26*t)*62+j*27) for x in range(-60,1990,34)]
   curve(pts,WH,2,.4)
  city(t,770,-273+q*124,2)
  # Instrument translates to a melodic flight through the skyline
  for a,i,v in evts:
   a0=(t-a)
   if 0<=a0<2.33:
    x=1023-(a0*583)+27*(i-2)
    y=588-79*i-89*a0**2
    note(x,y,1.17,WH,ck(a0,0,2.37,.32),26*sin(a0*4),i%2==1)
    star(x+78,y-72,13,GOLD,ck(a0,0,2.22,.31),t*36)
  # speed stars
  for j in range(38):
   xx=(1438+j*76-824*q)%2040
   yy=542+128*sin(xx*.006+q*3.3+j*.28)+15*sin(j*1.19)+j*3
   star(xx,yy,4+12*sine(3*t+j),GOLD,.79,12*t)
  paperbird(t,521+198*vis,372+57*sin(3*t),.86,-18+5*cos(t*3),1.5)
  paperbird(t,1450+243*vis,334+87*cos(2*t),.62,-5+7*cos(t*3),.5)
  paperbird(t,227+465*vis,568+48*sin(2.64*t),.46,-8+6*cos(t*2),3.4)
  # floating village
  floating(t,864+316*vis,419+98*sin(2*t),1.16+.16*sin(2*t),tilt=11+8*cos(t*2),pose='up',mood='happy',look=1,wind=1.4)
  for j in range(6):lantern((546*j-633*q)%2330-195,1028-387*((q*.29+.638*j)%1),.82+.36*sin(t+j),14*sin(2*t+j))
  return
 q=z-10; f=sm(q,.02,4.81)
 aurora(z)
 # constellation burst finale
 xx=1213+156*sin(z*.35)
 glow(xx,246,432,'FFCCA8',.34);disc(xx,246,139,vgrad(119,391,'FDF0B9','F7C690'))
 for a,i,v in evts:
  u=t-a
  if 0<=u<=1.31 and a>=97.49:
   cx=289+282*i+131*sin(34*a);cy=175+217*sine(31*a)
   burst(cx,cy,u/1.31,211,19,[WH,ICE,GOLD,'FFB477',WH][i])
   glow(cx,cy,183,[WH,ICE,GOLD,'FFB477',WH][i],.36*sm(u,.96,.03))
 hills(t)
 city(t,909,108-35*q)
 for j in range(17):lantern((387*j+4*sin(t+j))%1995-30,981-912*((.092*q+.762*j)%1),.18+.28*sine(t+j),19*sin(2*q+j))
 with frame(960,648+71*f,.92-.21*f,0):
  instrument(t,evts)
  floating(t,922+126*sin(2.52*q),161,.94,tilt=11*sin(5*q),pose='baton',mood='happy')
  for j in range(5):
   base=960+(j-2)*268
   for a,i,v in evts:
    if a>97 and i==j:
     u=t-a
     if 0<=u<1.2:
      burst(base,458,u/1.15,135,16,WH)
 if q>4.28:
  with opacity(sm(q,4.28,5.00)):eaves(2.4,True)
def reprise(q):
 eaves(q+2.53,True)
 # last note
 ring(955,742,783,q/2.22,GOLD,.16)
 ring(955,742,983,q/3.29,WH,.17)
 splash(950,742,q/1.02,1.68)
 with xf(956,685-243*quad(q/1.46),1):
  comma(0,10*sin(q*3),35+82*sm(q,.2,1.55),q,14*sin(q*2))
 ellipse_shadow(956,751,367,69,.37+.14*sin(q*1.42),GOLD)
 if q>1.66:
  f=sm(q,1.67,3.33)
  x=2148-751*f
  floating(q,x,572,.89,tilt=-17+6*sin(q*2),look=-1,pose='wave' if q>4.1 else 'normal',mood='happy' if q>3.7 else 'normal')
  if q>3:
   for i in range(3):
    u=q-3.64-.23*i
    if u>0:
     note(715-105*i,591-132*sin(u/2)-151*u,.86+sin(u*6)*.17,WH,sm(u,0,.32),sin(u*2.1)*17,not i%2)
def end(z):
 t=z+115
 sky(t);starfield(t,194,17,y1=788);glow(545,540,457,'3AA6B4',.42)
 hills(t);city(t,963,86-12*z)
 # night postcard
 f=sm(z,.22,.78)
 if z>.13:
  with xf(1210,505+23*(1-f)):
   y=0
   for j,ch in enumerate('逗号后面'):
    d=sm(z,.12+.09*j,.78+.09*j)
    word(-273+j*182,22+(1-d)*29,ch,156,WH,'cj',d)
   word(0,151,'GPT-6.3 Astra · Max',67,GOLD,'latin',f,track=3)
   with opacity(f):
    line(-332,-205,-122,-205,GOLD,1,.71);line(122,-205,332,-205,GOLD,1,.71)
    note(-46,-176,.99,GOLD,.92,8,True);star(23,-198,12,GOLD);star(60,-211,7,GOLD)
 floating(t,476,493,1.26,tilt=-8+8*sin(t*2),pose='wave' if z<3.2 else 'normal',mood='happy' if z>2.49 else 'normal',look=.15)
 for j in range(11):
  k=(j*.142+z*.17)%1;rr=7+9*sine(j+z)
  star((j*172+sin(j*4-z)*55)%1990,942-k*902,rr,GOLD,ck(k,0,1,.22)*.61,35)

