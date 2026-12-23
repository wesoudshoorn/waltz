import cairo as ca
import os,sys,re,time,subprocess,json,math,random
import ctypes as ct
from math import sqrt,exp,pi,sin,cos,log,floor,tau
from functools import lru_cache
from pathlib import Path
import numpy as np
import faces
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
root=Path(__file__).resolve().parents[2]/'dist'
man=json.load(open('history/manifest.json'))
refs={r['id']:r for r in json.load(open('history/registrations.json'))}
raw=ct.CDLL('./raw.so')
raw.outline.argtypes=[ct.c_void_p,ct.c_uint,ct.c_void_p]
raw.grain.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_uint,ct.c_int]
buf=(ct.c_float*78000)()
font=[faces.Font(r['path']) for r in man]
black='101110';white='F7F5EB';orange='ff530e';bright='ff6421';silver='a19f96'
R=1920;H=1080;fps=30
def clamp(u):return min(1.,max(0.,u))
def sm(u):u=clamp(u);return u*u*(3-2*u)
def ease(u):
 u=clamp(u)
 return 16*u**5 if u<.5 else 1-(-2*u+2)**5/2
def ramp(u):return 1-(1-clamp(u))**4
def at(t,a,b,fn=sm):return fn((t-a)/(b-a))
def mix(x,y,u):return x+(y-x)*u
def trans(t,a,b):return clamp((t-a)/(b-a))
def pulse(t):return (1-cos(t*tau))/2
def kick(t,p=.5):return exp(-13*(t%p))
def val(c):return tuple(i/255 for i in bytes.fromhex(c)) if isinstance(c,str) else c
def blend(c,d,u):return tuple(mix(a,b,clamp(u)) for a,b in zip(val(c),val(d)))
def color(c,a=1):ctx.set_source_rgba(*val(c),clamp(a))
def rect(x,y,w,h,c,a=1):
 ctx.new_path();ctx.rectangle(x,y,w,h);color(c,a);ctx.fill()
def clip(x,y,w,h):
 ctx.new_path();ctx.rectangle(x,y,w,h);ctx.clip()
def back(c,a=1):color(c,a);ctx.paint()
def circ(x,y,r,c,sw=0,a=1):
 ctx.new_path();ctx.arc(x,y,r,0,tau);color(c,a)
 if sw:ctx.set_line_width(sw);ctx.stroke()
 else:ctx.fill()
def cross(x,y,r=12,c=white,sw=2,a=1):
 rect(x-r,y-sw/2,r*2,sw,c,a);rect(x-sw/2,y-r,sw,r*2,c,a)
def init(w):
 global canvas,ctx,scale
 scale=w/R
 canvas=ca.ImageSurface(ca.FORMAT_RGB24,w,round(H*scale))
 ctx=ca.Context(canvas);ctx.scale(scale,scale);ctx.set_line_join(ca.LINE_JOIN_ROUND)
def measure(p):
 temp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 temp.append_path(p)
 return temp.path_extents()
@lru_cache(1800)
def shape(text,w=550,d=100,v=11,feat='',rnd=50,bar=0,sl=0,hand=0,tr=0):
 f=font[v];ft=faces.args_list(feat)
 loc=dict(wght=w,wdth=d,RNDS=rnd,XBAR=bar,slnt=sl,HAND=hand)
 run=f.shape(text,loc,ft)
 t=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 x=0
 for g in run:
  if not g.name:raise ValueError((v,text,g))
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
def L(txt,w=550,d=100,v=11,f='',rn=50,xb=0,s=0,hd=0,tr=0):
 return shape(txt,round(w,1),round(d,2),v,f,round(rn,1),round(xb,1),round(s,2),round(hd,2),round(tr,2))
def draw(a,x,y,h,c=white,sw=0,alpha=1,align=.5,angle=0,mode='',dash=0):
 p,w,left,b,bt=a
 ctx.save();ctx.translate(x,y)
 if angle:ctx.rotate(angle)
 ctx.scale(h/1000,h/1000);ctx.translate(-left-w*align,-500)
 ctx.new_path();ctx.append_path(p);color(c,alpha)
 if mode=='path':
  ctx.restore();return
 if sw:
  ctx.set_line_width(sw*1000/h)
  if dash:ctx.set_dash([dash,100000])
  ctx.stroke()
 else:ctx.fill()
 ctx.restore()
