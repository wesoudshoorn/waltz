"""Waltz Work — editorial timeline for Strike. 120 BPM, 30 fps, 1920 × 1080."""
from math import pi, tau, sin, cos, exp, log, floor, sqrt, atan2
from functools import lru_cache
import random
import reel as r
import beam as b
import rollerfilm as roll
from reel import (back, rect, color, circ, clip, ca, mix, sm, ease, clamp, at, ramp,
                  draw, photo, val, blend)
from beam import L
ink='10100f'; white='f6f5eb'; orange='ff5520'
night='121031'; ice='adb3ff'; acid='d8ff32'; red='ee0800'; yellow='fff600'; blue='1027fb'
# All glyph coordinates come from the released font files. The unit of scale
# throughout the engine is the cap height. No x-only or y-only stretching.
def lerp(a,b,u):return exp(mix(log(a),log(b),u))
def cut(t,a,d=.35,fn=ramp):return at(t,a,a+d,fn)
def pulse(t,a,f=12):return exp(-(t-a)*f) if t>=a else 0
def move(x,y,s=1,rot=0,ax=0,ay=0):
 c=r.ctx;c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);c.translate(-ax,-ay)
def pop(): r.ctx.restore()
def crop(x,y,w,h):r.ctx.save();clip(x,y,w,h)
def glyph(s,x=960,y=540,h=170,col=white,w=800,d=100,maxw=0,sw=0,a=1,align=.5,ang=0,**kw):
 q=L(s,w,d,**kw)
 if maxw:h=min(h,1000*maxw/q[1])
 draw(q,x,y,h,col,sw,a,align,ang)
 return q[1]*h/1000
def note(s,x,y,h=28,col=white,align=.5,**kw):
 return glyph(s,x,y,h,col,600,100,tr=55,align=align,**kw)
def layer(s,x,y,h,w,d=100,tr=0,v=12,f='',**kw):
 # Keep contextual shape advances, including kerning of neighbours, even
 # when the individual letters are not on the baseline yet.
 q=L(s,w,d,tr=tr,v=v,f=f,**kw)
 run=r.font[v].shape(s,dict(wght=w,wdth=d,slnt=kw.get('s',0),HAND=kw.get('hd',0),RNDS=kw.get('rn',50)),r.faces.args_list(f))
 pen=-q[2]-q[1]*.5
 out=[]
 for char,g in zip(s,run):
  if char!=' ':
   p=L(char,w,d,v=v,f=f,**kw)
   out.append((p,x+(pen+g.dx+p[2]+.5*p[1])*h/1000,y-g.dy*h/1000,h))
  pen+=g.adv+tr
 return out
def boxletter(t,word,x,y,h,w,d,ts,lag=.032,col=white,direction=1,duration=.34,**kw):
 crop(-100,y-h*.85,2120,1.38*h)
 for j,(p,xx,yy,hh) in enumerate(layer(word,x,y,h,w,d,**kw)):
  u=cut(t,ts+j*lag,duration)
  if u: draw(p,xx,yy+h*1.13*(1-u)*direction,hh,col)
 pop()
def stamp(s,x,y,h,w,d,col,angle=0,**kw):
 q=L(s,w,d,**kw); half=q[1]*h/2000+h*.14
 move(x,y,1,angle);rect(-half,-.65*h,2*half,1.3*h,col);draw(q,0,0,h,ink);pop()

