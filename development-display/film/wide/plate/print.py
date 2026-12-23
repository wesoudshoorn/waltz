"""Standalone artwork • run from film .build with film and film/press on PYTHONPATH."""
from screen import *
from opening import support_roll
import rollerfilm as mill
from section.section import source
from pathlib import Path
from math import ceil
import re
from PIL import Image
OUT=Path(__file__).resolve().parent
W,H=1920,1080
def dashed(x,y,u,v,c=light,sw=1,a=.45,d=(10,8,2,8)):line((x,y),(u,v),sw,c,a,d)
def stroke(pts,col=light,sw=1,a=1):
 c=r.ctx
 c.new_path();c.move_to(*pts[0])
 for pt in pts[1:]:c.line_to(*pt)
 color(col,a);c.set_line_width(sw);c.stroke()
def hatch(path,fill=light,pen=ink,gap=8,sw=1.2,direction=1):
 c=r.ctx;c.new_path();c.append_path(path)
 x,y,u,v=c.path_extents()
 c.save()
 if fill:
  color(fill);c.fill_preserve()
 c.clip();c.new_path()
 d=v-y
 for n in np.arange(x-d,u+d,gap):
  c.move_to(n,y)
  c.line_to(n+direction*d,v)
 c.set_line_width(sw);color(pen);c.stroke();c.restore()
def dim_h(x1,x2,y,t,h=19,dy=-35,sw=1.4):
 line((x1-13,y),(x2+13,y),sw,light)
 for x in (x1,x2):
  line((x-11,y+11),(x+11,y-11),3,light)
 q=L(t,620,100,tr=38)
 w=q[1]*h/1000
 rect((x1+x2-w)/2-10,y-h/2-4,w+20,h+8,ink)
 draw(q,(x1+x2)/2,y,h,light)
def dim_v(x,y1,y2,t):
 move(x,y2,1,-pi/2)
 dim_h(0,y2-y1,0,t,21)
 pop()
def arrow(u,v,rotation=0,c=light,s=1):
 move(u,v,s,rotation)
 poly([(0,0),(-21,-3.5),(-21,3.5)],c,c,1)
 pop()
def covector(x,y,rad):
 r.cross(x,y,rad,light,1.4)
def shaft():
 q=L('HUTA KRÓL. NP 28',700,83,tr=5,f='ss11=1')
 tmp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 tmp.set_tolerance(.4);tmp.append_path(q[0]);contours=[]
 for op,pt in tmp.copy_path_flat():
  if op==ca.PATH_CLOSE_PATH:
   if len(poly)>2:contours.append(np.array(poly))
   continue
  if op==ca.PATH_MOVE_TO:poly=[]
  x,y=pt
  p=((x-q[2])*313/q[1],(y-500)*313/q[1]+4)
  if poly:
   a,b=poly[-1]
   n=ceil(abs(p[0]-a)/1.45)
   poly.extend([(a+(p[0]-a)*i/n,b+(p[1]-b)*i/n) for i in range(1,n)])
  poly.append(p)
 return q,contours
q,paths=shaft()
def ticks(X,Y,rotation,direction):
 move(X,Y)
 c=r.ctx
 c.scale(1,mill.PROJ);c.rotate(rotation)
 for major in [0,1]:
  a=7.5 if major else 3.2
  c.new_path()
  for n in range(120):
   if (n%5==0)!=major:continue
   t=n*tau/120
   c.move_to(145*cos(t),145*sin(t));c.line_to((145+a)*cos(t),(145+a)*sin(t))
  c.set_line_width(1.35 if major else .73)
  color(light)
  c.stroke()
 for a0 in [0,pi]:
  a1=a0+pi*.33
  radius=91
  c.new_path()
  c.arc(0,0,radius,a0,a1)
  color(light);c.set_line_width(1.4);c.stroke()
  a=a0 if direction==-1 else a1
  arrow(radius*cos(a),radius*sin(a),a+pi/2*direction,light,.59)
 pop()
def rolls(d):
 s=1.55
 move(344,540,s,cx=0,cy=9)
 d=d%mill.PITCH
 c=r.ctx
 mill.INK=ink;mill.PAPER=light;mill.HOT=hot
 support_roll(mill.R,23,d-270)
 ticks(0,21+176*mill.PROJ+77+23,.28+(d-200)/mill.R,1)
 for i in range(3):
  move(247+i*114,0)
  support_roll(44,34,d-270+i*173)
  pop()
 end=540
 rect(-228,-77,end+228,175,hot)
 rect(-228,77,end+228,21,ink)
 crop(-228,77,end+228,21)
 c.new_path()
 for xx in range(-251,end+25,8):
  c.move_to(xx,77);c.line_to(xx+21,98)
 c.set_line_width(.8);color(hot);c.stroke()
 pop()
 line((-228,77),(end,77),1.3,hot)
 line((-228,98),(end,98),1.3,hot)
 poly([(-228,-88),(-56,-88),(0,-76),(-228,-76)],hot,hot,1)
 for i in range(2):
  x=-213+i*17
  stroke([(x,-9),(x+8,0),(x,9)],ink,2.7)
 crop(0,-77,end,154)
 for origin in (d-mill.PITCH,d):
  draw(q,origin,4,313000/q[1],ink,align=0)
 pop()
 mill._roller(r,True,d,paths)
 ticks(0,-176*mill.PROJ+77,5.45-(d-200)/mill.R,-1)
 pop()
