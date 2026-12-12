from letters import *
import glob
for txt in sorted(glob.glob('scripts/txt*.py')):
    exec(open(txt,encoding='utf8').read())
cues.sort(key=lambda x:x[0]);bake()
