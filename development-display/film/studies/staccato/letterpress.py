"""Two original kinetic posters for Waltz Work Display 0.88. Use /usr/bin/python3.
The path data, letter placements and pair metrics use the released font directly."""
from pathlib import Path
import os,sys,ctypes as ct, math, random, time, subprocess
from math import sin,cos,atan2,tau,pi,exp,floor,log,sqrt
from functools import lru_cache
import numpy as np, cairo as ca
from PIL import Image, ImageFilter, ImageDraw
candidates=Path(__file__).resolve().parents
project=next(p for p in candidates if (p/'dist/WaltzWorks-Display.ttf').is_file())
film=project/'development-display/film'
sys.path.insert(0,str(film))
import faces
font=faces.Font(project/'dist/WaltzWorks-Display.ttf')
if not Path('./outlines.so').exists():
 subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',str(film/'raw.cpp'),'-l:libharfbuzz.so.0','-o','outlines.so'],check=True)
raw=ct.CDLL('./outlines.so')
raw.outline.argtypes=[ct.c_void_p,ct.c_uint,ct.c_void_p]
raw.grain.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_uint,ct.c_int]
buf=(ct.c_float*78000)()
@lru_cache(4096)
def string(s,w=900,d=100,track=0,slope=0,feats=''):
 f=font
 v=dict(wght=round(w,1),wdth=round(d,1),slnt=round(slope,1))
 run=f.shape(s,v,faces.args_list(feats))
 c=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None));x=0;glyphs=[]
 for g in run:
  assert g.name,(g,s)
  n=raw.outline(f.hfont,g.name,buf)
  c.save();c.translate(x+g.dx,-g.dy+500);c.scale(1,-1)
  i=0;c.new_path()
  while i<n:
   k=buf[i];i+=1
   if k==0:c.move_to(*buf[i:i+2]);i+=2
   elif k==1:c.line_to(*buf[i:i+2]);i+=2
   elif k==2:c.curve_to(*buf[i:i+6]);i+=6
   elif k==3:c.close_path()
   else:raise ValueError(k)
  c.restore()
  a,b,l,m=c.path_extents()
  glyphs.append((c.copy_path(),(l+a)/2,l-a))
  x+=g.adv+track
 c.new_path()
 for p,_,_ in glyphs:c.append_path(p)
 a,b,l,m=c.path_extents()
 return c.copy_path(),(l+a)/2,l-a,glyphs

def char(q,x,y,h,col,angle=0,outline=0,alpha=1,fill=True):
 path,c,_=q[:3];ctx.save();ctx.translate(x,y)
 if angle:ctx.rotate(angle)
 ctx.scale(h*.001,h*.001);ctx.translate(-c,0)
 ctx.new_path();ctx.append_path(path);color(col,alpha)
 if outline:
  ctx.set_line_width(outline*1000/h)
  if fill:ctx.stroke_preserve()
  else:ctx.stroke()
 if fill:ctx.fill()
 ctx.restore()
def txt(s,x,y,h,col,w=900,d=100,tr=0,sl=0,maxw=0,**kw):
 q=string(s,w,d,tr,sl)
 if maxw:h=min(h,maxw*1000/q[2])
 char(q,x,y,h,col,**kw)
def move(x,y,s=1,a=0):
 ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(s,s)
def pop():ctx.restore()
def clip(x,y,w,h):
 ctx.save();ctx.new_path();ctx.rectangle(x,y,w,h);ctx.clip()
def color(col,a=1):
 r,g,b=bytes.fromhex(col);ctx.set_source_rgba(r/255,g/255,b/255,a)
def rect(x,y,w,h,col):
 color(col);ctx.new_path();ctx.rectangle(x,y,w,h);ctx.fill()
def back(col):
 color(col);ctx.paint()