def opening(t):
 # Motion plate of the NP28 photograph is decoded into r.canvas before t=2.5.
 if t<2.5:
  if .74<=t<2.45:
   u=at(t,.74,1.02,ramp);a=u*(1-at(t,2.01,2.36))
   c=r.ctx;gr=ca.LinearGradient(0,685,0,1080)
   gr.add_color_stop_rgba(0,0,0,0,0);gr.add_color_stop_rgba(1,0,0,0,.83*a)
   c.set_source(gr);c.paint()
   glyph('I FOUND THIS IN MY LIVING ROOM.',960,922+90*(1-u),46,white,590,103,tr=125-89*sm((t-.74)/1.6),a=a)
  return
 back(ink)
 # From the A to the NP28 beam. Sliding archive strips notch into registration.
 u=at(t,2.57,3.14,sm);out=at(t,3.75,4.14,sm)
 z=lerp(3.4,1.005,u);px=mix(491,954,u)
 h=mix(1082,233,u)
 crop(0,540-h/2,1920,h)
 photo('np28',px,490,z)
 crop(0,0,1920*at(t,2.54,3.38),1080)
 photo('np28',px,490,z,a=0,outline=.97,weight=0,col=orange)
 pop();pop()
 for j,(im,idx,cap,drift) in enumerate([('rail36',3,154,1100),('ref04',-2,150,-1350)]):
  sign=(-1 if j==0 else 1)
  y=540+sign*(h*.5+121)
  _,l,top,width,height=next(q for q in r.refs[im]['xywh'] if q[0]=='A')
  crop(0,y-116,1920,232)
  ax=960+(491-954)*1.005
  photo(im,l+width*.5,top+height*.5,cap/height,x=ax+drift*(1-cut(t,2.71+.07*j,.74))+sign*(t-3.52)*108,y=y,a=.86)
  pop()
 g=at(t,2.8,3.17,ramp);hh=183*g
 for side in (-1,1):
  rect(0,540+side*540,1920,-side*hh,ink)
  y=540+side*(540-hh*.5)
  if g:
   if side==-1:boxletter(t,'HUTA KRÓLEWSKA',960,y+11,92,830,104,2.79,.013,white,-1,.28)
   else:boxletter(t,'POLAND   /   1930s'.upper(),960,y-5,72,560,108,2.9,.014,white,1,.27)
 # The strip becomes the moving feed. First, a slit on the face of the roll.
 if out:
  crop(0,540-542*out,1920,1084*out)
  press(t)
  pop()

def press(t):
 # Start close on the die, dolly back to see the impression, ride the A out.
 k=at(t,3.80,4.57,sm);j=at(t,5.64,6.64,sm)
 p=at(t,4.95,6.40,sm)
 clock=clamp((t-3.8)/2.6)*4
 a=clock
 progress=a/(2+2/3) if a<2 else 1-.25*((4-a)/2)**3
 q=L('WALTZ WORK',810,100)
 dx=b.loc('WALTZ WORK','A',w=810,d=100)
 ratio=1080/roll.HEIGHT
 x=(roll.CX+211+(progress-1)*roll.PITCH+(dx+.5*q[1])*.08)*ratio
 y=roll.CY*ratio
 # The lens tracks the imprint through a match into a clean vector drawing.
 z=lerp(3.45,1,k)*lerp(1,6.18,j)
 cx=mix(mix(453,960,k),x,j);cy=mix(mix(188,540,k),y,j)
 move(960,540,z,.085*(1-k),cx,cy)
 roll.scene(r,clock)
 pop()
 if t>6.35:
  back(roll.HOT,at(t,6.35,6.58))
  draw(L('A',810,100),960+(x-cx)*z,540+(y-cy)*z,80*ratio*z,roll.INK)

def word(t):
 # Nested type contours step with the percussion, then return to the
 # actual letter coordinates while the camera backs away to reveal WALTZ.
 back(roll.HOT)
 u=at(t,6.65,7.34,sm)
 k=at(t,7.56,8.03,sm)
 h=lerp(80*1080/620*6.18,400,u)
 h=lerp(h,849,k)
 z=layer('WALTZ',960,540,h,810-160*k,100)
 x0=z[1][1]
 cx=(960-x0)*(1-u+k)
 for i,(q,x,y,hh) in enumerate(z):
  if i!=1 and u<=0:continue
  e=0 if i==1 else (1-u)*(1 if i>1 else -1)*860
  delta=0 if i==1 else k*(1 if i>1 else -1)*1210
  x+=cx+e+delta
  if i==1:
   for m in range(7,0,-1):
    v=sin(pi*u)
    draw(q,x,y,hh*(1+m*.084*v),white,sw=3,alpha=v*(1-m/9))
  draw(q,x,540,hh,roll.INK if i!=1 else blend(roll.INK,white,at(t,6.71,7.18)))
 if k:
  # orange lifts, leaving the original much wider A behind
  back(ink,k);draw(L('A',650,v=0),mix(960,600,k),540,h,white,alpha=k)