def txt(s,x,y,h,c=white,w=550,d=100,sw=0,a=1,align=.5,angle=0,fit=0,**kw):
 q=L(s,w,d,**kw);h=min(h,fit*1000/q[1]) if fit else h
 draw(q,x,y,h,c,sw,a,align,angle)
 return q[1]*h/1000
def tag(s,x,y,h=22,c=white,align=.5,a=1,w=590,tr=55):return txt(s,x,y,h,c,w,97,0,a,align,tr=tr)
def svgpath(d):
 z=re.findall(r'[MLQCZ]|-?\d+(?:\.\d+)?',d);j=0
 p=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 while j<len(z):
  a=z[j];j+=1
  if a=='M':p.move_to(*map(float,z[j:j+2]));j+=2
  if a=='L':p.line_to(*map(float,z[j:j+2]));j+=2
  if a=='Q':
   x,y=p.get_current_point();u,v,i,k=map(float,z[j:j+4]);j+=4
   p.curve_to((x+2*u)/3,(y+2*v)/3,(i+2*u)/3,(k+2*v)/3,i,k)
  if a=='C':p.curve_to(*map(float,z[j:j+6]));j+=6
  if a=='Z':p.close_path()
 return p.copy_path()
logo=svgpath(re.findall('d="(M[^"]+)"',(root/'mill.svg').read_text())[0])
def seal(x,y,h,c=orange,angle=0,a=1):
 ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(h/144,h/144)
 circ(0,0,69,c,5,a)
 ctx.translate(-56.5,-29.12371134);ctx.scale(.5824742268,.5824742268)
 ctx.append_path(logo);ctx.translate(99.5,0);ctx.append_path(logo)
 color(c,a);ctx.fill();ctx.restore()
def imgC(im):
 p=np.array(im.convert('RGBA'))[:,:,[2,1,0,3]].copy()
 return ca.ImageSurface.create_for_data(p,ca.FORMAT_RGB24,im.width,im.height)
@lru_cache(8)
def pic(name):
 if name not in refs:return imgC(Image.open(name))
 im=Image.open(refs[name]['photo']).convert('L')
 if name=='np28':
  im=im.filter(ImageFilter.UnsharpMask(9,235,1))
  im=im.point(lambda u:(u-129)*1.55+99)
 else:
  im=ImageOps.autocontrast(im.filter(ImageFilter.UnsharpMask(6,170,1)),cutoff=(1,1))
 im=ImageOps.colorize(im,(9,10,9),(246,244,235))
 return imgC(im)
@lru_cache(None)
def refpaths(name):
 return [(p['x'],p['y'],p['scale'],svgpath(p['d'])) for p in refs[name]['paths']]
def photo(name,px,py,zoom,x=960,y=540,a=1,outline=0,col=orange,weight=2,rot=0,sel=None):
 im=pic(name)
 ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(zoom,zoom);ctx.translate(-px,-py)
 if a>0:
  ctx.set_source_surface(im,0,0);pat=ctx.get_source();pat.set_filter(ca.FILTER_BILINEAR);pat.set_extend(ca.EXTEND_PAD)
  ctx.paint_with_alpha(clamp(a))
 if outline>0:
  for i,(u,v,s,p) in enumerate(refpaths(name)):
   if sel!=None and i not in sel:continue
   ctx.save();ctx.translate(u,v);ctx.scale(s,s);ctx.append_path(p);color(col,outline)
   if weight:ctx.set_line_width(weight/(zoom*s));ctx.stroke()
   else:ctx.fill()
   ctx.restore()
 ctx.restore()
def centerline(x,y,c,a=1):
 cross(x,y,22,c,2,a)
def margins(s1,s2,c=white,y=1014,a=1):
 tag(s1,61,y,22,c,0,a);tag(s2,1859,y,22,c,1,a)
def frame(t,w=1920):
 init(w)
 compose(t)
 canvas.flush()
 data=np.frombuffer(canvas.get_data(),dtype=np.uint8)
 raw.grain(data.ctypes.data,w,canvas.get_height(),round(t*fps)*13252+2026,11)
 return data.tobytes()