def clamp(u):return max(0.,min(1.,u))
def sm(u):return u*u*(3-2*u)
def ramp(u):return 1-(1-u)**4
def ease(u):return 16*u**5 if u<.5 else 1-16*(1-u)**5
def sig(u):return u**3/(u**3+(1-u)**3)
def at(t,a,b,e=sm):return e(clamp((t-a)/(b-a)))
def mix(a,b,u):return a+(b-a)*u
def pulse(t,a,f=.36):return 0 if t<a else exp(-(t-a)*f)
def bound(q):return q[2]
def width(q,h):return q[2]*h/1000
def height(q,w):return w*1000/q[2]
def whole(q,targetW):return height(q,targetW)
def off(q,i,h):return (q[3][i][1]-q[1])*h/1000
def put(word,x,y,w,col,weight=900,d=100,track=0,sl=0,**kw):
 q=string(word,weight,d,track,sl);char(q,x,y,height(q,w),col,**kw)
def circle(x,y,r,col):
 color(col);ctx.new_path();ctx.arc(x,y,r,0,tau);ctx.fill()

coal='10100f'; milk='f8f6e9'
def pull(t):
 # The cap edges of PULL are the guides for four long-stroke independent presses.
 # Each slams a single character down the page. Until the fourth drops, the
 # small word is held exactly between the remaining open dies.
 t=t%120
 back(coal)
 if t<30 or t>=108:
  small=string('PULL',370,110,64)
  big=string('PULL',990,95,-43)
  h=height(big,964)
  mn=85
  u0=at(t,108,111,ramp) if t>=108 else 1
  stages=[at(t,k-6,k,lambda v:v**2.25) if t<30 else 0 for k in [8,14,18,21]]
  n=sum(stages);bigleft=540-482
  # Interpolate each width, then put unengaged levers next to engaged levers.
  coords=[];start=0
  for i,(s0,b0) in enumerate(zip(small[3],big[3])):
   u=stages[i];size=mix(mn,h,u)
   wid=mix(width(s0,mn),width(b0,h),u)
   if i>0:
    s_gap=off(small,i,mn)-off(small,i-1,mn)-(width(s0,mn)+width(small[3][i-1],mn))/2
    b_gap=off(big,i,h)-off(big,i-1,h)-(width(b0,h)+width(big[3][i-1],h))/2
    start+=mix(s_gap,b_gap,min(u,stages[i-1]))+13*abs(u-stages[i-1])
   coords.append(start+wid*.5);start+=wid
  if t>=108:
   start*=.7+.3*u0
  for i,hit in enumerate([8,14,18,21]):
   s0,b0=small[3][i],big[3][i]
   u=stages[i]
   x=540-start/2+coords[i]*(.7+.3*u0)
   if t<30 and t>=hit-6:
    j=at(t,hit,hit+7)
    # Heavy type falls out of its own negative shape, the pale vertical on
    # the paper being a long-exposure stip on the downstroke.
    u=at(t,hit-6,hit,lambda q:q**1.82)
    y=540-770*(1-u)-30*abs(sin(j*pi*1.45))*(1-j)
    top=y+h/2
    if u<1:
     clip(0,top+5,1080,1000)
     char(s0,x,540+u*95,mn,milk)
     pop()
    clip(x-width(b0,h)/2,0,width(b0,h)+1,1080)
    for e in range(8,0,-1):
     tail=top-h-(80-46*(1-j))*e
     if tail+h*.5>0 and j<1:
      char(b0,x,tail-h*.53-650*j,h,milk,outline=1.5,fill=False)
    pop()
    char(b0,x,y,h,milk)
   else:
    char(s0,x,mix(1180,540,u0),mn*(.7+.3*u0),milk)
  return
 # A high narrow aperture is split into two, then three bands around the
 # line. Each new word enters through the previous word's moving baseline.
 lift=at(t,30,40,lambda u:u**2.3)
 swing=at(t,40,49,lambda u:u**2.7)
 full=at(t,57,65,lambda u:u**2.5)
 settle=at(t,65,71)
 sink=at(t,75,94,lambda u:u**1.8)
 recoil=at(t,94,108,lambda u:u**1.7)
 # Everything is a type design parameter. No geometric scaling across one axis.
 P=string("PULL",990-770*lift+780*full,95-9*lift+18*full+19*sink,-43+52*lift-47*full)
 Y=string("YOUR",125+860*swing,108-17*swing+34*sink,-33)
 W=string("WEIGHT",100+900*full,108-22*full+39*sink,-42)
 hp,hy,hw=[height(q,964) for q in (P,Y,W)]
 g=20
 touch=20*pulse(t,40)+15*pulse(t,49)+26*pulse(t,65)+11*pulse(t,71)
 y0=540-((hy+g)*lift+(hw+g)*swing+hp)/2-touch*cos(tau*t/8)
 y0+=-27*at(t,53,60)*(1-full)
 # The poster jumps to the front of a printing block, leaving a slim milk keyline.
 if t>=65:
  back(milk);ink=coal
 else:ink=milk
 if t>=94:
  # The passage into the stem of the I is a negative-space cut.
  # Track the glyph in the shaped run and reach full black optically.
  arc=at(t,94,105,sig);scale=exp(recoil*log(43))
  move(540,540,scale,-.22*sin(recoil*pi))
  ctx.translate(-540-arc*off(W,2,hw),-mix(540,y0+hp+hy+2*g+hw/2,arc))
 if lift<1:
  clip(0,-200,1080,200+y0+hp+1)
  for i in range(1,8):
   p=y0+hp/2-11*i*sin(lift*pi)
   char(P,540,p,hp,ink,outline=1.9,fill=False)
  pop()
 char(P,540,y0+hp/2,hp,ink)
 y1=y0+hp+g
 if lift:
  clip(0,y1-5,1080,hy+8)
  char(Y,540,y1+hy/2-(hy+10)*(1-lift),hy,ink)
  pop()
 y2=y1+hy+g
 if swing:
  clip(0,y2-6,1080,hw+12)
  y=y2+hw/2-(hw+7)*(1-swing)
  # Deadlift. Each letter's mass loads separately before the common impact.
  for j,q in enumerate(W[3]):
   k=-sin(pi*full)*(j/6-.45)*8
   char(q,540+off(W,j,hw),y+k,hw,ink)
  pop()
 if t>=65:
  # Layers gather pressure at the margins of the composition.
  def ghost(word,y,shift,cc,hh):
   for k in range(1,6):
    delay=at(t,65+.85*k,71+.85*k,ramp)
    if delay and y+shift*k+shift*.5<1510:
     char(word,540,y+shift*k-shift*3*(1-delay),hh,cc,outline=2.5,fill=False)
  clip(0,-1000,1080,1000+y0-7)
  ghost(P,y0-hp/2, -16-18*sink,ink,hp)
  pop()
  clip(0,y2+hw+7,1080,1500)
  ghost(W,y2+hw*1.5,16+18*sink,ink,hw)
  pop()
 if t>=94:
  pop()


