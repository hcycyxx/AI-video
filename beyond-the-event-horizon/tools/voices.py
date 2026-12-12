from pathlib import Path as P
import os,sys
import numpy as np
from scipy.io import wavfile as wf
import sherpa_onnx as sh
p=P(os.getenv('KOKORO','assets/kokoro-multi-lang-v1_1/'))
c=sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(kokoro=sh.OfflineTtsKokoroModelConfig(model=str(p/'model.onnx'),voices=str(p/'voices.bin'),tokens=str(p/'tokens.txt'),lexicon=str(p/'lexicon-zh.txt')+','+str(p/'lexicon-us-en.txt'),data_dir=str(p/'espeak-ng-data'),dict_dir=str(p/'dict'),lang=''),num_threads=3),silence_scale=.62)
tt=sh.OfflineTts(c)
for i,txt in enumerate(P("edit/dialog.tsv").read_text().strip().splitlines()):
 t,role,line=txt.split('\t');v=100 if role!='A' else 46
 if len(sys.argv)>1 and str(i) not in sys.argv: continue
 alt=line.replace('Astra','阿斯特拉').replace('重合','虫合').replace("飞船侧过身","飞船，侧过身").rstrip('，')+'。' if line.endswith("，") else line.replace('Astra','阿斯特拉').replace('重合','虫合')
 a=tt.generate(alt,sid=v,speed=.99 if role=='A' else .965)
 x=np.asarray(a.samples,dtype=np.float32);r=a.sample_rate
 z=np.where(abs(x)>.007)[0];x=x[max(0,z[0]-int(.065*r)):z[-1]+int(.085*r)]
 wf.write(f'assets/vo/{i:02}.wav',r,(np.clip(x,-1,1)*32767).astype('int16'));print(i,t,round(len(x)/r,2),len(x)/r+float(t),role,line,flush=True)
