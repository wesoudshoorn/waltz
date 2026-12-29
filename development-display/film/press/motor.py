#!/usr/bin/python3
# Two square studies. Render from here with film directory on PYTHONPATH,
# proofing history/ and compiled raw.so in the working directory.
import math,sys,os,subprocess,random
from math import pi,tau,exp,sin,cos
from functools import lru_cache
from PIL import Image
import cairo as ca,numpy as np
import reel as r
from reel import sm,ease,ramp,clamp,at,draw,mix,rect,clip,color,circ,back,blend
# WALTZ_TTF selects the font for the picture as it does for the score.
r.font[12]=r.faces.Font(os.getenv('WALTZ_TTF') or r.root/'WaltzWorks-Display.ttf')
def at(t,a,b,fn=sm):return fn(clamp((t-a)/(b-a)))
def L(s,w=500,d=100,**kw):return r.L(s,w,d,v=12,**kw)
def hi(a,b,f):return a+(b-a)*f
def arcstep(p):return .5-.5*cos(clamp(p)*pi)
def snap(x):return 1-(1-clamp(x))**3.5
def bend(x):return (1-cos(clamp(x)*pi))*.5
def last(x):return clamp(x)**3.5
def damp(x):return 0 if x<=0 else math.sin(x*36)*math.exp(-x*10)
def move(x=0,y=0,s=1,a=0,cx=0,cy=0):
 c=r.ctx;c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.translate(-cx,-cy)
def pop():r.ctx.restore()
def crop(x,y,w,h):r.ctx.save();clip(x,y,w,h)
def sourcepic(img,x,y,scale,cx,cy):
 move(x,y,scale,0,cx,cy)
 r.ctx.set_source_surface(img,0,0);r.ctx.get_source().set_extend(ca.EXTEND_PAD);r.ctx.paint();pop()
def make(fn,t,n=1080):
 r.canvas=ca.ImageSurface(ca.FORMAT_RGB24,n,n)
 r.ctx=ca.Context(r.canvas);r.ctx.scale(n/1080,n/1080);r.ctx.set_line_join(ca.LINE_JOIN_ROUND)
 fn(t);r.canvas.flush()
 return r.canvas
def output(fn,name,sec,grain=8,samples=4,shutter=.45):
 if len(sys.argv)>1 and sys.argv[1]=='proof':
  n=286
  sheet=Image.new('RGB',(n*5,n*4),'black')
  for i in range(20):
   v=make(fn,sec*(i+.25)/20,n)
   sheet.paste(Image.frombuffer('RGB',(n,n),v.get_data(),'raw','BGRX',0,1),(i%5*n,i//5*n))
  sheet.save(name+'.jpg',quality=93)
  return
 n=1080
 out=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr0 -s 1080x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -crf 12 -preset veryfast -pix_fmt yuv420p -g 15 {name}.mp4'.split(),stdin=subprocess.PIPE)
 for f in range(round(sec*30)):
  for j in range(samples):
   im=make(fn,(f+(j/(samples-1)-.5)*shutter)/30%sec,n)
   if not j:
    canvas=im
    ctx=ca.Context(canvas)
   else:
    ctx.set_source_surface(im);ctx.paint_with_alpha(1/(j+1))
  canvas.flush()
  data=np.frombuffer(canvas.get_data(),dtype=np.uint8)
  r.raw.grain(data.ctypes.data,n,n,f*4521+265,grain)
  out.stdin.write(data)
 out.stdin.close()
 if out.wait():raise RuntimeError(name)
