import math, os, sys, subprocess, pathlib, wave, argparse, random
import numpy as np
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as X, ImageEnhance as E
from scipy.signal import butter, sosfilt
import colorsys
W,H=1440,810
SW,SH=790,445
S=48000; FPS=30; DUR=37.5
root=pathlib.Path(__file__).resolve().parent
fnt='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FNT={}
def font(n):
 if n not in FNT: FNT[n]=F.truetype(fnt,n,index=2)
 return FNT[n]
def mix(a,b,f): return a+(b-a)*f
def smooth(a,b,t):
 p=max(0.,min(1.,(t-a)/(b-a)));return p*p*(3-2*p)
def env(t,a,b,fade=.2):return smooth(a,a+fade,t)*(1-smooth(b-fade,b,t))
def foley(w,t,shape,gain,pan=0):
 i=round(t*S)
 if i>=len(w):return
 n=min(len(shape),len(w)-i)
 w[i:i+n,0]+=shape[:n]*gain*(1-pan)
 w[i:i+n,1]+=shape[:n]*gain*(1+pan)
def wav_out(path,dur):
 rng=np.random.default_rng(3395); n=round(dur*S); t=np.arange(n)/S
 hiss=sosfilt(butter(2,[160,2600],fs=S,btype="band",output='sos'),rng.normal(size=n))
 low=sosfilt(butter(2,[58,158],fs=S,btype="band",output='sos'),rng.normal(size=n))
 v=.014*hiss+.031*low+.004*np.sin(2*np.pi*81.18*t)+.0017*np.sin(2*np.pi*122*t+.14*np.sin(t*2))
 room=(.88+.095*np.sin(.40*t)+.036*np.sin(1.8*t))*v
 w=np.column_stack([room,room*.94+np.roll(hiss,28)*.0017])
 def ding():
  q=np.arange(round(.57*S))/S
  ramp=np.minimum(1,q*650)
  return ramp*(.8*np.sin(2*np.pi*742*q)*np.exp(-10*q) + .29*np.sin(2*np.pi*1116*q)*np.exp(-13*q)+.10*np.sin(2*np.pi*1691*q)*np.exp(-18*q))
 def click():
  q=np.arange(round(.14*S))/S
  snd=rng.normal(size=len(q))*.65
  return (sosfilt(butter(2,[530,6800],fs=S,btype='band',output='sos'),snd)*np.exp(-110*q)+.27*np.sin(2*np.pi*543*q)*np.exp(-69*q))*np.minimum(1,q*1600)
 def knock(pitch):
  q=np.arange(round(.33*S))/S; snd=rng.normal(size=len(q))
  clack=sosfilt(butter(2,[780,4750],fs=S,btype='band',output='sos'),snd)*np.exp(-180*q)
  return (clack*.54 + (np.sin(2*np.pi*pitch*q)*.80+np.sin(2*np.pi*pitch*1.752*q)*.31)*np.exp(-31*q))*np.minimum(1,q*900)
 def filtered(x):
  return sosfilt(butter(2,[480,1760],fs=S,btype='band',output='sos'),x)*.92
 def early(frame,shape,g=.36):
  foley(w,frame/FPS,filtered(shape),g,-.23);foley(w,frame/FPS+.037,filtered(shape),g*.14,.27)
 def late(frame,shape,g=.43,pan=-.06):
  foley(w,frame/FPS,shape,g,pan)
  foley(w,frame/FPS+.037,shape,g*.16,.20)
  foley(w,frame/FPS+.078,shape,g*.06,.1)
 b=ding();early(24,b,.35);late(114,b,.34,-.23)
 b=click();early(246,b,.63);late(336,b,.54,.1)
 for i,a in enumerate([600,608,619]):
  k=knock([214,202,190][i]);early(a,k,.74);late(a+90,k,.51,.27)
 for frame in [169,177,187,362,434,449,452,821]:
  foley(w,frame/FPS,click(),.10,.18)
 for tm in [1.6,2.9,12.7,18.7,26.2,29.1]:
  q=np.arange(.62*S)/S
  breath=sosfilt(butter(2,[230,1320],fs=S,btype='band',output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*q/q[-1])**2
  foley(w,tm,breath,.044,.02)
 # Restrained phone AGC simulation and fade out.
 w=np.tanh(w*1.22)*.86; w*=np.minimum(1,(dur-t)/.36)[:,None]
 with wave.open(str(path),'wb') as f:
  f.setnchannels(2);f.setsampwidth(2);f.setframerate(S);f.writeframes((w.clip(-1,1)*32767).astype('<i2').tobytes())
def matrix(dst,src):
 lhs=[];rhs=[]
 for (x,y),(u,v) in zip(dst,src):
  lhs.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
  rhs.extend([u,v])
 return np.linalg.solve(lhs,rhs)
def poly_tex():
 yy,xx=np.mgrid[0:SH,0:SW];q=xx/SW;r=yy/SH
 rain=np.sin((q*3.5+r*1.27)*7)
 halo=np.exp(-3.3*((q-.20)**2+(r-.95)**2))
 sky=np.exp(-4.6*((q-.73)**2+(r-.16)**2))
 k=np.random.default_rng(6).normal(0,.36,(SH,SW))
 bands=np.sin(yy/SH*490)*.47
 nums=np.stack([8+9*halo+2*sky,12+17*halo+8*sky,16+19*halo+14*sky],axis=-1)
 nums+= (k+bands+rain*1.4)[...,None]
 return I.fromarray(np.uint8(np.clip(nums,0,255))).convert('RGBA')
def fill_rect(d,b,r,f,outline=None,width=1):d.rounded_rectangle(b,r,fill=f,outline=outline,width=width)
def subtitle(frame,word,y=H-83,alpha=1,n=31):
 if not word or alpha<=0:return
 im=I.new('RGBA',(W,H)); dr=D.Draw(im)
 dr.text((W//2+1,y+2),word,font=font(n),anchor='mm',fill=(0,0,0,round(230*alpha)),stroke_width=3,stroke_fill=(0,0,0,round(144*alpha)))
 dr.text((W//2,y),word,font=font(n),anchor='mm',fill=(246,244,237,round(255*alpha)),stroke_width=1,stroke_fill=(38,37,40,round(130*alpha)))
 frame.alpha_composite(im)
def fakeplate():
 # Deterministic fallback if photo plate is not available: shaded desk with true glass inset and objects.
 im=I.new('RGB',(W,H),'#11151d'); dr=D.Draw(im)
 dr.polygon([(916,0),(1440,0),(1440,810),(1003,810)],fill='#26262f')
 dr.polygon([(1120,104),(1362,78),(1398,608),(1167,645)],fill='#2b2a32',outline='#1a1b20',width=9)
 dr.line([(1282,385),(1343,379)],fill='#6c6866',width=8)
 dr.polygon([(0,690),(923,590),(1440,676),(1440,810),(0,810)],fill='#222025')
 dr.polygon([(66,89),(949,130),(965,646),(44,635)],fill='#08090a',outline='#38383b',width=6)
 dr.polygon([(468,628),(568,628),(580,702),(499,710),(429,696)],fill='#1c2026')
 dr.polygon([(344,707),(651,690),(713,712),(359,740)],fill='#16181b',outline='#373434')
 dr.polygon([(125,743),(732,701),(858,775),(182,809)],fill='#101114',outline='#353738')
 for r in range(4):
  for c in range(16):
   a=175+c*34+r*7;b=744+r*14-c*2
   dr.rounded_rectangle((a,b,a+20,b+8),radius=1,fill='#282b32')
 dr.polygon([(845,699),(1041,692),(1085,765),(874,784)],fill='#343235',outline='#625e5f')
 dr.ellipse((956,615,1003,645),fill='#2e3137',outline='#514f4d')
 dr.line((958,630,970,700,999,696,1001,631),fill='#484748',width=2)
 dr.arc((969,684,1001,701),0,180,fill='#7b7772')
 dr.line((83,122,915,161),fill='#1f2224',width=1)
 return im,[(82,117),(917,155),(931,612),(80,612)]
def hand():
 # Optical contact texture: broad irregular palm, fragmented finger pads, fine grease ridges.
 rng=np.random.default_rng(195)
 yy,xx=np.mgrid[0:SH,0:SW].astype(float)
 def oval(cx,cy,rx,ry,deg=0):
  a=math.radians(deg);dx=xx-cx;dy=yy-cy
  u=dx*math.cos(a)+dy*math.sin(a);v=-dx*math.sin(a)+dy*math.cos(a)
  return np.exp(-2.15*((u/rx)**2+(v/ry)**2))
 m=oval(553,262,37,48,-12)*.58 + oval(570,267,22,32,18)*.40 + oval(534,277,23,36,-23)*.43
 fingers=[(501,241,9,16,-43),(516,180,8,15,-27),(541,159,9,16,-14),(565,162,8,15,5),(590,180,7,13,15)]
 for i,(cx,cy,rx,ry,deg) in enumerate(fingers):
  m+=oval(cx,cy,rx,ry,deg)*(.94-.045*i)
  m+=oval(cx+(7 if i<2 else -2),cy+24,rx*.82,ry*.84,deg)*.34
  m+=oval(mix(cx,551,.23),cy+42,rx*.86,ry,deg)*.20
 wrinkle=np.exp(-((yy-241+.16*(xx-548))/1.2)**2)*np.exp(-((xx-549)/34)**2)+.52*np.exp(-((yy-270-.4*(xx-546))/1.87)**2)*np.exp(-((xx-546)/29)**2)
 coarse=(.70+.12*np.sin(.14*xx+.106*yy)+.07*np.sin(.43*xx-.16*yy+np.sin(.08*yy)))
 fine=.82+.13*np.sin(1.5*yy+.062*(xx-551)**2)+.05*rng.normal(0,.8,(SH,SW))
 m=m*np.clip(coarse*fine-0.56*wrinkle,.05,1)
 hm=I.fromarray(np.uint8(np.clip(m*214,0,220))).rotate(-12,center=(550,235),resample=I.Resampling.BICUBIC)
 return hm.filter(X.GaussianBlur(1.15))
def ui(frame,t):
 if t>=27.10:
  v=round(8+5*smooth(27.2,32,t));win=I.new('RGBA',(SW,SH),(v,v+2,v+4,255))
  age=smooth(27.75,30.0,t);im=I.new('RGBA',(SW,SH),(105,107,109,0));im.putalpha(handmark.point(lambda a:round(a*age*.94)));win.alpha_composite(im)
  return win
 w=back.copy(); d=D.Draw(w)
 # Invented local desktop; no real brand imitation and no full-film HUD.
 for r,name in enumerate(['存档','声音']):
  x=28;y=34+r*59
  if r==0:
   fill_rect(d,(x,y+3,x+27,y+24),3,(94,128,168,255))
   fill_rect(d,(x+1,y,x+13,y+5),2,(110,149,192,255))
  else:
   d.ellipse((x,y,x+24,y+24),fill=(85,119,134))
   d.line([(x+7,y+15),(x+13,y+10),(x+13,y+17),(x+8,y+20)],fill=(205,229,231),width=2)
  d.text((x-3,y+25),name,font=font(12),fill=(188,203,223,255))
 d.rectangle((0,SH-26,SW,SH),fill=(7,11,18,255))
 d.rounded_rectangle((11,SH-19,22,SH-8),2,outline=(115,151,171))
 d.text((SW-54,SH-21),'01:13',font=font(13),fill=(156,166,182))
 if t>=3.80 and t<7.4:
  o=smooth(3.8,4.0,t);dy=round(8*(1-o));x=SW-270;y=SH-101+dy
  d.rounded_rectangle((x,y,x+247,y+59),7,fill=(36,47,58,255),outline=(91,115,126))
  d.ellipse((x+12,y+12,x+31,y+31),fill=(110,182,199))
  d.text((x+40,y+9),'通知中心',font=font(16),fill=(226,237,244))
  d.text((x+40,y+32),'新通知 · 01:13',font=font(12),fill=(169,191,207))
 if 11.2<=t<27.1:
  op=smooth(11.2,11.65,t);x=round(160+18*(1-op));y=99+round(12*(1-op));fx=x+463;fy=y+223
  d.rounded_rectangle((x+3,y+5,fx+3,fy+5),8,fill=(11,15,22,255))
  d.rounded_rectangle((x,y,fx,fy),8,fill=(25,34,43,255),outline=(88,112,119),width=1)
  d.rounded_rectangle((x+1,y+1,fx-1,y+33),7,fill=(40,48,58))
  d.text((x+13,y+5),'声音测试',font=font(16),fill=(214,226,235))
  d.text((fx-30,y+6),'×',font=font(15),fill=(155,161,170))
  d.text((x+19,y+58),'系统播放',font=font(15),fill=(190,205,213))
  d.text((x+21,y+140),'输入电平',font=font(15),fill=(190,205,213))
  mute=t>=16.60
  d.rounded_rectangle((fx-82,y+52,fx-25,y+77),12,fill=(60,75,87) if mute else (54,107,122))
  d.ellipse((fx-77 if mute else fx-50,y+56,fx-60 if mute else fx-33,y+73),fill=(161,173,183) if mute else (185,224,230))
  d.text((fx-133,y+87),'已静音' if mute else '扬声器',font=font(12),fill=(134,155,171))
  for i in range(26):
   perf=(smooth(11.2,11.22,t)-smooth(11.27,11.61,t))*17
   for event in [20,20+8/30,20+19/30,23,23+8/30,23+19/30]:
    if t>=event:perf=max(perf,math.exp(-10*(t-event))*20)
   col=(79,167,151) if i<perf else (53,64,74)
   d.rounded_rectangle((x+22+i*15,y+173,x+32+i*15,y+190),2,fill=col)
 # Cursor trails natural handheld timing and stops while camera continues.
 if t<27.1:
  if t<8.0:cx,cy=352,241
  elif t<12.72:cx,cy=round(341+28*smooth(10.82,11.16,t)),244
  elif t<17.2:cx,cy=round(mix(369,574,smooth(15.2,16.3,t))),round(mix(244,161,smooth(15.2,16.3,t)))
  else:cx,cy=574,161
  pts=[(cx,cy),(cx,cy+16),(cx+4,cy+12),(cx+7,cy+18),(cx+10,cy+16),(cx+7,cy+10),(cx+13,cy+10)]
  d.polygon(pts,fill=(216,222,230),outline=(15,20,26))
 return w
def expose(im,t):
 flick=.987+.013*math.sin(9.67*t)+.009*math.sin(21*t+.2)
 after=smooth(27.1,27.62,t)-.58*smooth(27.62,29.3,t)
 lut=[min(255,round((n* (flick-.12*after)+4*smooth(27.3,29.6,t)))) for n in range(256)]
 return im.point(lut*4)
def camera(frame,t):
 z=1.035+.029*smooth(10.7,14,t)+.058*smooth(20.7,23.8,t)-.049*smooth(26.6,34.6,t)
 x=3.8*math.sin(2.1*t)+1.02*math.sin(8.43*t)+.61*math.sin(15*t)+10*smooth(13.1,18,t)-24*smooth(24.4,31.0,t)
 y=3.8*math.sin(1.9*t+1)+1.14*math.sin(6.54*t)+.82*math.sin(13.76*t)+8*smooth(19.7,23.1,t)-7*smooth(26.8,31.4,t)
 theta=(.25*math.sin(.97*t)+.11*math.sin(4.6*t)+.37*smooth(21.1,23.3,t)-.47*smooth(29.1,33.7,t))*math.pi/180
 # Reacquire and continue tracking for the next reaction.
 for a in [3.8,23,23+8/30,23+19/30]:
  if t>=a and t<a+.43:
   u=(t-a);y+=5.4*math.exp(-u*13)*math.sin(u*46);x+=1.7*math.exp(-u*10)*math.sin(u*39)
 c=math.cos(theta)/z; s=math.sin(theta)/z
 out=frame.transform((W,H),I.Transform.AFFINE,(c,-s,W/2+x-c*W/2+s*H/2,s,c,H/2+y-s*W/2-c*H/2),I.Resampling.BILINEAR)
 blur=.16+.30*(smooth(22.9,23.25,t)-smooth(23.25,24.0,t))+.65*(smooth(27.35,27.9,t)-smooth(28.0,29.4,t))
 return out.filter(X.GaussianBlur(blur)) if blur>.30 else out
def title_card(t):
 im=I.new('RGBA',(W,H),(12,13,16,255));d=D.Draw(im)
 a=smooth(34.4,35.0,t)
 d.text((W//2,H//2-21),'我电脑里的声音，比现实早了三秒',font=font(47),anchor='mm',fill=(round(12+221*a),round(13+220*a),round(16+212*a),255))
 d.text((W//2,H//2+63),'原创虚构短片  /  画面与声音均为合成',font=font(20),anchor='mm',fill=(round(12+123*a),round(13+126*a),round(16+126*a),255))
 return im
def shot(f):
 t=f/FPS
 if t>=34.4:return title_card(t)
 im=plate.copy()
 w=ui(f,t); bg=w.transform((W,H),I.Transform.PERSPECTIVE,coef,I.Resampling.BILINEAR)
 if t<27.1:
  bg.putalpha(mask)
 else:
  # Same glass surface persists even when its emissive layer falls to black.
  bg.putalpha(mask)
 im.alpha_composite(bg)
 # A faint authentic sheet of glass reflection remains independently over the projected pixels.
 im.alpha_composite(reflect)
 im=expose(im,t);im=camera(im,t)
 if 1.28<=t<=3.80:subtitle(im,'通知声响了。可屏幕上什么都没有。',alpha=env(t,1.28,3.80,.16))
 if 5.14<=t<=7.70:subtitle(im,'过了三秒，通知才弹出来。',alpha=env(t,5.14,7.70,.17))
 if 9.00<=t<=11.20:subtitle(im,'这次，我还没点。',alpha=env(t,9.00,11.20,.13))
 if 16.68<=t<=19.10:subtitle(im,'我把扬声器静音了。',alpha=env(t,16.68,19.10,.16))
 if 21.25<=t<=22.90:subtitle(im,'又是三秒。',alpha=env(t,21.25,22.90,.15))
 if 30.55<=t<=33.60:subtitle(im,'我没碰过屏幕。',alpha=env(t,30.55,33.60,.29))
 return im
def setup(p,args):
 global plate,back,coef,mask,handmark,reflect
 if p and pathlib.Path(p).exists():
  p=I.open(p).convert('RGB');p=p.resize((W,H),I.Resampling.LANCZOS)
  dst=[tuple(map(float,a.split(','))) for a in args.split(':')]
  plate=p
 else:plate,dst=fakeplate()
 plate=plate.convert('RGBA')
 coef=matrix(dst,[(0,0),(SW-1,0),(SW-1,SH-1),(0,SH-1)])
 mask=I.new('L',(W,H)); D.Draw(mask).polygon(dst,fill=243);mask=mask.filter(X.GaussianBlur(.48))
 back=poly_tex(); handmark=hand()
 Y,Q=np.mgrid[0:SH,0:SW]; diag=np.exp(-((Q-Y*.62-18)/91)**2)*np.exp(-((Y-250)/162)**2);diag2=np.exp(-((Q+Y*.83-784)/147)**2)*np.exp(-((Y-159)/151)**2)
 rp=I.new('RGBA',(SW,SH),(110,127,145,0));rp.putalpha(I.fromarray(np.uint8(diag*10+diag2*6)))
 reflect=rp.transform((W,H),I.Transform.PERSPECTIVE,coef,I.Resampling.BILINEAR)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--plate');ap.add_argument('--corners',default='82,117:917,155:931,612:80,612')
 ap.add_argument('--duration',type=float,default=DUR);ap.add_argument('--out',default='short.mp4');ap.add_argument('--start-frame',type=int,default=0);ap.add_argument('--frames',action='store_true');a=ap.parse_args()
 setup(a.plate,a.corners)
 if a.frames:
  for f in [12,65,114,336,500,600,690,819,860,930,1020,1050]:
   shot(f).convert('RGB').save(root/f'f{f}.jpg',quality=90)
  sys.exit()
 wp=root/(pathlib.Path(a.out).stem+'.wav');wav_out(wp,a.duration)
 cmd=['ffmpeg','-y','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(wp),'-vf','scale=1920:1080:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(root/a.out)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for f in range(round(a.duration*FPS)):
  p.stdin.write(shot(f+a.start_frame).convert('RGB').tobytes())
  if f%150==0: print(f,flush=True)
 p.stdin.close(); sys.exit(p.wait())
