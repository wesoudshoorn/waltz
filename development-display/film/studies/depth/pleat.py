from typekit import *
# Units inherited from the actual cap height. Bend through the four
# strokes and retain the two 0.88 shoulder radii in the girder's profile.
W=2840
H=1680
def lettering():
 # Hold cap height and tune the font's real width axis so both edges register.
 scale=1.4
 width=round(W*scale)
 height=round(H*scale)
 tex=ca.ImageSurface(ca.FORMAT_A8,width,height)
 pen=ca.Context(tex)
 pen.scale(scale,scale)
 pen.set_source_rgb(1,1,1)
 for text,cy in (('WALTZ',459),('WORK',1221)):
  low,high=80.,125.
  for i in range(15):
   axis=(low+high)/2
   p,w,a,top,bot=shape(text,940,axis,tr=-12)
   if w>3690:high=axis
   else:low=axis
  size=710
  pen.save()
  pen.translate(W/2,cy)
  pen.scale(size*.001,size*.001)
  pen.translate(-w/2-a,-500)
  pen.append_path(p);pen.fill()
  pen.restore()
  print(text,axis,w,flush=True)
 tex.flush()
 return np.frombuffer(tex.get_data(),np.uint8).copy().reshape(height,width)
tex=lettering()
def sample():
 path,width,left,b,z=shape('W',850,120)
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
engine=ct.CDLL('./ribbon.so').project
engine.argtypes=[v,ct.c_int,v,ct.c_int,ct.c_int,v,ct.c_int,ct.c_int]+[ct.c_float]*8
def draw(t,n):
 t=t%4.4
 turn=quint(t,.33,1.47)*(1-quint(t,3.01,4.04))
 f=turn+.023*sin((t-1.39)*37)*S(t,1.36,1.43)*(1-S(t,1.43,1.7))
 # Tour the profile with two independent camera rolls.
 pitch=.94*quint(t,.39,1.64)+(.5*pi-.94)*quint(t,1.54,2.23)
 pitch+=(pi-.5*pi-.53)*quint(t,2.57,3.64)+.53*quint(t,3.38,4.12)
 roll=-.44*quint(t,.29,1.23)*(1-quint(t,1.26,2.28))+.55*quint(t,2.51,3.41)*(1-quint(t,3.45,4.13))
 yaw=.48*quint(t,.30,1.21)*(1-quint(t,1.57,2.15))+.40*quint(t,2.58,3.22)*(1-quint(t,3.46,4.12))
 width=3190+420*sin(pi*f)-310*f-1270*quint(t,1.35,2.32)*(1-quint(t,2.52,3.3))
 # Shift to an orthographic proof of W, closing the last fragments of the long sides.
 ortho=quint(t,1.68,2.215)*(1-quint(t,2.53,2.92))
 d=7250/(1-.995*ortho)
 width*=1-.112*ortho
 width+=220*quint(t,3.36,3.76)*(1-quint(t,3.78,4.1))
 out=ca.ImageSurface(ca.FORMAT_RGB24,n,n)
 arr=np.frombuffer(out.get_data(),np.uint8)
 pts=bend(f)
 engine(arr.ctypes.data,n,pts.ctypes.data,len(pts),idx,tex.ctypes.data,tex.shape[1],tex.shape[0],pitch,yaw,roll,width,d,turn,t,H)
 out.mark_dirty()
 return out
if __name__=='__main__':
 if len(sys.argv)==1:sheet('pleat',[i*.22 for i in range(20)],draw,300,5)
 else:encode('pleat',132,draw,n=1620,sub=4,shutter=.48,noise=7)
