"""Fold. Load with the main film module directory and the press directory on PYTHONPATH."""
from motor import *
import ctypes as ct
from pathlib import Path
src=Path(__file__).with_name("profile.cpp")
if not Path("profile.so").exists() or src.stat().st_mtime>Path("profile.so").stat().st_mtime:
 subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-march=native','-fPIC','-shared',str(src),'-o','profile.so'],check=True)
ink='10110f'
paper='f6f5ef'
hot='ff602a'
def step(x,a,b):
 k=clamp((x-a)/(b-a))
 return k**3*(10+k*(-15+6*k))
def expo(x,a,b):
 p=clamp((x-a)/(b-a))
 return 1-(1-p*p)**4
# Units inherited from the actual cap height. Bend through the four
# strokes and retain the two 0.88 shoulder radii in the girder's profile.
W=2840
H=1680
def lettering():
 # Hold cap height and tune the font's real width axis so both edges register.
 scale=1.5
 width=round(W*scale)
 height=round(H*scale)
 tex=ca.ImageSurface(ca.FORMAT_A8,width,height)
 pen=ca.Context(tex)
 pen.scale(scale,scale)
 pen.set_source_rgb(1,1,1)
 for text,cy in (('WALTZ',459),('WORK',1221)):
  low,high=80.,120.
  for i in range(15):
   axis=(low+high)/2
   p,w,a,top,bot=L(text,940,axis,tr=-12)
   if w>3745.078:high=axis
   else:low=axis
  size=710
  pen.save()
  pen.translate(W/2,cy)
  pen.scale(size*.001,size*.001)
  pen.translate(-w/2-a,-500)
  pen.append_path(p);pen.fill()
  pen.restore()
  letters.append((p,w,a,top,bot))
 tex.flush()
 return np.frombuffer(tex.get_data(),np.uint8).copy().reshape(height,width)
letters=[]
tex=lettering()
def sample():
 path,width,left,b,z=L('W',940,120)
 points=[]
 def append(i,t,x,z):
  points.append([i,t,x-left-width/2,z-500])
 for i,(k,pts) in enumerate(path):
  if k==0:
   x,z=pts
   if i:break
   append(i,1,x,z)
  if k==1:
   x,z=pts
   append(i,1,x,z)
  if k==2:
   x1,z1,x2,z2,x3,z3=pts
   for a in range(1,11):
    t=a/10;r=1-t
    append(i,t,r*r*r*x+3*r*r*t*x1+3*r*t*t*x2+t**3*x3,r*r*r*z+3*r*r*t*z1+3*r*t*t*z2+t**3*z3)
   x,z=x3,z3
 # Split at the horizontal cap centres. Clockwise in the x-z section.
 start=next(i for i,p in enumerate(points) if p[0]==24)
 pts=np.array(points[start:]+points[1:start],np.float64)
 index=next(i for i,p in enumerate(pts) if p[0]==10)
 split=lambda i,t:np.argmin(abs(pts[:,0]-i)*20+abs(pts[:,1]-t))
 # The unrolled neutral line is parameterized by stroke length on each side.
 uv=np.zeros(len(pts))
 for ends in [[0,split(1,.5),split(4,1),split(7,.5),index-1],[len(pts)-1,split(20,1),split(17,.5),split(14,1),index]]:
  for i,(j,k) in enumerate(zip(ends,ends[1:])):
   ran=np.arange(j,k+(1 if k>j else -1),1 if k>j else -1)
   s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[ran,2:],axis=0),axis=1))]
   xx=[-W/2,-646,0,646,W/2]
   uv[ran]=mix(xx[i],xx[i+1],s/s[-1])
 # Fix centre junction and valleys exactly at half the connecting shoulders.
 return pts[:,2:].copy(),uv,index
folded,x0,idx=sample()
z0=np.where(np.arange(len(folded))<idx,-84.,84.)
def bend(f):
 x=mix(x0,folded[:,0],f)
 z=mix(z0,folded[:,1],f)
 # Preserve the length of each virtual spine on the four approach arcs.
 ax=np.abs(x0)
 inside=np.minimum(646.,ax)
 outside=np.maximum(0.,ax-646)
 alpha=.91
 beta=1.534
 x+=np.sign(x0)*(inside*(cos(alpha*f)-mix(1,cos(alpha),f))+outside*(cos(beta*f)-mix(1,cos(beta),f)))
 z+=(inside-323)*(sin(alpha*f)-sin(alpha)*f)-outside*(sin(beta*f)-sin(beta)*f)
 # One UV island per face, one trim island on either end.
 return np.ascontiguousarray(np.stack((x,z,(x0/W)+.5),axis=-1),np.float32)
