"""Shape the release TTF via HarfBuzz. No raster or CSS transformation."""
import ctypes as ct,os,sys,subprocess,math
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,tau,exp,log,sqrt,atan2
import numpy as np
import cairo as ca
from PIL import Image
here=Path.cwd()
root=Path(os.getenv('WW_SOURCE',Path(__file__).resolve().parents[4]))
src=root/'development-display/film'
sys.path.insert(0,str(src))
import faces
if not (here/'hb.so').exists():
 subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(src/'raw.cpp'),'-l:libharfbuzz.so.0','-o',str(here/'hb.so')],check=True)
raw=ct.CDLL(str(here/'hb.so'))
raw.outline.argtypes=[ct.c_void_p,ct.c_uint,ct.c_void_p]
raw.grain.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_uint,ct.c_int]
buf=(ct.c_float*78000)()
font=faces.Font(root/'dist/WaltzWorks-Display.ttf')
def clamp(u):return min(1.,max(0.,u))
def sm(u):u=clamp(u);return u*u*(3-2*u)
def sm5(u):u=clamp(u);return u*u*u*(10+u*(6*u-15))
def out(u):return 1-(1-clamp(u))**4
def inc(u):return clamp(u)**3
def at(t,a,b,fn=sm5):return fn((t-a)/(b-a))
def pulse(t,a,b):return .5-.5*cos(tau*clamp((t-a)/(b-a)))
def mix(x,y,u):return x+(y-x)*u
def lin(a,b,u):return tuple(mix(x,y,u) for x,y in zip(a,b))
def lerp(a,b,u):return exp(mix(log(a),log(b),u))
def rgb(c):
 if isinstance(c,str):return tuple(i/255 for i in bytes.fromhex(c))
 return c
def tint(c,d,u):return tuple(mix(a,b,clamp(u)) for a,b in zip(rgb(c),rgb(d)))
@lru_cache(2048)
def form(letter,w,d,style,rn):
 run=font.shape(letter,dict(wght=w,wdth=d,RNDS=rn),faces.args_list(style))
 t=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 advance=0
 for g in run:
  assert g.name
  n=raw.outline(font.hfont,g.name,buf)
  t.save();t.translate(advance+g.dx,1000-g.dy);t.scale(1,-1)
  i=0
  while i<n:
   cmd=buf[i];i+=1
   if cmd==0:t.move_to(*buf[i:i+2]);i+=2
   elif cmd==1:t.line_to(*buf[i:i+2]);i+=2
   elif cmd==2:t.curve_to(*buf[i:i+6]);i+=6
   else:t.close_path()
  t.restore();advance+=g.adv
 x0,y0,x1,y1=t.path_extents()
 return t.copy_path(),(x1+x0)/2,(y1+y0)/2,x1-x0,y1-y0
def glyph(s,w=550,d=100,style='',rn=50):
 return form(s,round(w,1),round(d,2),style,round(rn,1))
class Canvas:
 def __init__(self,size):
  self.im=ca.ImageSurface(ca.FORMAT_RGB24,size,size)
  self.g=ca.Context(self.im)
  self.N=size
  self.g.scale(size/1080,size/1080)
  self.g.set_line_join(ca.LINE_JOIN_ROUND)
 def ink(self,c,a=1):
  self.g.set_source_rgba(*rgb(c),a)
 def bg(self,c,a=1):self.ink(c,a);self.g.paint()
 def xf(self,x=0,y=0,h=1,r=0):
  g=self.g;g.save();g.translate(x,y);g.rotate(r);g.scale(h,h)
 def pop(self):self.g.restore()
 def letter(self,L,x,y,h,c,r=0,a=1,sw=0):
  g=self.g
  p,cx,cy,w,height=L
  self.xf(x,y,h/height,r)
  g.translate(-cx,-cy);g.new_path();g.append_path(p);self.ink(c,a)
  if sw:
   g.set_line_width(sw*height/h);g.stroke()
  else:g.fill()
  self.pop()
 def noise(self,k,power):
  self.im.flush()
  d=np.frombuffer(self.im.get_data(),np.uint8)
  raw.grain(d.ctypes.data,self.N,self.N,k*178153+1031,power)
 def image(self):
  self.im.flush()
  return Image.frombuffer('RGB',(self.N,self.N),self.im.get_data(),'raw','BGRX',0,1)
def sheet(fn,times,name,n=4,w=295):
 im=Image.new('RGB',(w*n,w*((len(times)+n-1)//n)),'#333333')
 for i,t in enumerate(times):
  s=Canvas(2*w);fn(s,t)
  im.paste(s.image().resize((w,w), Image.Resampling.LANCZOS),(w*(i%n),w*(i//n)))
 im.save(name+'.jpg',quality=94)
def render(fn,name,count,samples=6,shutter=.42,noise=8):
 n=1080
 command=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr0','-r','30','-s:v','%dx%d'%(n,n),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vcodec','libx264','-preset','fast','-crf','13','-threads','1','-g','30','-movflags','+faststart',name+'.mp4']
 proc=subprocess.Popen(command,stdin=subprocess.PIPE)
 for k in range(count):
  for a in range(samples):
   t=((k+((a+.5)/samples-.5)*shutter)%count)/30
   cur=Canvas(n)
   fn(cur,t)
   if not a:
    frame=cur;dst=ca.Context(frame.im)
   else:
    dst.set_source_surface(cur.im);dst.paint_with_alpha(1/(a+1))
  frame.noise(k,noise)
  proc.stdin.write(frame.im.get_data())
  if k%20==0: print(k,flush=True)
 proc.stdin.close()
 assert not proc.wait()
if __name__=='__main__':
 a=Canvas(960)
 a.bg('d9c0fd')
 for i,ch in enumerate('0689WMWA.0I1'):
  st=['','','','','','cv03=1','cv04=2','','','ss12=1','',''][i]
  l=glyph(ch,[150,150,150,150,980,850,150,750,800,140,120,150][i],100,st)
  print(ch,l[1:])
  a.letter(l,134+270*(i%4),230+(i//4)*310,100 if i==8 else 225,'401829')
 a.image().save('shapes.png')
