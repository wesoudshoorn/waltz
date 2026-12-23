"""Mix two recordings on the 50 fps cut. Curves are in seconds, dB."""
import numpy as np
from scipy.io import wavfile
from scipy import signal,ndimage
from scipy.interpolate import PchipInterpolator
def read(p):
 s,a=wavfile.read(p)
 assert s==48000 and a.shape[1]==2
 return a.astype('float64')/(32768 if a.dtype.kind=='i' else 1)
def filt(y,f,n=2,what='highpass'):
 return signal.sosfilt(signal.butter(n,f,fs=48000,btype=what,output='sos'),y,axis=0)
def gain(s,marks):
 x,y=np.array(marks).T;t=np.arange(len(s))/48000
 return s*10**(PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))[:,None]/20)
base=read('base.wav')[:2580480]
# Drop a little space into the old mix just before the downbeat at 38.4.
a=gain(base,[(0,-1.1),(15.36,-1.1),(21,-1.6),(23,-2.3),(31,-2.9),(34.2,-3.4),(36,-4),(37.7,-5.5),(38.18,-10),(38.34,-17),(38.40,-3.5),(38.88,-4.8),(40.32,-5.7),(42.24,-4.9),(44.6,-5.6),(46.05,-4.2),(47.96,-1.8),(48.63,-3.5),(49.9,-1.5),(51.5,-3),(51.84,-3.5),(52.72,-1.6),(53.76,-1.4)])
# Ease the last 3 orchestral accents onto the exact picture cuts.
t=read('orchestra.wav')
src=[0,23.04,26.87,30.82,32.64,33.59,34.6,35.51,36.54,38.4]
dst=[0,23.04,26.88,30.72,32.64,33.6,34.56,35.52,36.48,38.4]
i=np.arange(len(t));readpos=PchipInterpolator(dst,src)(i/48000)*48000
t=np.stack([np.interp(readpos,i,x) for x in t.T],1)
# Shape the room tone and low end around the mallet sound.
t=filt(t,57)
t=t-.21*filt(t,2400,1)
t=gain(t,[(0,-48),(.19,8),(1.6,10),(3.84,11.8),(7.68,10.7),(10.5,10.4),(15.36,11.3),(18,11.5),(19.2,9.4),(20,8.4),(21.25,5.6),(22.4,1.5),(22.94,.1),(23.04,.2),(27,.25),(31,.1),(32.4,.4),(32.62,-2),(33.2,-3),(34.3,-1.4),(36.48,.55),(37.8,.55),(38.39,-65)])
a[737280:]+=t
# Stereo-linked transient control
peak=np.max(abs(a),axis=1)
dips=np.minimum(0,20*np.log10(.856/np.maximum(.01,ndimage.maximum_filter1d(peak,size=1941))))
red=ndimage.uniform_filter1d(ndimage.uniform_filter1d(dips,810),790)
print('max gain reduction',red.min(),'mean',red.mean())
a*=10**(red[:,None]/20)
a[-4800:]*=np.linspace(1,0,4800)[:,None]
wavfile.write('final.wav',48000,np.round(32767*a).astype('int16'))