def plant(t):
 # Own little registration mark, picked up again at the end.
 back(black)
 if metalframe is not None:
  im=ca.ImageSurface.create_for_data(metalframe,ca.FORMAT_RGB24,1920,1080)
  ctx.set_source_surface(im,0,0);ctx.paint()
 if t<2:
  sc=at(t,0,.4,ramp)
  a=1-at(t,1.6,1.93)
  shade=ca.LinearGradient(0,0,0,365);shade.add_color_stop_rgba(0,0,0,0,.76*a);shade.add_color_stop_rgba(1,0,0,0,0);ctx.set_source(shade);ctx.paint()
  seal(118,119,113,orange,-.65*(1-sc),a)
  tag('WALTZ WORK',200,104,30,white,0,a,820,10)
  tag('DISPLAY',201,141,18,white,0,a,480,90)
 else:
  back(black,.06)
  grade=ca.LinearGradient(0,590,0,1080)
  grade.add_color_stop_rgba(0,0,0,0,0);grade.add_color_stop_rgba(1,0,0,0,.72)
  ctx.set_source(grade);ctx.paint()
  ctx.save();clip(20,748,1880,270)
  a=at(t,2,2.38,ramp)
  txt('ROOTED IN',75,804+193*(1-a),65,white,510,97,align=0)
  q=at(t,2.29,2.72,ramp)
  txt('METALLURGY',70,940+174*(1-q),144,white,940,98,align=0)
  ctx.restore()
def source(t):
 # A sliding aperture isolates the letters on the web.
 back(black)
 if t<6:
  d=t-4;u=at(d,0,1.42,ramp);k=at(d,1.50,2,ease)
  h=350+230*ramp(d*2)+520*k
  ctx.save();clip(0,540-h/2,1920,h)
  photo('np28',1330-u*400-d*20-188*k,495,1.54-.24*u+.83*k,a=.8,outline=at(d,.40,.80)*.95,weight=3.5)
  # reveal the tracing in a second sweep
  ctx.save();clip(0,0,1920*at(d,.64,1.58),1080);photo('np28',1330-u*400-d*20-188*k,495,1.54-.24*u+.83*k,a=0,outline=.79,weight=0);ctx.restore()
  ctx.restore()
  os=h/2
  tag('HUTA KRÓLEWSKA',65,540-os-65,27,white,0)
  tag('CHORZÓW',1855,540-os-65,27,white,1)
  tag('NORMALPROFIL',65,540+os+66,25,white,0)
  txt('28',1855,540+os+120,154,orange,850,94,align=1)
  for z in [60,960,1860]:
   rect(z-1,540-os-13,2,25,orange);rect(z-1,540+os-13,2,25,orange)
 elif t<8:
  # Every cut pivots on the same letter.
  i=min(3,int(2*(t-6)));j=t-6-i/2
  name,num,date=[('ref06a',23,'1934'),('ref06b',14,'1935'),('rail36',3,'1936'),('rail37',19,'1937')][i]
  ref=refs[name];num=next(ii for ii,u in enumerate(ref['xywh']) if u[0]=='A')
  _,x,y,w,h=ref['xywh'][num];z=(395+32*i+24*ramp(j*2))/h
  photo(name,x+w*.5,y+h*.5,z,a=.77,outline=.74,weight=4,sel=[num])
  back(black,.15)
  rect(62,59,226,82,orange)
  txt(date,175,100,53,black,850,96)
  for x1 in [960-z*w/2-30,960+z*w/2+30]:
   for y1 in [540-z*h/2-30,540+z*h/2+30]:cross(x1,y1,16,white,2.5)
 elif t<10:
  d=t-8;h=515+180*ramp(d*.95)+40*d
  a=1-at(d,1,1.85)
  photo('np28',491,490,h/160,a=a*.72)
  photo('np28',491,490,h/160,a=0,outline=1-at(d,1.6,2),weight=4,sel=[3])
  # 2 film registration lines
  for y in (540-h/2,540+h/2):
   rect(0,y-1,1920,2,white,.65)
   for x in [960-h*.445,960+h*.445]:cross(x,y,14,orange,3)
  p=L('A',550,f='ss11=1')
  draw(p,960,540,h,orange,alpha=at(d,.42,1.8))
  tag('NP 28',66,82,24,white,0)
  tag('HUTA KRÓL.',1854,82,24,white,1)
  tag('A',66,993,28,orange,0)
  tag('01',1854,993,28,white,1)
def numberfield(t,opacity):
 # All cells display fragments of real vector data.
 for j in range(16):
  seq='   '.join(str(round(abs(x))) for k,pts in L('A',250+j*45,v=0 if j<5 else 11)[0] for x in pts)
  seq=(seq+'    ')*3
  frag=seq[2*j+int(8*t):2*j+int(8*t)+79]
  tag(frag,(-315*(t%1)+j*147)%319-345,52+65*j,31,white,0,opacity,470,35)
