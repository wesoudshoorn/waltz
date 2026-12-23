"""Fold • single-width storyboard study.

Run from this folder with the film directory and its press subdirectory on
PYTHONPATH. Prepare history/ and raw.so as for press/fold. The rasterizer
compiles automatically with g++ on first use.

  /usr/bin/python3 fold.py proof    # fold.jpg
  /usr/bin/python3 fold.py stills   # fold-{a,b,c}.webp
  /usr/bin/python3 fold.py          # silent, 4.8s, 30fps H.264 master

Both lines are composed in Waltz Work Display 0.88 at wght 940 and wdth 100.
The W path defines the cross section, both lockup glyphs and the moving W.
The tilt is a camera rotation. No secondary contours or horizontal scaling.
"""
from motor import *
import ctypes as ct
from pathlib import Path
src=Path(__file__).with_name("profile.cpp")
if not Path("profile_v2.so").exists() or src.stat().st_mtime>Path("profile_v2.so").stat().st_mtime:
 subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-march=native','-fPIC','-shared',str(src),'-o','profile_v2.so'],check=True)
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
# All glyphs share one instance. The reference lockup is rendered at
# 256 px cap height, 276 px baseline separation, and one common left edge.
weight,axis,spacing=940,100,-12
variant=globals().get('w_feature','')
rigid=L('W',weight,axis,tr=spacing,f=variant)
letters=[L(word,weight,axis,tr=spacing,f=variant) for word in ('WALTZ','WORK')]
def tail(row):
 # Keep shaped advances and kerning while reusing the same exact W path
 # for every draw. Both lines and the camera hand-off share this geometry.
 path,*metrics=row
 whole=list(path)
 lead=list(rigid[0])[:-1]
 assert whole[:len(lead)]==lead
 temp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 for code,pts in whole[len(lead):]:
  (temp.move_to,temp.line_to,temp.curve_to,temp.close_path)[code](*pts)
 return (temp.copy_path(),*metrics)
# The splayed W has more air beside A. A print-only pair adjustment
# is shared by the folding texture and the perfectly flat end frame.
def tuck(row,units):
 if not units:return row
 path,w,a,top,bot=tail(row)
 pen=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 pen.append_path(rigid[0]);pen.save();pen.translate(-units,0)
 pen.append_path(path);pen.restore()
 return (pen.copy_path(),w-units,a,top,bot)
letters[0]=tuck(letters[0],globals().get('wa_tuck',0))
tails=[tail(row) for row in letters]
camera=2930
scale=1080/camera
Wheight=256.
advance=276.
rows=(540-advance/2,540+advance/2)
unit=Wheight/1000
left=540-unit*letters[0][1]/2
Wcx=left+unit*rigid[1]/2
Wcy=rows[0]
maxsize=918.
def lettering():
 # Generate the two inked lines at 4 samples per display pixel.
 factor=1.5
 width=round(W*factor)
 height=round(H*factor)
 tex=ca.ImageSurface(ca.FORMAT_A8,width,height)
 pen=ca.Context(tex)
 pen.translate(width/2,height/2)
 pen.scale(factor/scale,factor/scale)
 pen.set_source_rgb(1,1,1)
 for (path,w,a,top,bot),cy in zip(letters,rows):
  pen.save()
  pen.translate(left-540,cy-540)
  pen.scale(unit,unit)
  pen.translate(-a,-500)
  pen.append_path(path);pen.fill()
  pen.restore()
 tex.flush()
 return np.frombuffer(tex.get_data(),np.uint8).copy().reshape(height,width)
tex=lettering()
def sample():
 path,width,left,b,z=rigid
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
engine=ct.CDLL('./profile_v2.so').project
engine.argtypes=[v,ct.c_int,v,ct.c_int,ct.c_int,v,ct.c_int,ct.c_int]+[ct.c_float]*8+[ct.c_int]
def card(frame):
 for row,cy in zip(tails,rows):
  draw(rigid,Wcx,cy,Wheight,paper)
  draw(row,left,cy,Wheight,paper,align=0)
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
 width=mix(camera-460*q+320*sin(pi*p)+130*step(frame,24,30)*(1-step(frame,30,37)),1080*1000/maxsize,c)+230*sin(pi*c)
 d=8300/(.00024+step(frame,24,39)*(1-step(frame,45,60)))
 base=ca.ImageSurface(ca.FORMAT_RGB24,n,n)
 arr=np.frombuffer(base.get_data(),np.uint8)
 pts=bend(q)
 engine(arr.ctypes.data,n,pts.ctypes.data,len(pts),idx,tex.ctypes.data,tex.shape[1],tex.shape[0],pitch,yaw,roll,width,d,q,14/scale*(1-step(frame,26,37)),H,0)
 base.mark_dirty()
 c=r.ctx
 # Subtle follow keeps the near end optically centred as it rolls over.
 follow=step(frame,32,39)*(1-step(frame,51,60))
 c.save();c.translate(26*follow,-15*follow);c.scale(1080/n,1080/n);c.set_source_surface(base);c.paint();c.restore()

def recede(frame):
 # Arc towards the W shoulder, then put the same W in WALTZ.
 up=step(frame,69,88)
 out=step(frame,90,120)
 peak=2130
 peakx,peaky=878,805
 size=maxsize*math.exp(math.log(peak/maxsize)*up)
 size=size*math.exp(math.log(Wheight/peak)*out)
 x=mix(mix(540,peakx,up),Wcx,out)
 y=mix(mix(540,peaky,up),Wcy,out)
 rot=-.26*up*(1-out)
 if frame>90:
  move(x,y,size/Wheight,rot,Wcx,Wcy)
  draw(rigid,Wcx,rows[1],Wheight,paper)
  draw(tails[1],left,rows[1],Wheight,paper,align=0)
  draw(tails[0],left,Wcy,Wheight,paper,align=0)
  pop()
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
 back(ink)
 if f<24:card(f)
 elif f>=133:card(0)
 elif f<60:fold(f)
 else:recede(f)
def stills():
 # Sample unblurred shutter centres for the storyboard. Avoid codec and
 # temporal blur on the single-frame study of each facet.
 for name,frame in [('a',51),('b',65),('c',138)]:
  v=make(animate,frame/30,1080)
  im=Image.frombuffer('RGB',(1080,1080),v.get_data(),'raw','BGRX',0,1).copy()
  if name=='c':
   px=np.asarray(im)
   assert np.array_equal(px[274:530,45:315],px[550:806,45:315])
  im.save('fold-'+name+'.webp',lossless=True,method=6)

if __name__=="__main__":
 if len(sys.argv)>1 and sys.argv[1]=='stills':stills()
 else:output(animate,'fold',4.8,3,11,.375)
