import numpy as np,os
from pathlib import Path
m=Path(os.environ['KOKORO_ROOT'])
v=np.fromfile(m/'voices.bin',dtype=np.float32).reshape((-1,510,256))
v[100]=.70*v[68]+.20*v[83]+.1*v[93]
v[101]=.7*v[61]+.3*v[74]
v[102]=.64*v[93]+.26*v[74]+.10*v[83]
v.tofile('work/voices.bin')