# A second, unrelated experiment. Clashing spot colours, punched paper, a
# pressure release and a punchline you can read with the sound switched off.
blue='203be9'; scarlet='fa3219'; pink='ffabe0'; lemon='ffee22'; lead='230d14'; paper='fff4db'
def quad(points,col):
 ctx.new_path()
 for i,(x,y) in enumerate(points):
  if i:ctx.line_to(x,y)
  else:ctx.move_to(x,y)
 ctx.close_path();color(col);ctx.fill()

@lru_cache(256)
def edge(w,h,seed,m):
 # Paper mostly shears parallel to the grain, but the short ends are torn.
 r=random.Random(seed);p=[]
 for x,y,u,v,n,mag in [(-w/2,-h/2,w,0,int(w/7),.8),(w/2,-h/2,0,h,int(h/3),m),(w/2,h/2,-w,0,int(w/7),.9),(-w/2,h/2,0,-h,int(h/3),m)]:
  slope=r.uniform(-4,4)
  for i in range(n):
   q=i/n
   d=r.gauss(0,mag)+slope*(2*q-1)
   p.append((x+u*q+(d if v else 0),y+v*q+(d if u else 0)))
 return p

def tape(w,h,seed,c,m=3.2):
 p=edge(w,h,seed,m)
 move(3,7);quad(p,lead);pop()
 quad(p,c)
