#!/usr/bin/env python3
"""Original procedural short. Drawn from scratch; no external assets, footage, or sound."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import math, os, sys, subprocess, wave
from pathlib import Path
D=Path(__file__).resolve().parent
W,H=1120,630
FW,FH=1280,720
FPS=30
LENGTH=29
TAU=math.tau
SANS='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONTS={}
res=Image.Resampling.BICUBIC
def ft(sz,b=False,m=False):
    k=(sz,b,m)
    if k not in FONTS: FONTS[k]=ImageFont.truetype(MONO if m else BOLD if b else SANS,sz,index=0 if m else 2)
    return FONTS[k]
def tx(d,p,s,col=(214,228,227),sz=18,b=False,m=False,a='la'):
    d.text(p,s,fill=col,font=ft(sz,b,m),anchor=a)
def rnd(d,p,rad,fill,outline=None,width=1):
    d.rounded_rectangle(p,radius=rad,fill=fill,outline=outline,width=width)
def clip(x):return max(0.,min(x,1.))
def smooth(x):
    x=clip(x);return x*x*(3-2*x)
def lerp(a,b,x):return a+(b-a)*x
def ease(a,b,t0,t1,t):return lerp(a,b,smooth((t-t0)/(t1-t0)))
def fade(im,v):
    return Image.blend(Image.new('RGB',im.size),im,clip(v))
def xycurve(t,pts):
    for (a,x,y),(b,u,v) in zip(pts,pts[1:]):
        if t<b: return ease(x,u,a,b,t),ease(y,v,a,b,t)
    return pts[-1][1:]
rng=np.random.default_rng(314)
Y,X=np.mgrid[0:H,0:W]
rngnoise=rng.normal(0,0.54,(H,W))
smoothx=X/W;smoothy=Y/H
aur=np.exp(-(((smoothx-.76)*2.2)**2+((smoothy-.58)*3)**2))
arc=np.exp(-((smoothy-(.77-.32*np.sin(smoothx*3.9)))**2)/.0018)
rows=np.where(Y%3==0,-1.26,0)
walls=[]
for i in range(3):
    a=[12,21,29][i]+[8,25,26][i]*aur+[7,21,17][i]*arc+rows+rngnoise
    walls.append(a)
WALL=Image.fromarray(np.stack(walls,axis=2).clip(0,255).astype('uint8'))
wd=ImageDraw.Draw(WALL)
for i in range(7):
    y=164+i*13
    wd.arc((340+i*22,y,1250-i*14,604+i*9),203,353,fill=(24+i,52+i,56+i),width=1)
for _ in range(110):
    x=int(rng.integers(315,1110)); y=int(rng.integers(110,610))
    if rng.random()>.42:
        k=int(rng.integers(14,34));wd.point((x,y),fill=(k,k+10,k+17))
wd.ellipse((817,419,917,519),outline=(38,75,73),width=1)
wd.ellipse((827,429,907,509),outline=(42,87,81),width=1)
wd.line((863,458,872,468,882,455),fill=(86,111,102),width=2)
wd.text((867,539),'   NIGHT FERRY  /  04',font=ft(14,m=True),fill=(142,164,155),anchor='ma')
YF,XF=np.mgrid[0:FH,0:FW]
RX=(XF-FW*.51)/FW
RY=(YF-FH*.43)/FH
xx=XF/FW
yy=YF/FH
bg_r=3+8*np.exp(-(RX**2+RY**2)*9)+3*yy
bg_g=5+12*np.exp(-(RX**2+RY**2)*9)+3*yy
bg_b=7+16*np.exp(-(RX**2+RY**2)*9)+3*yy
stagebase=Image.fromarray(np.stack([bg_r,bg_g,bg_b],axis=-1).astype(np.uint8))
st=ImageDraw.Draw(stagebase)
st.rectangle((0,685,1280,719),fill=(9,12,15))
st.line((0,687,1280,688),fill=(14,17,19),width=2)
st.ellipse((419,668,914,797),fill=(7,10,13))
stagebase=stagebase.filter(ImageFilter.GaussianBlur(2))
VIG=(1-.32*np.clip(((XF-FW*.53)/(FW*.67))**2+((YF-FH*.43)/(FH*.79))**2,0,.95)).astype(np.float32)
NOISE=(rng.random((11,FH,FW))*3.-1.5).astype(np.float32)
SCAN=np.float32(np.where(YF%3==0,.974,1.))
def paper(d,x,y,sz=1.0,col=(170,233,218),kind='movie'):
    z=sz
    pts=[(x,y),(x+19*z,y),(x+29*z,y+10*z),(x+29*z,y+36*z),(x,y+36*z)]
    d.polygon(pts,fill=(31,67,69))
    d.line(pts+[pts[0]],fill=col,width=max(1,int(1.4*z)))
    d.line([(x+19*z,y),(x+19*z,y+10*z),(x+29*z,y+10*z)],fill=col,width=1)
    d.polygon([(x+11*z,y+16*z),(x+20*z,y+22*z),(x+11*z,y+28*z)],fill=col)
def arrow(d,x,y,s=1,ghost=False):
    col=(176,244,223) if ghost else (244,250,244)
    p=[(x,y),(x+1*s,y+25*s),(x+7*s,y+18*s),(x+12*s,y+28*s),(x+17*s,y+25*s),(x+12*s,y+15*s),(x+22*s,y+15*s)]
    d.polygon(p,fill=(1,7,10),outline=(1,7,10),width=max(2,int(4*s)))
    d.polygon(p,fill=col,outline=col)
def dot(d,p,r=4,col=(235,81,65)):
    x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=col)
def header(im,date,time,record=False,rt=0,playback=False):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,47),fill=(13,22,28))
    d.line((0,47,W,47),fill=(43,66,69))
    d.polygon([(23,27),(32,16),(42,27),(40,32),(24,32)],outline=(134,183,168),fill=(38,77,73))
    tx(d,(56,24),'暮色桌面',(182,205,197),18,b=True,a='lm')
    tx(d,(164,24),'NIGHT FERRY',(121,151,146),13,m=True,a='lm')
    d.line((294,13,294,34),fill=(45,73,73))
    tx(d,(318,24),'离线',(119,159,151),14,a='lm')
    tx(d,(962,24),date,(171,201,191),19,a='rm')
    tx(d,(1090,24),time,(248,251,242),30,b=True,m=True,a='rm')
    if record:
        col=(244,95,76) if int(rt*1.7)%2==0 else (198,70,58)
        rnd(d,(622,10,807,37),12,(52,27,29),(122,67,66))
        dot(d,(642,24),5,col)
        tx(d,(659,24),'录制中',(248,175,162),16,b=True,a='lm')
        tx(d,(790,25),f"00:{max(0,int(rt)):02d}",(248,181,166),16,m=True,a='rm')
def desk(t,live=False,virtual=False):
    im=WALL.copy()
    d=ImageDraw.Draw(im)
    date='12月5日' if virtual else '12月4日'
    inner_change=virtual and t>8.35
    header(im,date,'03:15' if inner_change else '03:14',False)
    d=ImageDraw.Draw(im)
    rnd(d,(26,68,362,600),12,(15,26,34),(45,75,77))
    tx(d,(48,88),'文件',(221,237,229),30,True)
    tx(d,(48,143),'桌面  /  本机',(139,177,166),17)
    d.line((46,188,340,188),fill=(45,74,74))
    tx(d,(52,211),'名称',(123,163,150),15)
    tx(d,(328,211),'项目',(123,163,150),15,a='ra')
    if virtual or t>=3.75:
        c=1 if virtual else smooth((t-3.75)/.35)
        selected=virtual or t>=6.42
        if selected:
            rnd(d,(43,242,344,351),9,(25,52,55),(65,127,114))
        else: rnd(d,(43,242,344,351),9,(19,36,42),(41,75,76))
        title='现在_03-14.mp4' if live and t>=22.96 else '明天_03-15.mp4'
        paper(d,62,267,1.15)
        tx(d,(107,275),title,(185,225,210) if c<1 else (239,248,237),23,b=True)
        tx(d,(109,316),'正在写入…' if live and t>=22.96 else '视频  ·  00:29',(143,195,177),15)
        d.line((52,371,337,371),fill=(42,67,68))
        tx(d,(53,390),'创建日期',(129,168,155),16)
        tx(d,(53,420),'12月4日 03:14' if live and t>=22.96 else '12月5日 03:15',(218,127,110) if live and t>=22.96 else (188,220,201),23,b=True)
    else:
        tx(d,(53,270),'此处没有新文件',(105,146,135),19)
    tx(d,(53,570),'1 个项目' if virtual or t>=3.75 else '0 个项目',(133,169,158),14)
    return im
livepts=[(0,791,460),(3.90,791,460),(4.70,713,407),(5.85,305,295),(6.40,225,290),(7.56,221,287),(9.75,621,548),(10.35,620,548),(12.4,810,477),(15.8,805,476),(19.0,809,474),(19.9,971,118),(20.2,971,118),(21.8,963,254),(26,963,254)]
recpts=[(0,701,460),(2.15,701,460),(2.51,555,395),(4.0,305,295),(4.63,225,290),(5.65,221,287),(8.05,621,548),(8.65,620,548),(10.6,810,477),(13.6,806,474),(15.05,968,113),(16.2,968,113)]
def inside(q,level=0):
    inner=desk(q,virtual=True)
    if q>=5.65 and level<1:
        back=inner.copy()
        nested=inside(min(6,q-5.65+.75),level+1)
        d=ImageDraw.Draw(back)
        rnd(d,(165,89,961,554),9,(24,41,47),(92,127,124),1)
        d.rectangle((175,119,950,524),fill=(5,12,17))
        back.paste(nested.resize((745,419),Image.Resampling.BILINEAR),(190,110))
        d=ImageDraw.Draw(back);rnd(d,(176,94,950,124),6,(20,33,38))
        tx(d,(191,108),'预览  ·  明天_03-15.mp4',(181,205,191),21,b=True,a='lm')
        inner=back
    d=ImageDraw.Draw(inner)
    p=xycurve(q,recpts);arrow(d,*p,1.3,ghost=True)
    return inner
def desktop(t):
    im=desk(t,live=True)
    d=ImageDraw.Draw(im)
    active=7.58<=t<20.29
    if active:
        ww,hh=908,530
        drop=Image.new('RGBA',(W,H))
        dd=ImageDraw.Draw(drop);rnd(dd,(94,68,1024,620),16,(0,0,0,210))
        im=Image.alpha_composite(im.convert('RGBA'),drop.filter(ImageFilter.GaussianBlur(13))).convert('RGB')
        d=ImageDraw.Draw(im)
        rnd(d,(99,86,1005,615),12,(16,25,32),(115,168,151),2)
        rnd(d,(101,88,1003,139),9,(28,46,50))
        d.rectangle((102,125,1002,139),fill=(28,46,50))
        tx(d,(124,114),'预览',(238,249,240),22,b=True,a='lm')
        tx(d,(214,114),'明天_03-15.mp4',(174,212,192),20,b=True,a='lm')
        tx(d,(972,115),'×',(200,224,216),28,a='mm')
        d.rectangle((114,149,990,563),fill=(6,11,15))
        video=inside(max(0.,t-7.73))
        video=video.resize((734,413),Image.Resampling.LANCZOS)
        im.paste(video,(186,150))
        d=ImageDraw.Draw(im)
        d.rectangle((114,558,989,600),fill=(16,28,34))
        d.line((142,578,954,578),fill=(52,79,78),width=3)
        pos=142+int(812*clip((t-7.73)/29))
        d.line((142,578,pos,578),fill=(109,202,176),width=3)
        dot(d,(pos,578),4,(155,228,202))
        tx(d,(128,594),f"00:{max(0,int(t-7.73)):02d} / 00:29",(150,189,173),12,m=True)
        tx(d,(980,594),'本地录屏',(148,181,168),13,a='ra')
        if t>18.6:
            # One dropped stripe, then normal; quiet break before the transfer.
            if t<18.81:
                band=int(163+(t-18.6)*1300);band=min(band,545)
                patch=im.crop((187,band,900,band+3));im.paste(patch,(196,band))
    if 20.48<=t<26.05: header(im,'12月4日','03:14',True,t-20.48)
    d=ImageDraw.Draw(im)
    x,y=xycurve(t,livepts)
    if 6.42<=t<6.69 or 7.48<=t<7.58 or 20.13<=t<20.28:
        d.ellipse((x-13,y-13,x+13,y+13),outline=(97,152,136),width=2)
    arrow(d,x,y,1.12)
    if 3.75<=t<4.05:
        d.line((45,243,343,243),fill=(103,185,172),width=2)
    return im
def frame(t,n):
    if t>=25.70:
        base=Image.new('RGB',(FW,FH),(4,7,9))
        d=ImageDraw.Draw(base)
        if t>26.12:
            f=smooth((t-26.12)/.55)
            f*=1-.7*smooth((t-28.7)/.30)
            tx(d,(640,290),'凌晨 3:14',(int(232*f),int(243*f),int(236*f)),51,b=True,a='ma')
            tx(d,(640,369),'我电脑里多了一段明天的录屏',(int(168*f),int(203*f),int(191*f)),27,a='ma')
            d.line((614,431,666,431),fill=(56,93,87))
            tx(d,(640,474),'虚构短片  /  程序绘制',(int(117*f),int(155*f),int(142*f)),17,a='ma')
        return base
    screen=desktop(t)
    if t<1.2: screen=fade(screen,smooth((t-.04)/.85))
    if 7.57<=t<7.72: screen=fade(screen,.80+.20*smooth((t-7.57)/.15))
    if 20.29<=t<20.58: screen=fade(screen,.92+.08*smooth((t-20.29)/.29))
    # Scene rather than a screen capture: bezel, angled handheld framing, faint reflection.
    matte=Image.new('RGB',(W+26,H+36),(8,12,17))
    d=ImageDraw.Draw(matte)
    rnd(d,(0,1,W+24,H+34),9,(15,20,25),(36,48,52),2)
    rnd(d,(5,6,W+19,H+26),4,(4,8,11),(22,32,34))
    matte.paste(screen,(13,13));d=ImageDraw.Draw(matte)
    d.line((12,12,W+13,12),fill=(61,76,82),width=1)
    d.line((W+14,12,W+14,H+13),fill=(18,28,35),width=1)
    d.line((W/2-20,H+25,W/2+20,H+25),fill=(42,59,63),width=1)
    dot(d,(W+3,H+24),2,(69,151,120))
    push=smooth((t-8.8)/8)-.47*smooth((t-20.4)/2.4)
    factor=1.004+.039*push+.004*math.sin(TAU*.21*t)
    matte=matte.resize((round(matte.width*factor),round(matte.height*factor)),res)
    ang=-.38+.28*math.sin(t*1.38)+.09*math.sin(t*6.1)
    matte=matte.rotate(ang,expand=True,resample=res,fillcolor=(9,14,18))
    mz=.6+.4*math.sin(t*.56)
    dx=round((FW-matte.width)/2+5.8*math.sin(t*1.86)+2*math.sin(t*4.6)-6*push)
    dy=round((FH-matte.height)/2+6.3*math.sin(t*1.19)+2*math.sin(t*4.03)-2*mz)
    base=stagebase.copy()
    base.paste(matte,(dx,dy))
    # Lens finds its focus at start / when the two clocks diverge.
    b=.17+1.75*math.exp(-((t-.36)/.35)**2)+.74*math.exp(-((t-8.08)/.23)**2)+.50*math.exp(-((t-20.35)/.22)**2)
    if b>.2: base=base.filter(ImageFilter.GaussianBlur(b))
    if 15.3<t<25.7:
        r,g,bl=base.split()
        r=r.transform(base.size,Image.Transform.AFFINE,(1,0,-.7,0,1,0),resample=res)
        bl=bl.transform(base.size,Image.Transform.AFFINE,(1,0,.58,0,1,0),resample=res)
        base=Image.merge('RGB',(r,g,bl))
    if t<.25: base=fade(base,min(1,t*4.5))
    arr=np.asarray(base).astype(np.float32)
    # Mild real-world monitor bias: scanning, vignette, slow rolling exposure, not glitch spam.
    bands=1.0-.026*np.exp(-((YF-(t*45+87)%FH)/23)**2)
    mul=VIG*SCAN*bands*(.987+.012*math.sin(t*4.1))
    arr=arr*mul[:,:,None]+NOISE[n%len(NOISE),:,:,None]
    return Image.fromarray(np.uint8(np.clip(arr,0,255)))
def audio(path):
    sr=48000
    t=np.arange(LENGTH*sr)/sr
    gen=np.random.default_rng(154)
    white=gen.normal(0,1,len(t))
    filt=np.repeat(gen.normal(0,.17,len(t)//120+1),120)[:len(t)]
    hum=.024*np.sin(TAU*56*t+.15*np.sin(TAU*.29*t))+.009*np.sin(TAU*112*t)
    fan=.006*white+.021*filt+.011*np.sin(TAU*79*t+.07*np.sin(TAU*.32*t))
    signal=(hum+fan)*(0.78+.22*np.sin(TAU*.11*t))
    signal*=np.clip(t/.5,0,1)*np.clip((25.68-t)/.15,0,1)
    def hit(start,dur,amp,freq,typ='click'):
        n=int(dur*sr); i=int(start*sr);u=np.arange(n)/sr
        env=(1-np.exp(-u*1800))*np.exp(-u/((dur*.27) if typ=='click' else dur*.49))
        body=.47*gen.normal(0,1,n)+np.sin(TAU*freq*u)+.34*np.sin(TAU*freq*2.37*u)
        signal[i:i+n]+=body*env*amp
    for a,amp,r in [(3.76,.025,320),(6.43,.080,242),(7.48,.094,690),(7.59,.085,770),(10.63,.018,578),(13.37,.018,419),(18.68,.05,290),(20.19,.086,625),(20.54,.028,756),(22.96,.042,150),(25.62,.066,125)]:
        hit(a,.075 if a<25 else .066,amp,r)
    hit(15.5,2.2,.011,104.3,'room')
    u=np.maximum(t-17.5,0)
    swell=(1-np.exp(-u*.36))*np.clip((25.65-t)/.4,0,1)
    signal+=swell*(.017*np.sin(TAU*(42*u+.12*u*u))+.009*np.sin(TAU*(62*u+.08*u*u)))
    L=signal;R=np.roll(signal,52)*.92+.002*np.sin(TAU*96*t)*swell
    a=(np.clip(np.stack([L,R],axis=1),-.98,.98)*32767).astype('<i2')
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes(a.tobytes())
def main():
    sel=sys.argv[1] if len(sys.argv)>1 else 'render'
    if sel=='stills':
        for t in [2.4,5.5,11.2,16.6,21.7,24.0,27.1]:
            frame(t,round(t*FPS)).save(D/f'check-{t:.1f}.jpg',quality=92)
        return
    aud=D/'original-mix.wav';audio(aud)
    output=D/'凌晨3点14，我电脑里多了一段明天的录屏.mp4'
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','warning','-filter_threads','2','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{FW}x{FH}','-framerate',str(FPS),'-i','pipe:0','-i',str(aud),'-c:v','libx264','-crf','19','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','volume=6dB','-movflags','+faststart','-metadata','title=凌晨 3:14，我电脑里多了一段明天的录屏','-metadata','comment=原创虚构短片 · 程序绘制',str(output)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for n in range(FPS*LENGTH):
            p.stdin.write(frame(n/FPS,n).tobytes())
            if n%150==0: print(f'{n/FPS:4.0f}s / {LENGTH}s',flush=True)
    finally: p.stdin.close()
    if p.wait():raise SystemExit(p.returncode)
if __name__=='__main__':main()

