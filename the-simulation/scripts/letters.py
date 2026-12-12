from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
import struct,os
def letter(name,txt,n,typeface='serif',tracking=2):
    path={'serif':'/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc','sans':'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','latin':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'}[typeface]
    ft=ImageFont.truetype(path,n,index=(2 if path.endswith('.ttc') else 0))
    sub=ImageFont.truetype(path,round(n*.58)) if name=="equation" else None
    def subscript(c):return sub if sub and c in "μν" else ft
    w=round(sum(subscript(c).getlength(c)+tracking for c in txt))
    im=Image.new('L',(w+100,n*3))
    d=ImageDraw.Draw(im)
    x=50
    for c in txt:
        d.text((round(x),n+(round(n*.4) if sub and c in "μν" else 0)),c,font=subscript(c),anchor='lm',fill=255)
        x+=subscript(c).getlength(c)+tracking
    l,t,r,b=im.getbbox()
    im=im.crop((l-24,t-24,r+24,b+24))
    bl=im.filter(ImageFilter.GaussianBlur(5)).point(lambda x:min(200,x*3))
    shadow=im.filter(ImageFilter.MaxFilter(5)).point(lambda x:x*.78)
    mask=ImageChops.lighter(im,ImageChops.lighter(shadow,bl))
    img=Image.merge('LA',(im,mask))
    with open('work/'+name+'.tmp','wb') as f:
        f.write(struct.pack('<3i',img.width,img.height,2));f.write(img.tobytes())
    os.replace('work/'+name+'.tmp','work/'+name+'.raw')
    return w
cues=[
(1.4,4.15,'记住这把红伞。'),
(5.,8.75,'她刚才从你面前，走过了几次？'),
]
def bake():
    with open('work/newsubs.txt','w') as f:
        for i,(a,b,c) in enumerate(cues):
            n=letter('S'+str(i),c,50,'serif',1)
            assert n<1730,(c,n)
            print(i,a,b,file=f)
    os.replace('work/newsubs.txt','work/subs.txt')
pass
if True:
    letter('title','模 拟 世 界',122,'serif',13)
    letter('name','THE SIMULATION',29,'mono',12)
    cues += [
      (9.55,14.55,'如果记不清，你可以倒回去看。'),
      (16.8,20.41,'可要是发生在街上呢？'),
      (20.95,25.5,'你用什么，给现实按下回放？')]
    pass