def star(r,n,c,d=.8):
 p=[]
 for j in range(2*n):
  a=j*pi/n
  rd=r*((j%2)*(1-d)+d)
  p.append((rd*cos(a),rd*sin(a)))
 quad(p,c)
def damp(t,hit,f=.22):
 return pulse(t,hit,f)*sin((t-hit)*.72)
def ghost_ink(word,x,y,h,base,dark,border):
 # Use the actual letter outlines in the cutting blade.
 char(word,x+10,y+11,h,dark,outline=border+9)
 char(word,x,y,h,base,outline=border)
def badgeI():
 q=string('I',995,82,-20,0,'cv09=1')
 # Watch the alternate with the I-beam cross braces.
 h=height(q,137)
 ghost_ink(q,0,0,h,paper,lead,34)
 char(q,0,0,h,lead)

def lost():
 # Overset LOST goes on hand-torn masking tape.
 tape(477,238,31,pink,4)
 q=string('LOST',948,87,-42)
 h=height(q,418)
 char(q,0,0,h,lead)
def my(angle=0):
 move(3,6);star(150,21,lead,.902);pop()
 move(0,0,1,angle);star(150,21,lemon,.902);pop()
 q=string('MY',955,107,-35)
 char(q,0,0,height(q,191),lead)

def temper01(t,shudder):
 # A cut-out word. Each letter grows from a dropped lead sort into the heavy master.
 n=at(t,36,43,ramp)
 q=string('TEMPER',max(364,996-632*(1-n)),83+12*shudder,-37,-4)
 w=878
 h=height(q,w)
 parts=[]
 for i,p in enumerate(q[3]):
  lag=at(t,35+.55*i,41+.55*i,ramp)
  x=off(q,i,h)
  a=shudder*4.5*sin(t*2.6+tau*i/6)
  parts.append((p,x,(1-lag)*240+a))
 for col,b,dx,dy in [(lead,66,8,12),(paper,61,0,0),(paper,48,-2,0),(scarlet,0,0,0)]:
  for p,x,y in parts:
   char(p,x+dx,y+dy,h,col,outline=b)
def punchline(t):
 # Oscillating shallow tilts as strips settle on the print.
 a=at(t,83,91,lambda u:u**.98)
 b=at(t,85,95,lambda u:u**1.75)
 c=at(t,109,121,lambda u:u**2.3)
 d=at(t,113,124,lambda u:u**2.7)
 z=27*damp(t,91)
 y=19*damp(t,95)
 move(-328-912*(1-a)-1153*c+z,276-71*(1-a)+319*c-y*.6,1,-.061-(1-a)*.17+c*.55)
 tape(304,104,8,pink,2.7)
 put('AT THE',0,0,248,lead,855,105,-30)
 pop()
 move(153+1030*(1-b)+1175*d-y,283+90*(1-b)+317*d-z*.4,1,.036+(1-b)*.33-d*.22)
 tape(667,134,14,lemon,3.5)
 put('HARDENING SHOP',0,0,601,lead,910,87,-20)
 pop()