def ruler(x1,x2,y,u,col,active,ht=48,count=90):
 pos=mix(x1,x2,clamp(u))
 for i in range(count+1):
  x=mix(x1,x2,i/count)
  rect(x-1.65,y-ht*.5,3.3,ht,col,.28+.7*clamp(1-abs(x-pos)/76)**1.4)
 rect(pos-11,y-ht*.73,22,ht*1.46,active)

def archive(t):
 # One motor drives both the version counter and the registration of outlines.
 back(ink)
 marks=[8,8.52,8.94,9.34,9.66,9.98,10.28,10.55,10.79,11,11.19,11.37,11.55]
 k=max(i for i,x in enumerate(marks) if t>=x)
 pos=sum(cut(t,x-.075,.18,sm) for x in marks[1:])
 intro=cut(t,7.96,.42); outro=at(t,11.51,12)
 cf=blend(white,orange,outro)
 x=602-14*sin(pos*pi)+358*outro
 cy=509+31*(1-intro)+31*outro
 # Staggered revisions of one glyph. Crossfade the old/new construction
 # on a moving edge, then make a cut on a stem or diagonal at each change.
 index=0 if t<9.62 else 1 if t<10.52 else 2 if t<11.34 else 3
 ch='AMKW'[index]
 base=[790,769,804,756][index]
 h=base+(849-base)*(1-intro)
 if index:
  h+=188*pulse(t,[0,9.62,10.52,11.34][index],12)
 h=lerp(h,2600,outro)
 w=650 if index==0 else 760
 if index==3:w=mix(w,100,outro)
 for j in range(4,0,-1):
  v=max(0,k-j)
  draw(L(ch,w,100,v=v),x-24*j*intro,cy,h,orange,sw=2.9,alpha=.84*(1-j/5)*(1-outro))
 q=L(ch,w,100,v=k)
 draw(q,x,cy,h,cf)
 if k>0 and t-marks[k]<.1:
  # two frames of the older outline traverse the counter
  crop(0,0,1200*(1-cut(t,marks[k],.1,sm)),1080)
  draw(L(ch,w,100,v=k-1),x,cy,h,orange,sw=5)
  pop()
 if outro<1:
  move(0,-1250*outro,1)
  right=1240+960*(1-intro)
  crop(right-14,150,685,760)
  for j,m in enumerate(r.man):
   y=514+(j-pos)*119
   if -20<y<1080:
    a=clamp(1-abs(y-514)/480)
    glyph(m['id'].replace('WW ','V '),right+24,y,74,white,550,100,a=a*.62,align=0)
  # Orange window acts as the slider's reading head.
  rect(right,452,597,124,orange)
  crop(right,452,597,124)
  for j in range(max(0,k-1),min(k+2,13)):
   glyph(r.man[j]['id'].replace('WW ','V '),right+24,514+(j-pos)*119,74,ink,830,100,align=0)
  pop();pop()
  note('REDRAWN WITH AI',right+3,91,31,white,0)
  note('%02d / 13'%(k+1),right+594,91,31,orange,1)
  ruler(85,1834,985,pos/12,white,orange,50,96)
  pop()
def timeline(t):
 if t<4:opening(t)
 elif t<6.64:press(t)
 elif t<8:word(t)
 elif t<12:archive(t)
 elif t<18:axes(t)
 elif t<20:alternates(t)
 elif t<22:details(t)
 elif t<24:alphabet(t)
 elif t<26:balls(t)
 elif t<28:sparks(t)
 elif t<30:temper(t)
 elif t<32:nightshift(t)
 else:finish(t)

def dial(u,label,info,y=913,col=white,bg=ink,acc=orange,inset=0):
 left=100;right=1820;bx=mix(183,1737,u)
 ruler(left,right,y,u,col,acc,69,110)
 move(bx,y,1)
 rect(-96,-55,192,110,acc)
 glyph(info,0,0,52,bg,780,97,156)
 pop()