v=ct.c_void_p
engine=ct.CDLL('./profile.so').project
engine.argtypes=[v,ct.c_int,v,ct.c_int,ct.c_int,v,ct.c_int,ct.c_int]+[ct.c_float]*8
rigid=L('W',940,120)
maxsize=840.
camera=2930
scale=1080/camera
Wcx=540-(letters[1][1]-rigid[1])*.5*.71*scale
Wcy=540+(1221-H*.5)*scale
Wheight=710*scale
def card(frame):
 for i,(q,cy) in enumerate(zip(letters,[459,1221])):
  draw(q,540,540+(cy-H*.5)*scale,Wheight,paper)
 if frame>10:
  rect(540-W*.5*scale,540+H*.5*scale-14,W*scale*expo(frame,10,23.95),14,hot)

def fold(frame):
 # The two lock kinks at 36 and 48 obey the same beat as the sheet.
 n=r.canvas.get_width()*2
 q=step(frame,24,48)
 p=step(frame,24,44)
 pitch=1.07*step(frame,24,44)+(pi/2-1.07)*step(frame,44,60)
 roll=-.53*step(frame,24,42)*(1-step(frame,43,60))
 yaw=.47*step(frame,24,42)*(1-step(frame,45,60))
 c=step(frame,41,60)
 width=mix(camera-460*q+210*sin(pi*p),1080*1000/maxsize,c)
 d=8300/(.00024+step(frame,24,39)*(1-step(frame,45,60)))
 base=ca.ImageSurface(ca.FORMAT_RGB24,n,n)
 arr=np.frombuffer(base.get_data(),np.uint8)
 pts=bend(q)
 engine(arr.ctypes.data,n,pts.ctypes.data,len(pts),idx,tex.ctypes.data,tex.shape[1],tex.shape[0],pitch,yaw,roll,width,d,q,14/scale*(1-step(frame,26,37)),H)
 base.mark_dirty()
 c=r.ctx
 c.save();c.scale(1080/n,1080/n);c.set_source_surface(base);c.paint();c.restore()

def recede(frame):
 # Tilt into the top of the W plateau, then pull back to the precise
 # typographic origin of WORK. Three actual W outlines trail the move.
 up=expo(frame,69,86)
 out=step(frame,93,120)
 peak=3200
 peakx,peaky=620,1360
 size=maxsize*math.exp(math.log(peak/maxsize)*up)
 size=size*math.exp(math.log(Wheight/peak)*out)
 x=mix(mix(540,peakx,up),Wcx,out)
 y=mix(mix(540,peaky,up),Wcy,out)
 rot=-.31*up*(1-out)
 back(ink)
 if frame>93:
  # Each outline arrives along the same path with decreasing delay.
  # White seams collect just inside each W, then close like the walls
  # of a paper accordion before the neighbouring letters grow visible.
  for i in range(3,0,-1):
   a=out - .048*i*sin(pi*out)
   ht=peak*math.exp(math.log(Wheight/peak)*a)
   px=mix(peakx,Wcx,a)
   py=mix(peaky,Wcy,a)
   if a<.988 and frame<116:
    draw(rigid,px,py,ht,paper,sw=10*(1-step(frame,108,116)),angle=-.31*(1-a))
  # Resolve into the exact original composition as a continuous camera move.
  move(x,y,size/Wheight,rot,Wcx,Wcy)
  gap=515*(1-step(frame,105,119))
  draw(letters[0],540,1080-Wcy-gap*.55,Wheight,paper)
  crop(Wcx+rigid[1]*.0005*Wheight+gap+3,0,1100,1080)
  draw(letters[1],540+gap,Wcy,Wheight,paper)
  pop()
  pop()
 # Colour travels through the W's four strokes under one clean mask.
 if frame<126:
  draw(rigid,x,y,size,hot,angle=rot)
 else:
  pen=r.ctx
  draw(rigid,x,y,size,paper,mode='path')
  split=Wcx+Wheight*(1.2*step(frame,126,133)-.6)
  gradient=ca.LinearGradient(split-.4,0,split+.4,0)
  gradient.add_color_stop_rgb(0,*r.val(paper))
  gradient.add_color_stop_rgb(1,*r.val(hot))
  pen.set_source(gradient);pen.fill()

def animate(t):
 f=(t*30)%144
 # Short exposure on the fine contour echoes. Longer exposure through
 # the heavy rotation. Leave the beat centres themselves unchanged.
 key=round(f)
 iris=1-.75*step(key,93,99)+.47*step(key,110,116)+.28*step(key,117,120)
 f=key+iris*(f-key)
 back(ink)
 if f<24:card(f)
 elif f>=133:card(0)
 elif f<60:fold(f)
 else:recede(f)
if __name__=="__main__":output(animate,'fold',4.8,3,11,.375)
