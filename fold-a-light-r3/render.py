"""Render the original, production HTML/WebGL composition. Local only; no silent downloads."""
import argparse,subprocess as sp,shutil,os,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
q=argparse.ArgumentParser();q.add_argument('--chromium',required=True,type=Path);q.add_argument('--out',required=True,type=Path);q.add_argument('--workers',type=int,default=1);a=q.parse_args()
d=root/'film';p=a.chromium.resolve();o=a.out.resolve()
if not p.is_file():raise FileNotFoundError(p)
if o.exists():raise SystemExit('Select a fresh output file')
ff=shutil.which('ffmpeg');fp=shutil.which('ffprobe');node=shutil.which('node')
if not all([ff,fp,node]):raise SystemExit('Provide local Node, FFmpeg and FFprobe on PATH first')
base=root/'toolchain'/'node_modules'/'hyperframes'
v=json.loads((base/'package.json').read_text())['version'];assert v=='0.10.15',v
s=base/'dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js'
assert hashlib.sha256(s.read_bytes()).hexdigest()=='92bb9a96476f983d212a2bc4f54c889039c1696dd4461d40a736860938570fbb'
shutil.copy2(s,d/'gsap.min.js')
env=dict(os.environ,HYPERFRAMES_BROWSER_PATH=str(p),HYPERFRAMES_NO_TELEMETRY='1',HYPERFRAMES_NO_UPDATE_CHECK='1',HYPERFRAMES_NO_AUTO_INSTALL='1',HYPERFRAMES_NO_OPTIONAL_INSTALL='1',HYPERFRAMES_FFMPEG_PATH=ff,HYPERFRAMES_FFPROBE_PATH=fp)
o.parent.mkdir(parents=True,exist_ok=True)
sp.run([node,str(base/'bin/hyperframes.mjs'),'render',str(d),'--fps','30','--workers',str(a.workers),'--no-browser-gpu','--quality','high','--output',str(o)],env=env,check=True)
