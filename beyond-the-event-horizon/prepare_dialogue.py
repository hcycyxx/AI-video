"""Restore the dialogue cues from one losslessly compressed, synthetic speech stem."""
from pathlib import Path
import subprocess
import hashlib
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
CUES = [
    ('assets/vo/00.wav', 90482),
    ('assets/vo/01.wav', 53165),
    ('assets/vo/02.wav', 45882),
    ('assets/vo/03.wav', 92806),
    ('assets/vo/04.wav', 93074),
    ('assets/vo/05.wav', 52775),
    ('assets/vo/06.wav', 54331),
    ('assets/vo/07.wav', 56536),
    ('assets/vo/08.wav', 50474),
    ('assets/vo/09.wav', 126605),
    ('assets/vo/10.wav', 92700),
    ('assets/vo/11.wav', 61009),
    ('assets/vo/12.wav', 109936),
    ('assets/vo/13.wav', 77090),
    ('assets/vo/14.wav', 75997),
    ('assets/vo/15.wav', 120521),
    ('assets/vo/16.wav', 62913),
    ('assets/vo/17.wav', 28088),
    ('assets/vo/18.wav', 37600),
    ('assets/vo/19.wav', 103241),
    ('assets/vo/20.wav', 116023),
    ('assets/vo/21.wav', 50605),
    ('assets/vo/22.wav', 89561),
    ('assets/vo/23.wav', 50022),
    ('assets/vo/24.wav', 44803),
    ('assets/vo/25.wav', 116083),
    ('assets/vo/26.wav', 64247),
    ('assets/vo/27.wav', 127945),
    ('assets/vo/28.wav', 42598),
    ('assets/vo/29.wav', 58171),
    ('assets/vo/30.wav', 49281),
    ('assets/vo/31.wav', 88601),
    ('assets/vo/32.wav', 29483),
    ('assets/vo/33.wav', 87104),
]
data = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-i', str(ROOT / 'dialogue.wv'), '-f', 's16le', '-'
])
if hashlib.sha256(data).hexdigest() != '31e417e18c1246f7c6551263f803497460ef626cc843df2ec01d0d3e0ef6b3b4':
    raise RuntimeError('Unexpected dialogue checksum')
samples = np.frombuffer(data, '<i2')
if sum(n for _, n in CUES) != len(samples):
    raise RuntimeError('Unexpected dialogue duration')
start = 0
for name, n in CUES:
    target = ROOT / name
    target.parent.mkdir(exist_ok=True, parents=True)
    wavfile.write(target, 24000, samples[start:start+n])
    start += n