def axes(t):
 # Wipe the master with a second separation to preserve the spot orange.
 y=1080*(1-at(t,14.72,15.14,sm))
 if y>0:
  crop(0,0,1920,y);axis_pass(t,ink,white,orange);pop()
 if y<1080:
  crop(0,y,1920,1080-y);axis_pass(t,white,orange,ink);pop()
def axis_pass(t,paper,one,two):
 # Pull through the vertex of the W. Each weight hits the baseline before
 # rebounding into the next master. The ruled scale is the one from the site.
 back(paper);c=r.ctx
 if t<16:
  intro=at(t,12,12.52,sm)
  u=0
  for beat,inc in [(12.82,.22),(13.47,.34),(14.10,.44)]:
   u+=inc*at(t,beat,beat+.45,sm)
  w=round((100+900*u)/10)*10
  k=at(t,15.34,16,sm)

  shake=24*pulse(t,13.12)+29*pulse(t,13.73)+50*pulse(t,14.36)
  ht=362-6*u
  y=595+shake
  text=layer('WEIGHT',960,y,ht,w,98)
  alt=layer('WIDE',960,520,408,1000,80)
  mag=lerp(2600/ht,1,intro)
  x0=mix(text[0][1],960,intro)
  y0=mix(y,540,intro)
  move(960,540,mag,0,x0,y0)
  # The name of the axis is set in the axis itself.
  for i,(q,x,yy,h) in enumerate(layer('VARIABLE',960,237+shake*.41,ht*.792,w,98)):
   a=cut(t,12.26+.042*i,.38)
   lift=cut(t,15.37+.043*i,.31,sm)
   if a and lift<1:
    crop(-50,-200,2020,604)
    draw(q,x,yy-(1-a)*543-530*lift,h,one)
    pop()
  for i,(q,x,yy,h) in enumerate(text):
   if i:
    off=(1-cut(t,12.21+i*.048,.31))*((1 if i%2 else -1)*1230)
   else: off=0
   if i in (0,1,2):
    j=[0,3,1][i];dest=alt[j]
    xx=mix(x,dest[1],k);yy=mix(yy,dest[2],k)+off
    if i==1:yy+=175*sin(k*pi)
    if i==2:yy-=160*sin(k*pi)
    if k>0:
     wdth=98-18*k
     q=L('WEI'[i],1000,wdth);h=mix(h,408,k)
    draw(q,xx,yy,h,two)
   else:
    draw(q,x+900*k,yy-1160*k+off,h,two,angle=k*.26)
  if k:
   q,xx,yy,h=alt[2];draw(q,xx,yy+990*(1-k),h,two)
  pop()
  if t>12.25:
   move(0,310*(1-cut(t,12.25,.4))+310*k)
   dial(u,'WEIGHT',str(w),col=ink if paper==white else white)
   pop()
 else:
  back(white)
  u=at(t,16.25,17.39,sm)
  d=80+45*u
  q=L('WIDE',1000,d)
  h=408+55*u
  exit=at(t,17.46,18,sm)
  w=layer('WIDE',960,520,h,1000,d)[0][1]
  # The growing word pushes a stack of fine outlines away from its edges.
  move(960,540,lerp(1,3.84,exit),-.075*exit,mix(960,w,exit),540-20*exit)
  if t<17.94:
   for i in range(5,0,-1):
    step=i*.052
    f=at(t-step,16.25,17.39,sm)
    if abs(f-u)>.006:
     for sign in [-1,1]:
      draw(L('WIDE',1000,80+45*f),960,520+sign*19*i*sin(u*pi),h,ink,sw=2.5,alpha=.8)
  draw(q,960,520,h,ink)
  a=at(t,16,16.44,ramp)
  move(960,165-260*(1-a)-280*exit,1,-.033*(1-exit))
  stamp('MAKE IT',0,0,139,830,100,orange)
  pop()
  pop()
  move(0,332*(1-cut(t,16,.37))+460*exit)
  dial(u,'WIDTH',str(round(d))+'%',col=ink,bg=white)
  pop()

