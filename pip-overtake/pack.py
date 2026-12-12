"""Pack only the self-contained project, its generated player, audio stems and QA."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import os,json,sys
work=Path(os.getenv("WORK","work"))
name="PIP_OVERTAKE_60s_1080p60_source.zip"
base='PIP-Overtake/'
files={}
for folder in ('src','lib','art'):
 for f in sorted(Path(folder).iterdir()):
  if f.is_file() and f.suffix in ('.js','.glsl','.vert','.frag','.jpg','.png','.gz','.LICENSE'):files[f.as_posix()]=f
for name0 in ('README.md','package.json','requirements.txt','layout.cjs','editor.html','make.sh','checkhtml.cjs','playcheck.cjs','assemble.py','bake.py','build.py','checks.py','chronograph.py','earth_art.py','lens.py','pack.py','render.py','score.py','sheet.py','verify.py'):
 files[name0]=Path(name0)
files['PIP-Overtake.html']=work/'PIP-Overtake.html'
for a in ('music.wav','foley.wav','overtake.wav'):files['audio/'+a]=work/a
for q in ('bounds.json','master-QA.json','browser-QA.json','editor-QA.json','sound-events.json','frames.txt'):files['qa/'+q]=work/q
qa=json.loads((work/'master-QA.json').read_text())
assert qa['frames']['distinct_yuv_hashes']==3600 and not qa['frames']['black_frames']
digests={}
with ZipFile(work/name,'w',ZIP_DEFLATED,compresslevel=4)as z:
 for k,f in sorted(files.items()):
  digests[k]=sha256(f.read_bytes()).hexdigest()
  z.write(f,base+k)
 z.writestr(base+'SHA256SUMS.txt',''.join(h+'  '+n+'\n'for n,h in digests.items()))
with ZipFile(work/name) as z:
 assert z.testzip()==None
 for n,h in digests.items():assert sha256(z.read(base+n)).hexdigest()==h
 print(name,len(z.infolist()),(work/name).stat().st_size,sha256((work/name).read_bytes()).hexdigest())