def code(t):
 back(black)
 if t<12:
  d=t-10;r=at(d,.16,1.67);h=775+110*d
  numberfield(d,.08*at(d,.46,1.42))
  q=L('A',550,f='ss11=1')
  draw(q,960,540,h,orange,alpha=1-at(d,.10,.6))
  draw(q,960,540,h,white,sw=3,alpha=1-at(d,.78,1.8))
  # extract on-curve vertices, then set them off against a sampled lattice
  k=0;xs=[]
  for cmd,uv in q[0]:
   if len(uv)<2:continue
   u,v=uv[-2:];xx=(u-q[2]-q[1]/2)*h/1000+960;yy=(v-500)*h/1000+540
   if not xs or min(math.hypot(xx-ex,yy-ey) for ex,ey in xs)>19:xs.append((xx,yy))
  for j,(x,y) in enumerate(xs):
   frac=at(d,.18+.28*(j%3),1.53+.22*sin(j))
   x1=mix(x,205+378*(j%5),frac);y1=mix(y,155+161*(j//5),frac)
   size=13+frac*21+kick(d)*10
   if j%2==0 and frac<.8:
    ctx.new_path();ctx.move_to(x,y);ctx.line_to(x1,y1);color(orange,.65);ctx.set_line_width(1.7);ctx.stroke()
   rect(x1-size/2,y1-size/2,size,size,orange)
   if d>.14:
    tag(str(round(x))+'  '+str(round(y)),x1,y1+27+25*frac,13+10*frac,white,.5,at(d,.14,.4)*(.6+.4*frac),550,24)
  if d>1.5:
   # a vertical sweep of stacked tokens
   for j in range(21):
    y=1080*(1-at(d,1.53+.19*(1+j%5)/5,1.94+.045*sin(j*7),ease))
    rect(j*92,y,93,1080-y,orange)
 elif t<14:
  d=t-12;back(orange);s=1-at(d,1.5,2)
  for j,(text,y,h,wt,wd) in enumerate([('DRAWN IN',265,384,400,102),('TOKENS',775,480,963,84)]):
   q=L(text,wt,wd);a=min(1750/q[1]*1000,h)
   for i in range(10):
    ctx.save();clip(191.95*i,0,193,1080)
    offset=1350*(1-at(d,.025*i+.23*j,.47+.025*i+.23*j,ramp)) - 1700*at(d,1.51+.013*i,2+.008*i)
    draw(q,960,y+offset,a,black)
    ctx.restore()
  if d<1.5:
   for i in range(15):
    f=at(d-.03*i,.13,.7)
    rect(81+117*i,497-4,44+61*f,8,black)
 else:
  # 12 source files, held for whole frames
  d=t-14;j=min(11,int(d*6.5))
  if t>=15.75:return
  group='AK4H'
  for k,s in enumerate(group):
   x=240+480*k
   h=345
   for v in range(max(0,j-4),j):
    draw(L(s,300+v*61,100,v),x,540,h,orange,1.8,.32+.12*(v-j+4))
   a=L(s,300+j*61,100,j)
   draw(a,x,540,h,white,alpha=.85)
   tag(str(round(a[1])),x,855,25,orange)
  margins('WIDTH   /   FONT UNITS',man[j]['id'],white,1001)
  for i in range(12):rect(60+i*151,109,142,8,orange if i<=j else '343431')
def stamp(t):
 # contour fan with variable width, weight and perspective-like stepped retreat
 d=t-16
 back(orange)
 for j in reversed(range(34)):
  f=j/33;u=d-f*.34
  factor=1-ease((u-1.2)/.75)
  z=math.exp((1-ramp((u+.15)/1.18))*1.45)
  x=960-(f-.23)*1170*sin(pi*d/2)*factor
  y=540+240*(.45-f)*sin(pi*d)
  h=(919+60*cos(u*3))*z*(1-.51*f*factor)
  w=930-740*f
  q=L('W',w,86+36*pulse(.48*u+f*.24),f='cv04=2')
  draw(q,x,y,h,black,2.8 if j else 0,1,-0+.5,-.33*f*sin(d*3))
def words(t):
 d=t-18;odd=d>=2;u=d%2
 fore,bg=(orange,black) if odd else (black,white)
 back(bg)
 s='WORK' if odd else 'WALTZ'
 # Four line lockup opens into an oversized word as the width axis contracts.
 acc=at(u,0,.66,ramp)-at(u,1.42,2)
 w=145+820*at(u,.26,1.40)
 wd=124-43*acc
 q=L(s,w,wd,f=('cv04=2' if odd else ''),tr=5)
 h=1790*1000/q[1];l=h+32
 for i in range(-3,4):
  dx=(1 if (i%2) else -1)*(1 if odd else -1)*((1-acc)*990+1130*at(u,1.63,2))
  y=540+i*l+((1-acc)*l*.37)
  for j in range(-1,2):
   x=960+dx+j*(1790+h*.13)
   if abs(x-960)<1900 and abs(y-540)<540+h*.6:draw(q,x,y,h,fore,(2.6 if i and u>.35 else 0),1)
def orbit(t):
 back(black)
 d=t-22;u=d/2
 # Travel down a tunnel formed by O alone.
 for j in reversed(range(47)):
  f=j/46
  a=f*1.93+u*2.0
  h=1740*exp(-2.85*f)*(1+1.74*at(d,1.3,2))
  x=960+sin(a*pi)*340*sin(pi*f);y=540+cos(a*pi)*263*sin(pi*f)
  ww=170+770*pulse(u+f*.4)
  q=L('O',ww,80+45*pulse(u+f*.45),rn=60*pulse(u+f*.24))
  draw(q,x,y,h,blend(orange,white,sm(1-f*2)),1.7+3*(1-f)**2,angle=1.37*f+u*pi*.56)
 if d<1.72:
  for dx,cc in [(0,white),(1,orange)]:
   tag('O' if not dx else str(round(60*pulse(u)))+'%',71+1778*dx,538,26,cc,dx)
metalframe=None
def compose(t):
 if t<4:plant(t)
 elif t<10:source(t)
 elif t<16:code(t)
 elif t<18:stamp(t)
 elif t<22:words(t)
 elif t<24:orbit(t)
 elif t<28:detail(t)
 elif t<36:press(t)
 elif t<40:carousel(t)
 elif t<44:slogan(t)
 else:end(t)
def detail(t):
 # Loupe, orange nodes are true on-curve vertices, with cubic handles
 k=t>=26;d=(t-24)%2;letter='K' if k else 'A'
 bg,fg=(black,white) if k else (white,black)
 back(bg)
 z=at(d,.12,1.96)
 h=(3350 if k else 3150)-1800*z+92*cos(d*2)
 x=960+(345 if k else -155)*(1-z)+100*sin(d*2.1)
 y=540+((93 if k else -615)*(1-z)+75)
 wt=550+150*sin(d*1.8)
 q=L(letter,wt,100)
 old=L(letter,wt,100,0)
 for xi in range(12):
  rect((xi-1)*202+(x-960)*.23,0,1.3,1080,fg,.14)
 for yi in range(8):rect(0,(yi-1)*194+y*.28,1920,1.3,fg,.14)
 draw(q,x,y,h,fg)
 draw(old,x,y,h,orange,sw=3,alpha=.9)
 draw(q,x,y,h,orange,sw=2.1)
 prev=None
 for cmd,uv in q[0]:
  if not len(uv):continue
  pts=[(x+(i-q[2]-q[1]*.5)*h/1000,y+(j-500)*h/1000) for i,j in zip(uv[::2],uv[1::2])]
  a,b=pts[-1]
  if len(pts)==3:
   ctx.new_path();ctx.move_to(*prev);ctx.line_to(*pts[0]);ctx.move_to(*pts[1]);ctx.line_to(a,b);ctx.set_line_width(2);color(orange);ctx.stroke()
   for i,j in pts[:2]:circ(i,j,5,orange)
  rect(a-6.5,b-6.5,13,13,orange)
  prev=(a,b)
 rect(64,62,285,65,bg);tag('HUTA 5.1',78,95,25,fg,0);rect(295,82,26,26,orange)
 rect(1578,951,280,68,bg);tag('WW 0.86',1843,985,26,fg,1)
 if t>=27.75:
  bez=at(t,27.75,28,ramp)
  rect(0,0,1920,1080*bez,orange)
def heavies(t):
 d=t-28;back(orange)
 for i,(s,y,height) in enumerate([('HEAVY',358,500),('INDUSTRY',810,355)]):
  u=d-.23*i
  nw=100+900*at(d,.05,1.49)
  q=L(s,nw,118-36*at(u,.15,1.5))
  h=min(height,1760000/q[1])
  # 4 passes of ink from top to bottom
  for j in reversed(range(4)):
   ctx.save();clip(0,105 if not i else 622,1920,515 if not i else 408)
   mov=(1 if i==0 else -1)*635*((1-at(u-j*.065,-.15,.48,ramp))+at(u+j*.035,1.65,2.0))
   draw(q,960,y+mov,h,black,2.6 if j else 0)
   ctx.restore()
 tag('WEIGHT',80,53,23,black,0)
 wt=100+900*at(d,.05,1.49)
 for j in range(91):
  x=311+j*14.7
  rect(x,41,6,25,black,1 if wt>=100+j*10 else .22)
 tag(str(round(wt)),1840,53,26,black,1,w=800)
def shift(t):
 back(black)
 d=t-30
 # consecutive hard shutters of orange and ivory across a stereo poster
 for i,s in enumerate(('NOCNA','ZMIANA')):
  u=d-.22*i;h=433
  dist=1-at(u,-.1,.66,ramp)
  q=L(s,946,88 if i==0 else 80,11,tr=2)
  h=min(465,1780000/q[1]);y=(540-20-h/2 if i==0 else 540+20+h/2)
  x=960+(-1 if i else 1)*2050*(dist-at(u+.14*i,1.5,2))
  for j in range(16,0,-1):
   f=j/16;draw(q,x+(1 if i else -1)*f*(155+155*cos(d*tau)),y,h,orange,sw=2.2)
  draw(q,x,y,h,white)
  ctx.save();clip(-70+2000*at(d,.40,1.54),0,510,1080);draw(q,x,y,h,orange);ctx.restore()
def rotateType(t):
 # actual cylindrical mapping, constant spacing along the surface
 d=t-32;back(black)
 for ii in range(2):
  mid=246+588*ii;rad=247
  ctx.save();clip(0,mid-rad,1920,rad*2)
  grd=ca.LinearGradient(0,mid-rad,0,mid+rad)
  for p,u in [(0,.03),(.10,.36),(.26,.7),(.37,.97),(.51,.88),(.67,.57),(.9,.17),(1,.04)]:
   grd.add_color_stop_rgb(p,*blend(black,(white if ii==0 else orange),u))
  ctx.set_source(grd);ctx.paint()
  slot=1.215;h=245
  o=d*2.0+.22*sin(tau*d)-.44+1.2*at(d,1.39,2)
  for j in range(-2,9):
   theta=(j-o)*slot*(1 if ii==0 else -1)
   if abs(theta)>2.16:continue
   s=('HOT ROLLED','CHORZÓW','WALTZ WORK','NORMALPROFIL','HOT ROLLED','CHORZÓW','HUTA KRÓL.','WALTZ WORK','HOT ROLLED')[(j+ii*2)%9]
   p,w,l,b,bt=L(s,855,94,tr=30)
   fac=min(h/1000,1835/w)
   tmp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None));tmp.set_tolerance(2);tmp.append_path(p)
   ctx.new_path()
   def pos(x,y):
    ang=max(-pi/2,min(pi/2,theta+(y-500)*fac/rad))
    return 960+(x-l-w/2)*fac*(1-.04*(1-cos(ang))),mid+rad*sin(ang)
   for cmd,uv in tmp.copy_path_flat():
    if cmd==0:ctx.move_to(*pos(*uv));pr=uv
    if cmd==1:
     if abs(pr[1]-uv[1])>160:
      for k in range(1,5):ctx.line_to(*pos(mix(pr[0],uv[0],k/5),mix(pr[1],uv[1],k/5)))
     ctx.line_to(*pos(*uv));pr=uv
    if cmd==3:ctx.close_path()
   color(black);ctx.fill()
  ctx.restore()
 ctx.save();clip(0,510,1920,60)
 photo('rail36',542+107*d,375,1.9,a=1,outline=.7,weight=1.2)
 ctx.restore()