def profile(cx,cy,h):
 move(cx,cy,h/280)
 c=r.ctx;c.new_path()
 for n,coords in enumerate(source):
  if n==0:c.move_to(*coords)
  elif len(coords)==2:c.line_to(*coords)
  else:c.curve_to(*coords)
 c.close_path();path=c.copy_path();pop()
 move(cx,cy,h/280)
 hatch(path,ink,hot,3,0.75)
 c.append_path(path);color(hot);c.set_line_width(.84);c.stroke()
 pop()
def letter():
 x=1498;h=740;y=540;y0=y-h/2;y1=y+h/2
 q=L('I',820,100,f='cv09=1')
 w=q[1]/1000*h
 z=h*119/280/2
 for xx in [x-z,x+z]:
  line((xx,y0+10),(xx,y0-107),1,light,.51)
  line((xx,y1+30),(xx,y1-65),1,light,.51)
 for yy in [y0,y1]:
  line((x-w/2-64,yy),(x+w/2+120,yy),1,light,.59)
  line((x-w/2-24,yy),(x-w/2+10,yy),3,light)
  line((x+w/2+24,yy),(x+w/2-10,yy),3,light)
 for xx in [x-w/2,x+w/2]:
  line((xx,y0-45),(xx,y0+185),1,light,.6)
  line((xx,y1+45),(xx,y1-185),1,light,.6)
 dim_h(x-z,x+z,y0-70,'119 MM',21)
 dim_v(1810,y0,y1,'280 MM')
 draw(q,x,y,h,light)
 profile(x,y,h)
 dashed(x,y0-32,x,y1+36,light,1.5,.77)
def work(d=200):
 r.ctx.set_line_join(ca.LINE_JOIN_MITER)
 back(ink)
 for x in [49,1871]:
  for y in [52,1028]:covector(x,y,12)
 x=1181
 dashed(x,350,x,733,light,1.4,.8)
 line((x,407),(1325,170),1.4,light,.57)
 line((x,678),(1325,910),1.4,light,.57)
 dashed(1080,540,1835,540,light,1.25,.69)
 rolls(d)
 letter()
 # leader
 stroke([(441,158),(547,52),(655,52)],light,1.4)
 stroke([(441,158),(482,117)],ink,1.4)
 circ(441,158,5,hot)
 text('REVERSED CUT',683,52,21,light,490,al=0,tr=30)
 stroke([(992,585),(992,793),(946,839),(914,839)],light,1.4)
 stroke([(992,585),(992,646)],ink,1.4)
 circ(992,585,5,ink)
 text('RAISED LETTERS',683,839,21,light,490,al=0,tr=30)
 # Reproduce the final frame: Classic W, 60-unit WA tuck and the
 # square countermark flush with the Z and the baseline of WORK.
 left,h=681,112
 def classic(word):return L(word,940,100,tr=-12,f='cv04=1')
 waltz,work=classic('WALTZ'),classic('WORK')
 right=left+(waltz[1]-60)*h/1000
 edge=(right-left-work[1]*h/1000)*.83
 draw(classic('W'),left,176,h,light,align=0)
 draw(classic('ALTZ'),right,176,h,light,align=1)
 draw(work,left,300,h,light,align=0)
 setlogo(right-edge/2,300+h/2-edge/2,edge,1,hot)
 text('CHORZÓW',681,981,23,light,485,al=0,tr=48)
 text('HUTA KRÓLEWSKA',681,922,40,light,816,al=0,tr=5)
 text('NORMALPROFIL 28',1498,981,23,light,485,al=.5,tr=48)
def optimise(svg):
 p=svg.read_text()
 # Keep the transforms intact. Curve coordinates need only hundredths
 # of a pixel given the artboard size and intended output scale.
 def shortened(m):
  def norm(number):return str(round(float(number[0]),2)).removesuffix('.0')
  d=re.sub(r'-?\d+\.\d+',norm,m[1])
  return ' d="'+re.sub(r' *([MLCZ]) *',r'\1',d)+'"'
 p=re.sub(' d="([^"]+)"',shortened,p)
 p=p.replace('<defs>','<title>Waltz Work · Normalprofil 28</title>\n<desc>A rolling mill prints Huta Król. NP 28 on steel. A drawing of the cross-section fits inside the barred I from Waltz Work Display.</desc>\n<defs>')
 p=re.sub(r'rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)',lambda m:'#'+''.join('%02x'%round(float(k)*2.55) for k in m.groups()),p)
 svg.write_text(p)
def render(fn):
 with ca.SVGSurface(str(OUT/(fn+'.svg')),W,H) as surf:
  surf.set_document_unit(ca.SVG_UNIT_PX)
  r.ctx=ca.Context(surf);work();surf.flush()
 optimise(OUT/(fn+'.svg'))
 surf=ca.ImageSurface(ca.FORMAT_RGB24,W*2,H*2);r.ctx=ca.Context(surf);r.ctx.scale(2,2);work()
 surf.flush()
 im=Image.frombuffer("RGB",(W*2,H*2),surf.get_data(),"raw","BGRX",0,1)
 im.save(OUT/(fn+'.jpg'),quality=96,subsampling=0)
 im.resize((W,H),Image.Resampling.LANCZOS).save(OUT/'proof.jpg',quality=96,subsampling=0)
 im.resize((1280,720),Image.Resampling.LANCZOS).save(OUT/'s.jpg',quality=96,subsampling=0)
if __name__=='__main__':render('Waltz-Work-NP28')
