import skia as sk, numpy as np
R=np.random.default_rng(85493)
def glyph(s):
 a=np.zeros((600,1024,4),np.uint8)
 surf=sk.Surface(a,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
 C=surf.getCanvas()
 f=sk.Font(sk.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2),416)
 C.drawString(s,512-f.measureText(s)*.5,458,f,sk.Paint(Color=sk.ColorWHITE,AntiAlias=True))
 y,x=np.where(a[:,:,0]>64);z=R.choice(len(y),44000,replace=False);return np.stack([x[z]-512,300-y[z],R.uniform(-9,9,len(z))],axis=1).astype('f')
np.vstack([glyph('光'),glyph('日出')]).tofile('words.raw')
