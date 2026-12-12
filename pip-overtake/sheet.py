from PIL import Image,ImageDraw
import sys
from pathlib import Path
wd=int(sys.argv[1]);c=int(sys.argv[2]);h=wd*9//16
ids=[int(i)for i in sys.argv[3:]]
a=Image.new('RGB',(wd*c,h*((len(ids)+c-1)//c)))
for i,n in enumerate(ids):
 x=i%c*wd;y=i//c*h
 b=Image.open('review/shot-%04d.jpg'%n).resize((wd,h),Image.Resampling.LANCZOS)
 a.paste(b,(x,y));ImageDraw.Draw(a).text((x+4,y+5),str(n),fill='white',stroke_width=1,stroke_fill='black')
a.save('review/sample.jpg',quality=93)
