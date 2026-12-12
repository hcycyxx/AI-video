#!/usr/bin/env python3
"""Build editable add-on mesh from Art's approved world coordinates.
Usage: python build-book.py ./art/sketchbook-world-R2.json ./master/book-asset.js"""
import numpy as np,json,base64,sys
from pathlib import Path
out=[]
for mesh in json.loads(Path(sys.argv[1]).read_text())['meshes']:
 a=np.asarray(mesh['positions']);tt=np.asarray(mesh['triangles']);uv=np.asarray(mesh['uv'])
 if len(uv)!=len(a):uv=np.zeros((len(a),2))
 mid={'page_top':4.,'page_edgelit':5.2,'page_edge':5.,'cover':6.}[mesh['material']]
 summ=np.zeros_like(a,dtype=float)
 for ids in tt:
  n=np.cross(a[ids[1]]-a[ids[0]],a[ids[2]]-a[ids[0]])
  for j in ids:summ[j]+=n
 for ids in tt:
  for j in ids:
   n=summ[j];n=n/max(1e-9,np.linalg.norm(n));out.extend([*a[j],*n,*uv[j],mid])
blob=base64.b64encode(np.asarray(out,dtype='<f4').tobytes()).decode()
Path(sys.argv[2]).write_text('window.FOLD_BOOK_ARRAY=new Float32Array(Uint8Array.from(atob("'+blob+'"),c=>c.charCodeAt(0)).buffer);')
