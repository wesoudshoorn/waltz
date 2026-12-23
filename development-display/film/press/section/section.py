from tools2 import *
# Nominal INP 280 section in mm, drawn as a diagram, not a fabrication model.
# Line/curve order corresponds to the actual cv09 contour of I, clockwise.
# The inner slopes, crotches and tip radii are simplified in the starting diagram.
i=L('I',820,100,f='cv09=1')
def data():
 a=[(-59.5,133),(-59.5,129,-58,128,-54,127),(-15.1,121.6),(-8.8,120.9,-5.05,117,-5.05,111.5),(-5.05,-111.5),(-5.05,-117,-8.8,-120.9,-15.1,-121.6),(-54,-127),(-58,-128,-59.5,-129,-59.5,-133),(-59.5,-140),(-59.5,-140,-59.5,-140,-59.5,-140)]
 a+= [(59.5,-140),(59.5,-140,59.5,-140,59.5,-140)]
 for p in a[:10]:
  a.append(tuple(-x for x in p))
 a+=[(-59.5,140),(-59.5,140,-59.5,140,-59.5,140)]
 dest=[((np.array(p).reshape(-1,2)-[372,500])*.28).ravel() for k,p in list(i[0])[:24]]
 return [np.asarray(arr) for arr in a],dest
source,dest=data()
def drawProfile(f):
 c=r.ctx
 # Ortho projection, two camera rotations. The section stays in focus.
 d=at(f,3,31,gain)
 theta=.79*(1-d);phi=.43*(1-d)
 scale=hi(2.16,2.69,d)
 m=at(f,49,72,gain)
 scale+=.37*m
 z=290
 X=np.array([cos(theta),sin(theta)*sin(phi)])*scale
 Y=np.array([0,cos(phi)])*scale
 Z=np.array([sin(theta),-cos(theta)*sin(phi)])*scale
 mid=np.array([540,540])-Z*z*.5
 def p(x,y,t=0):
  return mid+x*X+y*Y+t*Z
 # The far side of the beam is occluded by the front planes.
 if d<1:
  vals=[( -59.5,-140),(59.5,-140),(59.5,-127),(5.05,-119),(5.05,119),(59.5,127),(59.5,140),(-59.5,140),(-59.5,127),(-5.05,119),(-5.05,-119),(-59.5,-127)]
  poly([p(x,y,z) for x,y in vals],light,ink,3)
  for j in [6,5,8,4,3,2,1,0]:
   x,y=vals[j],vals[(j+1)%12]
   poly([p(*x),p(*x,z),p(*y,z),p(*y)],light if j!=3 else 'deded9',ink,3)
  if d<.94:
   a=1-at(f,9,21)
   line(p(5.05,0,5),p(5.05,0,z-4),2,hot,a,(24,8,3,8))
   tag('NP 28',50,69,a,0,h=46)

   line((49,110),(202,110),4,hot,a)
 if d>.05:
  A=at(f,16,30)*(1-at(f,44,58))
  B=at(f,23,36)*(1-at(f,45,55))
  lo=540-140*scale;hiY=1080-lo;lef=540-59.5*scale;rig=1080-lef
  for y in (lo,hiY):line((lef-155,y),(rig+185,y),2,ink,A*.64)
  for x in (lef,rig):line((x,43),(x,hiY+61),1.7,ink,B*.42)
  for l,j in [(lo,1),(hiY,-1)]:
   line((rig+117,l),(rig+117,l+j*300*A),2,ink,A)
   line((rig+105,l+12),(rig+129,l-12),4,ink,A)
  tag('280',rig+117,540,A,h=44)
  for x,j in [(lef,1),(rig,-1)]:
   line((x-16*j,88),(x+90*j*B,88),2,ink,B)
   line((x-11,99),(x+11,77),4,ink,B)
  tag('119',540,88,B,h=40)
  line((540,lo-46),(540,hiY+48),2,hot,A,(22,10,4,10))
  text('NP 28',lef-96,540,45,ink,650,100,A,.5,35,-pi/2)
 # Interpolate matched line and cubic commands. At m=1 the outline is
 # byte-for-byte the same sequence of control points as the font's I.
 c.new_path()
 for j,(a,b) in enumerate(zip(source,dest)):
  pts=(a*(1-m)+b*m).reshape(-1,2)
  if j==0:c.move_to(*p(*pts[0]))
  elif len(pts)==3:c.curve_to(*(v for point in pts for v in p(*point)))
  else:c.line_to(*p(*pts[0]))
 c.close_path()
 shape=c.copy_path()
 color(light);c.fill()
 c.save();c.append_path(shape);c.clip()
 for l in range(-660,1900,16):line((0,l),(1080,l-910),2.1,ink)
 pos=hi(1050,-60,at(f,40,60))
 rect(0,pos,1080,1140,hot)
 rect(0,hi(1070,-130,at(f,56,72)),1080,1270,ink)
 c.restore()
 c.append_path(shape);color(ink);c.set_line_width(max(.1,4*(1-at(f,56,71))));c.stroke()
def phrase(f):
 # Enter the phrase through its first letter, with the same advance as the font.
 s=L('TYPE',920,95,tr=-19)
 a=at(f,74,85,gain); b=at(f,87,97,gain)
 w=941;hs=w*1000/s[1]
 d=100+15*b
 words=L('IN',820,d,f='cv09=1',tr=-21); I=L('I',820,d,f='cv09=1')
 h=hi(856.8,hi(932,w*1000/words[1],b),a)
 cx=540-(words[1]-I[1])*.0005*h*a
 cy=540-(hs+20)*.5*b
 push=at(f,111,132,gain)
 move(hi(540,cx,0),540,zoom(1,39,push),0,hi(540,cx,at(f,111,124)),hi(540,cy,at(f,111,124)))
 draw(I,cx,cy,h,ink)
 n=L('N',820,d)
 nx=cx+(words[1]-n[1]+(n[1]-I[1])*.5)*.001*h
 draw(n,nx+(1-a)*800,cy,h,ink)
 if b>0:draw(s,540,cy+h*.5+20+hs/2+(1-b)*280,hs,hot)
 pop()
def scene(t):
 f=t*30;back(light)
 if f<=72:drawProfile(f)
 elif f<126:phrase(f)
 else:
  back(ink)
  a=at(f,126,144,punch)
  if a>0:
   move(540,540,zoom(64,1,a),0,hi(317.5,540,a),hi(632,540,a))
   back(light)
   drawProfile(0)
   pop()
   back(ink,1-at(f,126,131))
if __name__=='__main__':output(scene,'section',4.8,3,5)
