"""Restore the dialogue cues from one losslessly compressed, synthetic speech stem."""
from pathlib import Path
import subprocess
import hashlib
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
CUES = [
    ('sound/0.wav', 67890),
    ('sound/1.wav', 102907),
    ('sound/2.wav', 21312),
    ('sound/3.wav', 50640),
    ('sound/alt4b.wav', 87527),
    ('sound/5.wav', 50506),
    ('sound/6.wav', 36170),
    ('sound/7.wav', 76529),
    ('sound/8.wav', 82278),
    ('sound/9.wav', 87358),
    ('sound/10.wav', 36138),
    ('sound/11.wav', 74452),
    ('sound/12.wav', 96395),
    ('sound/alt13c.wav', 104617),
    ('sound/14.wav', 46966),
    ('sound/15.wav', 68985),
    ('sound/16.wav', 60913),
    ('sound/17.wav', 45546),
    ('sound/18.wav', 61518),
    ('sound/alt19b.wav', 42915),
    ('sound/20.wav', 54741),
    ('sound/21.wav', 73945),
    ('sound/22.wav', 84829),
    ('sound/23.wav', 75263),
    ('sound/24.wav', 92105),
    ('sound/25.wav', 45766),
    ('sound/26.wav', 51796),
    ('sound/27.wav', 58758),
    ('sound/28.wav', 70664),
    ('sound/29.wav', 78025),
    ('sound/30.wav', 57545),
    ('sound/31.wav', 41902),
    ('sound/32.wav', 62183),
]
data = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-i', str(ROOT / 'dialogue.wv'), '-f', 'f32le', '-'
])
if hashlib.sha256(data).hexdigest() != '4254520a3618249b796f4e4a64b7ed5dc99cbf9821639185deb921fa715a4e93':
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
