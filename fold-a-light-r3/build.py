#!/usr/bin/env python3
"""One command for a fresh editable full film, from approved, pinned local tools.
Default builds the current geometry and all 540 one-by-one frames. An optional
production splice uses separately obtained R2 and its approved native 130-frame render.
"""
import argparse
from pathlib import Path
import subprocess as sp
import sys
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--chromium',type=Path)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--workers',type=int,default=2)
p.add_argument('--rebuild-assets',action='store_true')
p.add_argument('--rebuild-audio',action='store_true',
               help='Rebuild from score.py and newly encode the authored sound instead of keeping shared reference bytes')
p.add_argument('--splice-base',type=Path)
p.add_argument('--splice-native',type=Path)
p.add_argument('--plan',action='store_true')
a=p.parse_args();o=a.out.resolve();w=o.with_suffix('.build');sound=root/'sound'
if bool(a.splice_base)!=bool(a.splice_native):p.error('Both --splice inputs are needed.')
if a.chromium is None and not a.splice_base:p.error('Provide a local Chromium path for a fresh full render.')
if not o.suffix.lower()=='.mp4':p.error('Output name must end in .mp4')
if not a.plan:
 if o.exists():p.error('Choose a fresh MP4 path')
 w.mkdir(parents=True)
def run(*args):
 cmd=list(map(str,args));print(cmd,flush=True)
 if not a.plan:sp.run(cmd,check=True,cwd=root)
def py(source,*args):run(sys.executable,root/source,*args)
raw=w/'silent.mp4'; color=w/'bt709.mp4'; mux=w/'picture-and-sound.mp4'
if a.rebuild_assets:py('rebuild-film-assets.py')
audio=sound/'shared-audio.m4a'
if a.rebuild_audio:
 from shutil import copy2
 sd=w/'score'; audio=sd/'rebuilt.m4a'
 if not a.plan:
  sd.mkdir()
  for n in ('score.py','master.py','measurement.py','cues.csv'):copy2(sound/n,sd/n)
 for n in ('score.py','master.py'):
  cmd=[sys.executable,sd/n]; print([str(x) for x in cmd],flush=True)
  if not a.plan:sp.run(cmd,check=True,cwd=sd)
 run('ffmpeg','-nostdin','-n','-i',sd/'FoldLight-final.wav','-c:a','aac','-b:a','256k','-movflags','+faststart',audio)
if a.splice_base:
 py('production/patch.py',a.splice_base.resolve(),a.splice_native.resolve(),raw)
else:
 py('render.py','--chromium',a.chromium.resolve(),'--workers',a.workers,'--out',raw)
py('normalize-picture.py',raw,color)
py('sound/mux.py',color,mux,'--audio',audio)
py('sound/seal-color.py',mux,o)
py('sound/editorial-check.py',o,w/'technical.json')
print(('Would write ' if a.plan else 'Built and verified ')+str(o))