def alternates(t):
 # An opening W becomes four widths of W. The two following ranks of
 # alternates arrive from opposite sides, with independent movement.
 back(white)
 v=at(t,18,18.51,sm);wi=at(t,18.05,18.51,sm)
 k=at(t,19.58,20.05,sm)
 for n,(ch,tag,order) in enumerate([('W','cv04',[0,1,2,3]),('A','cv01',[0,1,2]),('M','cv03',[0,3,1,2])]):
  y=[248,566,879][n]
  beat=18.04+n*.14
  if n and t<beat:continue
  # Scaled by cap height across each row. Keep the natural differences of width.
  qs=[L(ch,830+170*(1-v),125-25*wi,f=tag+'='+str(j)) for j in order]
  h=[281,277,279][n]
  total=sum(q[1] for q in qs)*h/1000
  gap=(1690-total)/(len(qs)-1)
  x=115
  for i,q in enumerate(qs):
   half=q[1]*h/2000
   xx=x+half
   x+=2*half+gap
   a=cut(t,beat+.044*(i if n!=1 else 2-i),.41)
   theta=0;ht=h
   if i==n==0:
    xx=mix(960,xx,v);yy=mix(540,y,v);ht=lerp(463*3.84,h,v)
   else:
    xx+=(1-a)*(2000 if n!=1 else -2000)
    yy=y
   lift=at(t,19.51+.044*i+.058*n,19.84+.044*i+.058*n,sm)
   yy-=1220*lift
   if lift>=1:continue
   # A diagonal sweep of orange isolates a form while all remain visible.
   col=blend(ink,orange,clamp(1.6-abs((t-18.75)*5-i-.55*n)*1.45))
   draw(q,xx,yy,ht,col)
 top=cut(t,18.31,.26)
 if top and k<1:
  note('ALTERNATES',960,54-162*k,31,ink,a=top)
 if t>=19.64:handstrips(t)

def handstrips(t):
 # Strips printed from the HSET forms of the font. Independent inertia and
 # pitch reveal a poster composition rather than a sample editor panel.
 u=at(t,20.23,21.44,sm)
 exit=at(t,21.57,22.04,sm)
 for i,s in enumerate(['FALSE','DETAILS']):
  a=cut(t,19.68+i*.145,.52)
  if not a:continue
  sign=(-1)**i
  y=[289,727][i]+sign*(1-a)*426
  height=[348,301][i]
  w=[900,770][i]
  angle=sign*(-.057-.048*u+.19*(1-a)+.62*exit)
  run=L(s,w,99,hd=100*u,f='HSET=1',tr=7)
  hd=height*run[1]/2000
  x=[883,1015][i]+sign*((1-a)*2260+2460*exit)
  move(x,y,1+.035*pulse(t,20.12+i*.13),angle)
  rect(-hd-66,-height*.623,hd*2+132,height*1.246,orange if not i else ink)
  draw(run,0,0,height,ink if not i else white)
  pop()
 c=cut(t,19.98,.32)
 if c:
  move(960,990+(1-c)*226+220*exit)
  note('HAND SETTING',-460,0,32,ink,0)
  ruler(-124,312,0,u,ink,orange,42,35)
  note(str(round(100*u))+'%',450,0,33,ink,1)
  pop()

def details(t):
 back(white)
 handstrips(t)
 if t>21.71:
  # Wipe along the cut of the paper.
  move(960,540,1,.32)
  width=2210*at(t,21.71,22,sm)
  rect(-width/2,-1260,width,2520,ink);pop()

