"""Estimate local relief and synthesise metal grain from the photographed paint.
Run in a prepared film build (with history/manifest.json and raw.so)."""
import numpy as np
from scipy.ndimage import gaussian_filter as G, zoom
from PIL import Image
f=np.asarray(Image.open('plate.png').convert('L')).astype(float)[298:682,298:682]
fx=np.fft.fftfreq(384).reshape(1,-1)*np.pi*2
fy=fx.T
v=fx*.70+fy*.71
# Regularised directional integration of the photographic relief. The
# information perpendicular to the incident light is underdetermined.
S=np.fft.fft2(f)
z=np.fft.ifft2(S*(-1j*v)/(v*v+.033*(fx*fx+fy*fy)+.063**2)).real
z=(z-G(z,25))/146.
z=z*.68+G(z,1.6)*.32
def mag(z):return zoom(z.astype('f'),8,mode='reflect',grid_mode=True)
h=mag(z)
rng=np.random.default_rng(249)
# A rough specular lobe with stationary sub-pixel texture, not camera noise.
def tex(radius):
 t=G(rng.standard_normal(h.shape,dtype='f'),radius)
 return t/t.std()
fine=tex(.53)
medium=tex(1.25)
pits=tex(2.65)
h+=fine*.006+medium*.014+pits*.022-.056*np.maximum(0,pits-1.23)**2
gy,gx=np.gradient(h,.125)
np.stack((h,gx,gy,mag(f/255.)+(fine+medium)*.04),-1).astype('f').tofile('surface.raw')
np.asarray(Image.open("plate.png").convert("RGB")).tofile("plate.rgb")
