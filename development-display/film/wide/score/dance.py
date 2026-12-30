"""The previous soundtrack of the 16:9 film, replaced by breaks.py: a generated piece of music under the film's own picture sounds.

dance/take.flac is one take from Google's Lyria 4 music model, written to dance/brief.txt (late 1980s
industrial dance, F major, 125 BPM, 28 bars, each section timed to a cut). It is AI-generated and carries
Google's SynthID watermark. Its beats run 12 ms ahead of the picture, so it starts that much late here.
Run `python effects.py` first, then `python dance.py` with NumPy, SciPy and FFmpeg. Writes dance.wav."""
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
here=Path(__file__).resolve().parent
SR=48000;N=round(.48*112*SR);HIT=round(.48*108*SR)
LEAD=round(.012*SR)
raw=subprocess.run(['ffmpeg','-v','error','-i',str(here/'dance/take.flac'),'-f','s16le','-ac','2','-ar',str(SR),'-'],check=True,capture_output=True).stdout
a=np.frombuffer(raw,np.int16).reshape(-1,2)/32768
a=np.concatenate([np.zeros((LEAD,2)),a,np.zeros((N,2))])[:N]
a[:240]*=np.linspace(0,1,240)[:,None]
# The last hit rings in a short room, so the film does not end dry.
rng=np.random.default_rng(7);t=np.arange(round(1.85*SR))/SR
room=np.stack([rng.standard_normal(len(t)) for _ in (0,1)],1)*np.exp(-t/.42)[:,None]
room=signal.sosfilt(signal.butter(2,[220,6000],btype='band',fs=SR,output='sos'),room,axis=0)
room/=np.sqrt((room**2).sum(0))
hold=round(.42*SR);fade=round(.28*SR);i=HIT-round(.02*SR)
src=a[i:HIT+hold+fade].copy();src[:240]*=np.linspace(0,1,240)[:,None];src[-fade:]*=np.linspace(1,0,fade)[:,None]
wet=np.stack([signal.oaconvolve(src[:,c],room[:,c]) for c in (0,1)],1)*.45
n=min(len(wet),N-i);a[i:i+n]+=wet[:n]
a[-round(.25*SR):]*=np.linspace(1,0,round(.25*SR))[:,None]**2
rate,f=wavfile.read(here/'effects.wav');assert rate==SR and len(f)==N
f=f/32768
music=a*10**(-.5/20)
# The effects dip the music by up to 2.5 dB for a moment, so that they read without being loud.
env=signal.sosfiltfilt(signal.butter(2,25,fs=SR,output='sos'),np.abs(f).max(1));env=np.clip(env/.25,0,1)
music*=(1-.25*env)[:,None]
# The effects sit inside the music: 3 dB off their top above 5 kHz, and 6.5 dB down overall.
f=f-(1-10**(-3/20))*signal.sosfilt(signal.butter(1,5000,'highpass',fs=SR,output='sos'),f,axis=0)
mix=music+f*10**(-6.5/20)
# Look-ahead limiter with a ceiling at -1 dBFS.
peak=ndimage.maximum_filter1d(np.abs(mix).max(1),round(.006*SR))
g=np.minimum(1,.89/np.maximum(peak,1e-6));g=ndimage.minimum_filter1d(g,round(.006*SR));g=ndimage.uniform_filter1d(g,round(.004*SR))
mix=np.clip(mix*g[:,None],-.89,.89)
print('peak %.1f dBFS, %.1f dB RMS, limiter at most %.1f dB'%(20*np.log10(abs(mix).max()),10*np.log10((mix.mean(1)**2).mean()),20*np.log10(g.min())))
wavfile.write(here/'dance.wav',SR,np.round(32767*mix).astype(np.int16))
