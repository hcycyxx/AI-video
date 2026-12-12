"""Project physical 3-D vertices to the film gate; detect broken transforms and clipped faces."""
from pathlib import Path
import json,os
import numpy as np
r=Path(os.environ.get('WORK','work'))
m=json.loads((r/'frames.json').read_text())
p=np.array([a['vp']for a in m['script']],dtype='f').reshape(-1,4,4);assert np.isfinite(p).all()
M=np.fromfile(r/'motion.bin','f').reshape(3600,-1,4,4);assert np.isfinite(M).all()
bounds=np.zeros((3600,4))
with open(r/'mesh.bin','rb')as f:
 for v in m['meta']:
  a=np.fromfile(f,'f',12*v['nv']).reshape(-1,12)[:,0:3]
  f.seek(4*v['ni'],1)
  q=np.concatenate([a[::4],np.ones((len(a[::4]),1),'f')],axis=1)
  T=M[:,v['id']]@p
  for k in range(0,3600,120):
   b=q[None]@T[k:k+120]
   b=b[:,:,:2]/b[:,:,3:4]
   bounds[k:k+len(b),:2]=np.minimum(bounds[k:k+len(b),:2],b.min(axis=1))
   bounds[k:k+len(b),2:]=np.maximum(bounds[k:k+len(b),2:],b.max(axis=1))
out=[]
for i,(s,e)in enumerate(zip(m['cuts'],m['cuts'][1:]+[60])):
 b=bounds[int(round(60*s)):int(round(60*e))];lo=b.min(axis=0);hi=b.max(axis=0)
 q=[round(float(x),4)for x in [lo[0],lo[1],hi[2],hi[3]]]
 bad=np.flatnonzero(np.any(np.abs(b)>.974,axis=-1))
 print('shot',i,q,'riskFrames',len(bad),'start',round(s*60)+int(bad[0])if len(bad) else '-')
 out.append([i,q,len(bad)])
(r/'bounds.json').write_text(json.dumps(out,indent=1))