def temper(t):
 t%=138
 back(blue)
 # The paper doesn't sit on a perfect grid. It flips in stop motion at the
 # moments the shop 'loses its temper'. Starbursts grow out of counters.
 p=0 if t>=124 else at(t,0,7,lambda u:u**1.6);l=at(t,11,19,lambda u:u**2.1)
 m=at(t,18,28,lambda u:u**1.85)
 k=at(t,33,41,lambda u:u**2.15)

 jitter=at(t,62,81,lambda u:u*u)
 tuck=at(t,83,94,ramp);shake=jitter*(1-tuck)

 eL=at(t,120,132,lambda u:u**3)
 eM=at(t,118,126,lambda u:u**2.6)
 eT=at(t,113,123,lambda u:u**2.5)
 zoom=(2.7-1.365*l-.24*m-.089*k)* (1+.041*jitter-.096*tuck)
 hit=18*damp(t,7)+22*damp(t,19)-26*damp(t,28)+39*damp(t,41)+59*damp(t,83)
 # POP. The punched star briefly bleeds past the edge before the second line lands.
 if t>=81 and t<123:
  move(540,540,1)
  r=(1890-915*at(t,86,99))*at(t,81,88,ramp)*(1-at(t,111,122,lambda u:u**3))
  move(0,0,1,.22+sin((t-83)*.25)*.103)
  star(r,23,scarlet,.541);pop()
  pop()
 x0=-363+263*l+100*m
 y0=-151+92*k+42*tuck
 move(540+hit*.5+shake*8*cos(t*2.1),540+hit+shake*8*sin(t*1.7),zoom,.028*shake*cos(t*2)+.032*tuck)
 ctx.translate(-x0,-y0)
 # Three wild exclamation marks appear, rear-lit in the pressure release.
 for i,(x,y,a) in enumerate([(225,-327,-.225),(303,-339,.1),(392,-297,.57)]):
  e=at(t,41+i*3,45+i*3,ramp)
  if e:
   move(x+32*tuck,y-81+11*tuck,e*(1+.17*damp(t,45+i*3))*(1-eM*.98),a+(.24*damp(t,45+i*3))+.06*sin(2*t)*shake)
   q=string('!',875,100)
   char(q,1,0,126+19*(i%2),lemon)
   pop()

 # Torn label right to left. Later strips physically dislodge the first.
 # One die cut survives the explosion. Its pirouette on the way out
 # is the pickup that completes the loop and falls back to the opening hit.
 if t>=124 or t<7:
  tt=t-138 if t>=124 else t
  travel=at(tt,-14,0)
  scale=mix(.952,1.48,travel)+1.22*p
  x=mix(181.5,540,travel)
  y=mix(380.0,373,travel)+167*p+83*sin(travel*pi)
  a=mix(-.128+tau,.48,travel)-.64*p
  ctx.save();ctx.identity_matrix();ctx.scale(ctx.get_target().get_width()/1080,ctx.get_target().get_width()/1080)
  move(x,y,scale,a);badgeI();pop();ctx.restore()
 else:
  move(-363+37*damp(t,19)-19*k,-151+12*l+15*damp(t,7)-34*k,1+.11*damp(t,7),-.16+.06*damp(t,19))
  badgeI();pop()
 if l and eL<1:
  move(-49-1550*(1-l)+1254*eL+25*damp(t,19)-20*m,-157+99*(1-l)-353*eL+23*damp(t,41),1+.04*damp(t,19),.041-.14*(1-l)-.3*eL+.07*damp(t,19)-.04*m)
  lost();pop()
 if m and eM<1:
  move(306+1087*(1-m)+587*eM-31*damp(t,28),-151-501*(1-m)-875*eM-26*damp(t,41),1+.17*damp(t,28),.175+2*(1-m)+.25*damp(t,28)+4*eM)
  my(-.14*(t-28)*exp(-.12*max(0,t-28))-.28*tuck+.14*jitter*sin(t*.82));pop()
 if k and eT<1:
  move(0,85+1074*(1-k)+1350*eT-19*damp(t,41),1+.038*damp(t,41),-.075-.24*(1-k)+.028*damp(t,41)-.32*eT)
  temper01(t,shake)
  pop()
 if t>83:
  punchline(t)
 pop()