def grid(t):
 d=t-34;back(white)
 arr=[('I','cv09',1),('A','cv01',2),('M','cv03',2),('N','cv06',2),('H','cv08',1),('W','cv04',3),('Y','cv02',2),('K','ss13',1),('L','cv10',2),('T','cv11',1),('V','cv05',2),('E','cv12',1)]
 for j,(s,cv,n) in enumerate(arr):
  col,row=j%4,j//4
  x=240+480*col;y=180+360*row
  theta=d-(col+row)*.098
  mode=int(max(0,theta*2.8))%(n+1)
  sel=theta>=.25 and theta<.85
  inv=theta>=.85
  bg=orange if sel else (black if inv else white);fg=white if inv else black
  ctx.save();clip(x-240,y-180,480.3,360.3);back(bg)
  q=L(s,550+385*sin(theta*4),96,f=cv+'='+str(mode))
  h=min(275,420000/q[1])
  draw(q,x,y-380*(1-at(theta,-.21,.27,ramp)),h,fg)
  ctx.restore()
def press(t):
 if t<30:heavies(t)
 elif t<32:shift(t)
 elif t<34:rotateType(t)
 else:grid(t)
def carousel(t):
 # A twisting stack of 60 real masters, projected through a moving camera
 d=t-36;u=d/4
 back(black)
 jmax=57
 cam=cos(pi*(u+.12))*1.26
 elev=.31*sin(tau*u-.8)
 swing=1-at(d,3.23,3.95)
 for j in reversed(range(jmax+1)):
  f=j/jmax
  # spread from a flat single W to stacks
  zz=(.5-f)*(1540+140*sin(u*tau))*swing
  rot=.88*sin(u*6.9-f*3.4)*swing
  xx=sin(cam)*zz;yy=cos(cam)*sin(elev)*zz;depth=cos(cam)*cos(elev)*zz
  s=1/(1-depth/2450)
  ctx.save()
  ctx.translate(960+xx*s,540+yy*s)
  ctx.transform(ca.Matrix(cos(cam),sin(elev)*sin(cam),0,cos(elev)))
  ctx.rotate(rot)
  wt=105+880*pulse(u+f*.45)
  q=L('W',wt,80+45*pulse(f*.50+u*2),f='cv04=2')
  h=(806+325*sin(u*6.3)+1600*(1-ramp(3*u))+1920*at(d,3.54,4))*s
  a=.76*sm(f*4+.45)*swing
  color1=blend(orange,white,sm(.52+.65*cos(f*tau+u*6)))
  if j==0:draw(q,0,0,h,orange,alpha=.95*at(d,3.12,3.84))
  draw(q,0,0,h,color1,sw=(3 if j else 4.5)*s,alpha=a if j else 1)
  ctx.restore()
 if d>3.75:back(black,at(d,3.75,3.87))