def alphabet(t):
 back(ink)
 # The last O is our camera target, and becomes the chrome bearing.
 chars=['ABCDEFGHI','JKLMNOPQR','STUVWXYZ','ĄĆĘŁŃÓŚŹŻ']
 rows=[169,415,657,910]
 hs=[201,202,202,163]
 parts=[]
 for i,s in enumerate(chars):
  letters=layer(s,960,rows[i],hs[i],790,103,tr=54)
  for j,(c,chunk) in enumerate(zip(s,letters)):
   p,x,y,h=chunk
   v=at(t,22+.036*(i*3+(j if i%2==0 else 8-j)),22.46+.036*(i*3+(j if i%2==0 else 8-j)),ramp)
   if c=='O':ox=x;oy=y
   parts.append((i,c,p,x,y,h,v))
 u=at(t,23.19,23.92,sm)
 move(960,540,lerp(1,9.55,u),-.07*sin(u*pi),mix(960,ox,u),mix(540,oy,u))
 for i,c,p,x,y,h,v in parts:
  if v>0:
   x+=(1-v)*(800 if i%2 else -800)
   y+=(1-v)*(929 if i<2 else -929)
   h*=1+.8*(1-v)
   col=orange if i==3 else white
   if c=='O':col=blend(white,yellow,at(t,22.94,23.33))
   draw(p,x,y,h,col,angle=(1-v)*.59)
 pop()
 if t>23.71:
  a=at(t,23.71,24,sm)
  circ(960,540,1260*a,yellow)

@lru_cache(None)
def plate(key):
 return r.pic(str(r.root/'specimen'/'posters'/(key+'.webp')))
def paste(src):
 c=r.ctx;c.set_source_surface(src,0,0)
 p=c.get_source();p.set_filter(ca.FILTER_BILINEAR);p.set_extend(ca.EXTEND_PAD)
 c.paint()
def duotone(src,col,pad):
 # Physical edge of the A3 image tapers into the matching solid ink.
 # Leave only the centre exposed so no extended pixels streak across the mat.
 c=r.ctx;back(col);c.save();clip(0,0,src.get_width(),src.get_height())
 grad=ca.LinearGradient(0,0,src.get_width(),0)
 for pos,a in [(0,0),(pad,1),(1-pad,1),(1,0)]:
  grad.add_color_stop_rgba(pos,0,0,0,a)
 c.set_source_surface(src,0,0)
 c.mask(grad)
 c.restore()
def bearing(x,y,radius,angle,right):
 c=r.ctx
 move(x,y,radius/247,angle,760 if right else 262,757)
 c.arc(760 if right else 262,757,246,0,tau);c.clip()
 paste(plate('balls'));pop()
def balls(t):
 # The O opens onto the yellow poster. Two photographs of the actual
 # bearings roll in toe-to-toe before opening the centre for the lettering.
 back(yellow)
 a=at(t,24,24.32,lambda u:clamp(u)**1.68)
 b1=cut(t,24.32,.64)
 bounce=.063*sin(3*pi*clamp((t-24.32)/.67))*pulse(t,24.32,3.7)
 spread=mix(1480,432,a)+514*(b1+bounce)+25*sm(t-25.1)
 z=at(t,25.45,26,lambda u:clamp(u)**2.65)
 # Find the optical centre of the O inside the OF badge, in camera space.
 of=layer('OF',0,0,154,890,96)
 tx=of[0][1]
 angle=-.16+.24*z-.66*(1-cut(t,24.7,.44))
 move(960,540,lerp(1,28,z),-angle*z,960+tx*cos(angle)*z,540+tx*sin(angle)*z)
 if z<.85:
  for i,wording in enumerate(['BALLS','STEEL']):
   # Register each line against the top and foot of the yellow stock.
   h=294
   for j,(p,x,y,ht) in enumerate(layer(wording,960,213+655*i,h,991,88)):
    u=cut(t,24.32+.20*i+.04*(j if not i else 4-j),.47)
    dy=(1-u)*(1 if i else -1)*560
    if u:draw(p,x,y+dy,ht,ink)
  for right in [False,True]:
   direction=1 if right else -1
   bearing(960+direction*spread,540,432-25*b1,(spread-944)/432*direction,right)
 # Spin the same small black seal between BALLS and STEEL.
 a=cut(t,24.61,.42)
 if a:
  move(960,540,a+.12*sin(a*pi),angle)
  circ(0,0,160,ink)
  circ(0,0,145,yellow,4)
  for p,x,y,h in of:draw(p,x,y,h,yellow)
  pop()
 pop()

