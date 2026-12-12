"""Restore the dialogue cues from one losslessly compressed, synthetic speech stem."""
from pathlib import Path
import subprocess
import hashlib
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
CUES = [
    ('sound/0.wav', 20868),
    ('sound/1.wav', 57359),
    ('sound/2.wav', 51204),
    ('sound/3.wav', 51262),
    ('sound/4.wav', 70175),
    ('sound/5.wav', 84665),
    ('sound/6.wav', 44126),
    ('sound/7.wav', 38614),
    ('sound/8.wav', 33286),
    ('sound/9.wav', 34944),
    ('sound/10.wav', 40480),
    ('sound/11.wav', 37860),
    ('sound/12.wav', 73299),
    ('sound/13.wav', 64786),
    ('sound/14.wav', 37114),
    ('sound/15.wav', 56731),
    ('sound/16.wav', 33187),
    ('sound/17.wav', 56921),
    ('sound/18.wav', 43604),
    ('sound/19.wav', 43648),
    ('sound/20.wav', 50405),
    ('sound/21.wav', 90956),
    ('sound/22.wav', 29810),
    ('sound/23.wav', 17904),
    ('sound/24.wav', 58197),
    ('sound/25.wav', 49299),
    ('sound/26.wav', 42942),
    ('sound/27.wav', 59085),
    ('sound/28.wav', 34737),
    ('sound/29.wav', 68825),
    ('sound/30.wav', 75866),
    ('sound/31.wav', 52229),
    ('sound/32.wav', 57119),
]
data = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-i', str(ROOT / 'dialogue.wv'), '-f', 'f32le', '-'
])
if hashlib.sha256(data).hexdigest() != 'a8517f475397f9bf522b18aa06bdc914d175a77101c24192b704e2b684765e01':
    raise RuntimeError('Unexpected dialogue checksum')
samples = np.frombuffer(data, '<f4')
if sum(n for _, n in CUES) != len(samples):
    raise RuntimeError('Unexpected dialogue duration')
start = 0
for name, n in CUES:
    target = ROOT / name
    target.parent.mkdir(exist_ok=True, parents=True)
    wavfile.write(target, 24000, samples[start:start+n])
    start += n