def slogan(t):
 u=(t-40)%2;last=t>=42
 fg,bg=(black,white) if last else (white,black)
 back(bg)
 a,b=('TO','TYPE') if last else ('FROM','STEEL')
 q=L(a,760,88)
 h0=1750000/q[1]
 h1=185
 h=min(752,h0)
 h=mix(h,h1,at(u,.29,.68,ramp))
 y=mix(540,169,at(u,.29,.68,ramp))
 draw(q,960,y,h,fg)
 if u>=.5:
  q2=L(b,978,88);h=min(657,1780000/q2[1])
  y2=650+944*(1-at(u,.5,.85,ramp))
  if last:
   for j in range(9,0,-1):draw(q2,960,y2+j*135*(1-at(u,.65,1.53)),h,orange,2.8)
   draw(q2,960,y2,h,black)
  else:
   draw(q2,960,y2,h,white)
   ctx.save();draw(q2,960,y2,h,white,mode='path');ctx.clip()
   photo('np28',935+119*u,436,1.52,a=.85)
   ctx.restore()
   draw(q2,960,y2,h,white,2.5)
 if u>1.59:
  f=at(u,1.64,2,ease)
  rect(0,1080*(1-f),1920,1080*f,orange)
def end(t):
 d=t-44
 back(black)
 a=1-at(d,3.60,4)
 u=at(d,.28,1.29,ramp)
 h=mix(781,241,u)
 seal(960,540-u*238,h,orange,(1-u)*-.68,a)
 if u>0:
  ctx.save();clip(40,472,1840,326)
  q=L('WALTZ WORK',955-90*at(d,.34,2.1),103)
  draw(q,960,626+444*(1-at(d,.50,1.34,ramp)),1756000/q[1],white,alpha=a)
  ctx.restore()
  k=at(d,1.1,1.64)
  tag('A VARIABLE DISPLAY FACE BY WES OUDSHOORN',960,895-21*k,26,white,.5,k*a,530,98)