rng=random.Random(117)
spray=[(rng.uniform(0,.57),rng.uniform(.21,.74),rng.uniform(650,2550),rng.uniform(-.95,.72),
        rng.choice([-1,1]),rng.uniform(2,5),rng.uniform(.72,1.2)) for _ in range(285)]
def shower(t):
 c=r.ctx
 c.save();c.set_operator(ca.OPERATOR_ADD)
 for start,life,speed,ang,d,warm,mag in spray:
  sec=t-start
  if not 0<sec<life:continue
  dx=cos(ang)*d*speed;dy=sin(ang)*speed
  x=960+210*d+dx*sec
  y=341+dy*sec+sec**2*700
  if x<0 or x>1920:continue
  alpha=(1-sec/life)**.73
  c.move_to(x,y);c.line_to(x-dx*.019*mag,y-(dy+1400*sec)*.019*mag)
  c.set_line_width(warm*alpha);color('ffb01b',alpha);c.stroke()
  circ(x,y,warm*alpha,white,a=alpha)
 c.restore()
def sparks(t):
 # Start inside the visor. The opening in the mask is the only window for SPARKS.
 back(ink)
 k=at(t,26.14,26.94,sm)
 rise=at(t,26,26.18,sm)
 z=at(t,27.51,28,sm)
 c=r.ctx
 move(960,540,1+.08*z,-.08*z,960,540)
 move(960,540-213*k-1410*z,lerp(6.7,1.03,k),0,512,555)
 duotone(plate('weld'),'f60000',.085)
 crop(304,466,414,177)
 for j,(q,x,y,h) in enumerate(layer('SPARKS',512,555,88,920,94)):
  u=cut(t,26.0+j*.025,.226)
  draw(q,x,y+144*(1-u),h,yellow)
 pop();pop()
 if rise<1:back(ink,1-rise)
 if t<27.75:shower(t-26.44)
 if t>26.62:
  # FLY leaves an echo in each side of the poster.
  u=at(t,26.68,27.18,ramp)
  for i in [-2,-1,0,1,2]:
   off=i*(755+102*(1-u))
   for j,(q,x,y,h) in enumerate(layer('FLY',960,804,346,1000,95)):
    a=cut(t,26.67+.052*j+.047*abs(i),.41)
    if a:
     draw(q,x+off,y+(1-a)*711-z*1162,h,yellow,sw=4.6 if i else 0,alpha=(1 if i==0 else .94))
 pop()
 if t>=27.55:
  # The blue ink comes in on the same diagonal as the hardening-shop ribbon.
  v=at(t,27.55,28,sm)
  move(960,540,1,-.119)
  rect(-1380,663-1340*v,2760,1560,blue)
  pop()
  crop(0,0,1920,1080)
  move(960,540,1,-.119)
  clip(-1380,663-1340*v,2760,1560)
  c.rotate(.119);c.translate(-960,-540)
  temper(t)
  pop()
def ribbon(y,theta,dd,scale=1):
 move(960,y,scale,theta)
 rect(-1820,-82,3640,164,orange)
 glyph('AT THE HARDENING SHOP',dd,0,97,ink,860,108,1725)
 pop()
def temper(t):
 # The portrait pushes against the orange type. The final line of type turns
 # into the conveyor of NIGHT SHIFT, taking the lens along with it.
 c=r.ctx;back(blue)
 u=at(t,27.66,28.57,ramp)
 g=at(t,29.58,30,sm)
 zoom=lerp(1.57,1.21,u)-.057*sm(t-28.4)
 move(1435+(1-u)*320,491+g*1215,zoom,.16*(1-u)-.066-.04*(t-28),514,718)
 duotone(plate('worker'),'0a0af8',.094);pop()
 # Paper on top of the blue ink, then a drag against the worker's goggles.
 for n,(s,y,h,w) in enumerate([('I LOST',191,267,950),('MY',449,223,930),('TEMPER',697,236,980)]):
  time=27.90+n*.195
  wgt=w-135*exp(-6*max(t-time,0))
  q=L(s,wgt,86,hd=78,f='HSET=1')
  h=min(h,992*1000/q[1])
  step=cut(t,time,.46)
  if not step:continue
  a=step
  xx=578+((1-a)*-1220 if n!=1 else (1-a)*1280)-1460*cut(t,29.48+.064*n,.5,sm)
  move(xx,y+.5*13*sin(n*pi*.55),1,.053*(1-step)*(-1)**n)
  draw(q,0,0,h,orange)
  pop()
 p=cut(t,28.49,.63)
 if p:
  ribbon(mix(934+434*(1-p),540,g),mix(-.077,0,g),2230*(1-p),1+.08*g)
