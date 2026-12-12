"""Optional: regenerate original spoken stems using Kokoro v1.1-zh via sherpa-onnx."""
import pathlib,os,sys,numpy as np
from scipy.io.wavfile import write
import sherpa_onnx as sh
m=os.environ.get("KOKORO_ROOT","kokoro-multi-lang-v1_1").rstrip('/')+'/'
conf=sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(kokoro=sh.OfflineTtsKokoroModelConfig(model=m+'model.onnx',voices='work/voices.bin',tokens=m+'tokens.txt',lexicon=m+'lexicon-zh.txt,'+m+'lexicon-us-en.txt',data_dir=m+'espeak-ng-data',dict_dir=m+'dict',lang=""),num_threads=1),silence_scale=.4)
tts=sh.OfflineTts(conf)
if sys.argv[1]=='audition':
    for i in [52,57,61,68,74,83,93,32,20,14]:
        r=tts.generate("可是，这座桥上，谁来决定最后一步？",sid=i,speed=1.04)
        y=np.asarray(r.samples,dtype=np.float32)
        write(f'work/test{i}.wav',r.sample_rate,y)
        print(i,round(len(y)/r.sample_rate,2),flush=True)
else:
    from script import V
    for j,(t,txt,sp,s,id) in enumerate(V):
        if len(sys.argv)>2 and str(j) not in sys.argv[2:]: continue
        read=s or txt
        for first in '次个道下位句份遍':read=read.replace('一'+first,'移'+first)
        for first in '杭天种组支点起':read=read.replace('一'+first,'易'+first)
        read=read.replace("不再","不再").replace("试移试","试一试")
        a=tts.generate(read,sid=id,speed=(sp*.99 if id==102 else sp))
        y=np.asarray(a.samples,dtype=np.float32)
        write(f'audio/voice{j:02}.wav',a.sample_rate,(np.clip(y,-1,1)*32767).astype(np.int16))
        print(j,t,txt,round(len(y)/a.sample_rate,2),round(t+len(y)/a.sample_rate,2),flush=True)
