"""Restore the dialogue cues from one losslessly compressed, synthetic speech stem."""
from pathlib import Path
import subprocess
import hashlib
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
CUES = [
    ('audio/voice00.wav', 75082),
    ('audio/voice01.wav', 33943),
    ('audio/voice02.wav', 76705),
    ('audio/voice03.wav', 89071),
    ('audio/voice04.wav', 95391),
    ('audio/voice05.wav', 57031),
    ('audio/voice06.wav', 69326),
    ('audio/voice07.wav', 91841),
    ('audio/voice08.wav', 71936),
    ('audio/voice09.wav', 65713),
    ('audio/voice10.wav', 75907),
    ('audio/voice11.wav', 99633),
    ('audio/voice12.wav', 102667),
    ('audio/voice13.wav', 78802),
    ('audio/voice14.wav', 73623),
    ('audio/voice15.wav', 78884),
    ('audio/voice16.wav', 58896),
    ('audio/voice17.wav', 77241),
    ('audio/voice18.wav', 73181),
    ('audio/voice19.wav', 86422),
    ('audio/voice20.wav', 101957),
    ('audio/voice21.wav', 60158),
    ('audio/voice22.wav', 87795),
    ('audio/voice23.wav', 82105),
    ('audio/voice24.wav', 33760),
    ('audio/voice25.wav', 47670),
    ('audio/voice26.wav', 65209),
    ('audio/voice27.wav', 59512),
    ('audio/voice28.wav', 74204),
    ('audio/voice29.wav', 71082),
    ('audio/voice30.wav', 74186),
    ('audio/voice31.wav', 94571),
    ('audio/voice32.wav', 79188),
    ('audio/voice33.wav', 73353),
    ('audio/voice34.wav', 47870),
    ('audio/voice35.wav', 45658),
    ('audio/voice36.wav', 96460),
    ('audio/voice37.wav', 93561),
    ('audio/voice38.wav', 68071),
    ('audio/voice39.wav', 87739),
    ('audio/voice40.wav', 105660),
    ('audio/voice41.wav', 66821),
    ('audio/voice42.wav', 65996),
]
data = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-i', str(ROOT / 'dialogue.wv'), '-f', 's16le', '-'
])
if hashlib.sha256(data).hexdigest() != 'de92f3cf242cb4295663b53fb2cbc69b334090ebeb035128c5f503944c54daa6':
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