def nightshift(t):
 back(night)
 # The two translations counter-roll in lanes with deliberately opposed
 # weight ramps. Every glyph is positioned with the matching advances.
 shift=cut(t,30,.39)
 exit=at(t,31.55,32,sm)
 sign=at(t,30,31.7,sm)
 for i in range(-5,6):
  col=ice if i else acid
  y=540+167*i
  flip=1 if i%2==0 else -1
  speed=1-cut(t,30+.064*abs(i),.72)
  u=clamp(.49-.116*i+.44*sin((t-30)*pi*1.27+i*.73))
  w=150+850*u
  s='NIGHT SHIFT' if i%2==0 else 'NOCNA ZMIANA'
  if i==0:w=990
  d=123 if not i else 104
  q=L(s,w,d,s=-5 if i%2==0 else 0)
  h=154 if not i else 141
  size=q[1]*h/1000+78
  x=960+(speed*1311+(t-31)*178)*flip
  if i==0:x=960+1440*speed
  stagger=at(t,31.34+abs(i)*.064,31.89+.02*abs(i),sm)
  x+=flip*stagger*2200
  y+=exit*110*i
  crop(0,y-82,1920,164)
  for j in range(-4,5):
   xx=x+j*size
   if -size*.5<xx<1920+size*.5:draw(q,xx,y,h,col,sw=2.4 if i and j else 0)
  pop()
 if shift<1:
  crop(0,0,1920*(1-shift),1080)
  ribbon(540,0,-2000*shift,1.08)
  pop()
 if t>31.5:final_ink(t)
def signature(y,width,dx=0,stroke=0,col=white):
 c=r.ctx
 s=width/747.431007
 move(960+dx,y,s,0,373.7155,50)
 for i,(x,p) in enumerate(b.footer()):
  move(x,0);c.append_path(p);color(col)
  if stroke:
   c.set_line_width(stroke/s);c.stroke()
  else:c.fill()
  pop()
 pop()
def final_ink(t):
 # Opposing passes of the real footer lockup. One remains as the signature.
 a=at(t,31.55,32,sm)
 if t<32:
  rect(0,540-570*a,1920,1140*a,ink)
  crop(0,540-570*a,1920,1140*a)
 for i in [-3,3,-2,2,-1,1,0]:
  step=at(t,31.56+.045*abs(i),32+.042*abs(i),ramp)
  collapse=at(t,32.12-.014*abs(i),32.94-.035*abs(i),lambda x:sm(x*x))
  if i and collapse>=1:continue
  opacity=1-collapse
  y=540+(1-collapse)*250*i
  dx=((2010 if i%2 else -2010)*(1-step))*(1 if i>=0 else -1)
  sign=1 if i%2 else -1
  dx+=sign*260*opacity*sin(pi*collapse)
  if not i:dx=-2000*(1-step)-37*collapse
  signature(y,1720,dx,(2.6 if i else 0),blend(orange,ink,collapse) if i else white)
 if t<32:pop()
def finish(t):
 back(ink)
 final_ink(t)
 p=cut(t,32.92,.19)
 if p:
  side=54*p+48*pulse(t,33,23)
  rect(1824-side*.5,629-side*.5,side,side,orange)
 k=cut(t,32.98,.56)
 if k:
  # The URL is set from the actual font and left on screen for the last 2.6 s.
  crop(0,726,1920,164)
  glyph(b.URL,960,777+177*(1-k),58,orange,635,98,1720,tr=9)
  pop()
  r.seal(960,242,130*k,orange,angle=(k-1)*.78)
