#!/usr/bin/env python3
"""Rebuild licensed original lamp geometry/texture, blank sketchbook mesh, and final typography.
Usage: python rebuild-film-assets.py [art input directory] [working film directory].
Requires NumPy and Pillow. Usable offline. Will replace these three derivatives only."""
import base64,json,sys
from pathlib import Path
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parent;src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'art';dest=Path(sys.argv[2]) if len(sys.argv)>2 else root/'film';dest.mkdir(parents=True,exist_ok=True)
b64=lambda data:base64.b64encode(data).decode('ascii')
d=json.loads((src/'lamp-mesh.json').read_text());pos=np.asarray(d['positions']);uv=np.asarray(d['uv']);ix=np.asarray(d['triangles']);g=d['halfpleat']
face=np.cross(pos[ix[:,1]]-pos[ix[:,0]],pos[ix[:,2]]-pos[ix[:,0]]);book={}
for i,n in enumerate(face):
 for j in ix[i]:book[(g[i],j)]=book.get((g[i],j),np.zeros(3))+n
obj=[]
for i,ids in enumerate(ix):
 for j in ids:
  normal=book[(g[i],j)];normal=normal/max(1e-9,np.linalg.norm(normal));obj.extend([*pos[j],*normal,*uv[j],1.])
original=Image.open(src/'paper-grain.png').convert('L');long=Image.open(src/'paper-fibre-final.png').convert('L')
texture=Image.blend(original,long,.25).resize((512,512),Image.Resampling.LANCZOS).tobytes()
def var(n,s):return f'window.{n}=Uint8Array.from(atob("{s}"),c=>c.charCodeAt(0));'
js='window.FOLD_ART_ARRAY=new Float32Array(Uint8Array.from(atob("'+b64(np.asarray(obj,dtype='<f4').tobytes())+'"),c=>c.charCodeAt(0)).buffer);'+var('FOLD_TEXTURE',b64(texture))

(dest/'asset.js').write_text(js)
(dest/'title.png').write_bytes((src/'title-mobile72-1080.png').read_bytes())
import subprocess
subprocess.run([sys.executable,str(root/'build-book.py'),str(src/'sketchbook-world-R2.json'),str(dest/'book-asset.js')],check=True)
