from pathlib import Path
import subprocess,json,hashlib,numpy as np, re
from scipy import signal
from scipy.io import wavfile
p=Path(__file__).resolve().parent
r,a=wavfile.read(p/'FoldLight-final.wav'); a=a.astype(float)/32768
def dec(arr):return float(20*np.log10(max(1e-20,np.sqrt((arr**2).mean()))))
def sm(r,v):q=v.mean(1);return signal.sosfilt(signal.butter(3,[280,6000],btype='bandpass',fs=r,output='sos'),q)
dbphone=dec(sm(r,a)); dball=dec(a)
meta={'sample_rate':r,'n_samples':len(a),'channels':2,'cue_frame':180,'cue_sample':288000,'sample_peak_dbfs':round(20*np.log10(np.abs(a).max()),2),'left_right_correlation':round(float(np.corrcoef(a.T)[0,1]),4),'mono_phone_band_RMS_280_to_6000_minus_full_RMS_db':round(dbphone-dball,2),'audio_route':'offline procedural, no speech','hearing':'this role could not receive tool audio; signal measurements below are not human playback','wavs':{}}
for l in ('01-paper-final','02-light-final','03-air-final','FoldLight-final'):
 n,x=wavfile.read(p/(l+'.wav')); meta['wavs'][l]={'duration':len(x)/n,'sha256':hashlib.sha256((p/(l+'.wav')).read_bytes()).hexdigest()}
for key in ('FoldLight-final.wav','shared-audio.m4a'):
 s=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',str(p/key),'-af','loudnorm=I=-16:TP=-2:LRA=12:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
 vals=json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',s,re.S)[-1])
 meta[key]={k:v for k,v in vals.items() if k.startswith('input')}
meta['seconds_rms_dbfs']=[round(dec(a[i*r:(i+1)*r]),1) for i in range(18)]
(p/'audio_QA.json').write_text(json.dumps(meta,indent=2))
