from math import *
import ctypes as ct
from functools import lru_cache
import sys,os
from pathlib import Path
import numpy as np
import cairo as ca
from PIL import Image
import subprocess
# Prefer the enclosing Waltz Work checkout. A separate build directory can
# point to it with WALTZ_ROOT.
ROOT=next((p for p in Path(__file__).resolve().parents if (p/'dist/WaltzWorks-Display.ttf').is_file()), Path(os.getenv('WALTZ_ROOT',Path.cwd())))
FILM=ROOT/'development-display/film'
sys.path.insert(0,str(FILM))
import faces
if not Path('raw.so').exists():
 subprocess.run(['g++','-O3','-shared','-fPIC',str(FILM/'raw.cpp'),'-o','raw.so','-l:libharfbuzz.so.0'],check=True)
raw=ct.CDLL('./raw.so')
raw.outline.argtypes=[ct.c_void_p,ct.c_uint,ct.c_void_p]
raw.grain.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_uint,ct.c_int]
buf=(ct.c_float*78000)()
font=faces.Font(ROOT/'dist'/'WaltzWorks-Display.ttf')
@lru_cache(100)
def shape(text,w=550,d=100,feat='',rnd=50,bar=0,sl=0,hand=0,tr=0):
 f=font;ft=faces.args_list(feat)
 loc=dict(wght=w,wdth=d,RNDS=rnd,XBAR=bar,slnt=sl,HAND=hand)
 run=f.shape(text,loc,ft)
 t=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 x=0
 for g in run:
  if not g.name:raise ValueError(text)
  n=raw.outline(f.hfont,g.name,buf)
  t.save();t.translate(x+g.dx,1000-g.dy);t.scale(1,-1)
  i=0
  while i<n:
   cmd=buf[i];i+=1
   if cmd==0:t.move_to(*buf[i:i+2]);i+=2
   elif cmd==1:t.line_to(*buf[i:i+2]);i+=2
   elif cmd==2:t.curve_to(*buf[i:i+6]);i+=6
   else:t.close_path()
  t.restore()
  x+=g.adv+tr
 p=t.copy_path()
 a,b,c,d=t.path_extents()
 return p,c-a,a,b,d
def mix(a,b,q):return a+(b-a)*q
def sat(x):return max(0.,min(1.,x))
def S(x,a,b):
 q=sat((x-a)/(b-a))
 return q*q*(3-2*q)
def quint(x,a,b):
 q=sat((x-a)/(b-a))
 return q*q*q*(10+q*(-15+q*6))
def rgb(n):return tuple(i/255 for i in bytes.fromhex(n))
def blend(a,b,x):return tuple(mix(i,j,x) for i,j in zip(a,b))
def encode(name,frames,draw,n=1080,sub=3,shutter=.46,noise=11):
 p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-pixel_format','bgr0','-video_size',f'{n}x{n}','-framerate','30','-i','-','-vf','scale=1080:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:v','libx264','-crf','13','-preset','veryfast','-threads','1','-g','30','-movflags','+faststart',name+'.mp4'],stdin=subprocess.PIPE)
 for i in range(frames):
  if i%18==0:print(name, i, flush=True)
  for j in range(sub):
   a=draw((i+shutter*((j+.5)/sub-.5))/30,n)
   if j==0:
    target=a
    c=ca.Context(target)
   else:
    c.set_source_surface(a,0,0);c.paint_with_alpha(1/(j+1))
  target.flush()
  arr=np.frombuffer(target.get_data(),np.uint8)
  raw.grain(arr.ctypes.data,n,n,321532+12283*i,noise)
  p.stdin.write(arr)
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
def sheet(name,frames,draw,n=310,columns=5):
 out=Image.new('RGB',(columns*n,ceil(len(frames)/columns)*n))
 for i,t in enumerate(frames):
  a=draw(t,n);a.flush()
  im=Image.frombuffer('RGB',(n,n),a.get_data(),'raw','BGRX',0,1)
  out.paste(im,(i%columns*n,i//columns*n))
 out.save(name+'.jpg',quality=92)
