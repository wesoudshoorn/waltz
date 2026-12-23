"""Two square Waltz Work archive studies. Run scripts from the build folder with the film's HarfBuzz helper on PYTHONPATH and the prepared history/ and raw.so in the current directory."""
import sys,subprocess,os,random
from functools import lru_cache
import reel as r
import cairo as ca
from PIL import Image,ImageOps,ImageDraw,ImageFilter
import numpy as np
from math import sin,cos,pi,tau,exp,log,atan2,sqrt,floor
from reel import sm,clamp,mix,at,draw,circ,back,color,rect,clip,blend
r.R=r.H=1080
def F(x,w=550,d=100,v=12,**kw):return r.L(x,w,d,v=v,**kw)
def eased(u):
 u=clamp(u)
 return u*u*u*(u*(u*6-15)+10)
def snap(u):return 1-(1-clamp(u))**4
def slide(u):return .5-.5*cos(pi*clamp(u))
def zoom(a,b,u):return exp(mix(log(a),log(b),u))
def place(x=0,y=0,s=1,a=0):
 c=r.ctx;c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)
def pop():r.ctx.restore()
def build(scene,t,w):
 r.init(w);scene(t); r.canvas.flush()
 return r.canvas
def proof(scene,times,name,w=250,n=5):
 im=Image.new("RGB",(n*w,((len(times)+n-1)//n)*(w+16)),"#131416")
 for i,t in enumerate(times):
  s=build(scene,t,w*2)
  item=Image.frombuffer('RGB',(w*2,w*2),s.get_data(),'raw','BGRX',0,1).resize((w,w),Image.Resampling.LANCZOS)
  x=i%n*w; y=i//n*(w+16);im.paste(item,(x,y))
  ImageDraw.Draw(im).text((x+3,y+w),"%.2f"%t,fill='white')
 im.save(name+'.jpg',quality=93)
def render(scene,name,count,fn,grain=8):
 W=1080
 out=subprocess.Popen(('ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt bgr0 -s:v 1080x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 1 -pix_fmt yuv420p -crf 14 -preset fast -g 30 -movflags +faststart '+name+'.mp4').split(),stdin=subprocess.PIPE)
 for frame in range(count):
  n,shutter=fn(frame/30)
  for j in range(n):
   t=(frame+shutter*((j+.5)/n-.5))%count/30
   s=build(scene,t,W)
   if not j:
    image=s; dst=ca.Context(image)
   else:
    dst.set_source_surface(s,0,0)
    dst.paint_with_alpha(1/(j+1))
  image.flush()
  plane=np.frombuffer(image.get_data(),dtype=np.uint8)
  r.raw.grain(plane.ctypes.data,W,W,3331+142*frame,grain)
  out.stdin.write(plane)
  if not frame%30:print(name,frame,flush=True)
 out.stdin.close()
 if out.wait():raise RuntimeError("Cannot encode")
