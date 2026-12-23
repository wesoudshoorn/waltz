from screen import *
from timeline.timeline import stamp
import section.section as beam
import rollerfilm as roll
from functools import lru_cache

# One camera for the zero and the beam. Work in projected coordinates so the
# aperture follows the photographed A without a lateral whip on the way in.
digits=centers('90',928,95,-17)
age=[L(label,816,wdth,tr=-21) for label,wdth in [('YEARS',80),('OLD?',114.55)]]
age_h=264
row_offset=154
# The two lines measure 572 px. Give the round tops and bottoms 9 px extra.
numeral_h=2*row_offset+age_h+18
age_gap=56
def anchor():
 nine,zero=digits
 total=(zero[1]-nine[1]+(nine[0][1]+zero[0][1])*.0005)*numeral_h
 box=max(run[1] for run in age)*age_h*.001
 return 960+(total-box-age_gap)/2-zero[0][1]*numeral_h*.0005
zero_x=anchor()

def beam_photo(t):
 # Camera scale and centre are shared across the cut at beat 8.
 u=ev(t,6.48,8.04)
 out=ev(t,8.04,9.64)
 s=zoom(129/160,2.48,ev(t,6.28,7.9))*zoom(1,.84375/2.48,out)
 x=mix(zero_x,960,u)
 px=mix(491,1024,out);py=mix(mix(473,490,u),493,out)
 if t<8:
  r.photo('np28',px,py,s,x,540,a=at(t,4.55,5.94))
  return
 h=mix(1080,420,out)
 crop(0,540-h/2,1920,h)
 # The original photo crops the H. Preserve its edge and let the existing
 # registered contour extend past the negative into the black margin.
 left=x-px*s
 crop(left,0,2048*s,1080)
 r.photo('np28',px,py,s,x,540)
 pop()
 wipe=glide(t,8.87,11.58)
 if wipe:
  crop(0,0,1920*wipe,1080)
  r.photo('np28',px,py,s,x,540,a=0,outline=1,col=hot,weight=4)
  pop()
 pop()

def question(t):
 back(ink)
 if t<3:
  s=glide(t,0,1.24)
  m=1.0+3.1*(1-s)
  move(960,540,m,0,960,mix(583,540,s))
  top=L('CAN A NEW',760,92,tr=-18)
  low=L('TYPEFACE BE',760,92,tr=-18)
  h=212
  y=540-127*glide(t,.8,1.7)
  draw(top,960,y,h,light)
  crop(0,y+119,1920,278);draw(low,960,y+253-254*(1-glide(t,.94,1.94)),h,light);pop()
  pop()
  return
 nine,zero=digits
 big=zoom(1690,numeral_h,glide(t,3,4.28))
 cx=mix(960+zero[1]*big,zero_x,glide(t,3.15,4.3))
 u=ev(t,6.48,8.04)
 projected=mix(cx,960,u)
 z=zoom(1,16.6,u)
 # The mask scales through the aperture, while the texture beneath it
 # stays on the same optical axis and takes a shorter, gentler push.
 if t>4.55:
  crop(projected-z*big*.151,540-z*big*.346,z*big*.302,z*big*.692)
  beam_photo(t)
  pop()
 move(projected,540,z,0,cx,540)
 draw(nine[0],cx+(nine[1]-zero[1])*big,540,big,light)
 draw(zero[0],cx,540,big,light)
 right=cx+big*zero[0][1]*.0005+age_gap
 for j,run in enumerate(age):
  e=glide(t,3.5+j*.45,4.5+j*.45)
  if e:
   y=540+(2*j-1)*row_offset
   crop(right-1,y-155,900*e,310)
   draw(run,right,y,age_h,light,align=0);pop()
 pop()
def stamp_scene(t):
 back(ink)
 if t<12:
  beam_photo(t)
  for j,ss in enumerate(['I FOUND THESE LETTERS','IN MY LIVING ROOM.']):
   a=glide(t,8.25+j*.27,9.47+j*.27)
   fit(ss,960,(-99+259*a) if j==0 else (1179-259*a),1510 if j==0 else 1360,light,810 if j==0 else 450,92,-13)
 else:
  i=min(3,int(t-12))
  code=['ref06a','rail36','rail37','np28'][i]
  title=['1934','1936','1937','NP 28'][i]
  q=L('A',550,100,f='ss11=1')
  # Register the same letter as each source changes on the snare.
  h=490.+36*(t-12)
  x=1248
  if t>=15:h+=490*ev(t,15,16)
  crop(744,0,1176,1080)
  stamp(code,x,540,h)
  draw(q,x,540,h,hot,sw=6)
  pop()
  move(0,0,1)
  fit(title,62,515,600,light,890,87,-16,0)
  text('RAIL' if i<3 else 'BEAM',66,307,38,hot,600,99,al=0)
  text('HUTA KRÓLEWSKA',66,744,42,light,520,98,al=0)
  for k in range(4):rect(66+k*150,861,136,8,hot if k==i else '555653')
  pop()
  # The photographic band closes to the height of the hot web.
  a=ev(t,15.18,16)
  if a:
   rect(0,540-145*a,1920*a,290*a,hot)
   rect(0,0,1920,395*a,ink);rect(0,1080,1920,-395*a,ink)
MARK='HUTA KRÓL. NP 28'
Q=L(MARK,733,80,tr=-9)
# Lettered band shared by die, web and dimensioned profile.
cap=66; span=Q[1]*cap/1000
def cylinder(q):
 # Bend each flattened outline about the roll axis. Even a vertical edge or a
 # tiny curve chord needs its final vertex. Dropping these closes counters.
 c=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 c.set_tolerance(.15);c.append_path(q[0])
 contours=[]
 def edge(x,y):
  a,b=pts[-1]
  n=max(1,ceil(abs(x-a)/1.6))
  pts.extend((a+(x-a)*i/n,b+(y-b)*i/n) for i in range(1,n))
  pts.append((x,y))
 for kind,p in c.copy_path_flat():
  if kind==ca.PATH_CLOSE_PATH:
   if len(pts)>2:
    if pts[-1]!=pts[0]:edge(*pts[0])
    contours.append(np.asarray(pts))
   continue
  x,y=(p[0]-q[2])*cap*.001,(p[1]-500)*cap*.001
  if kind==ca.PATH_MOVE_TO:pts=[(x,y)]
  else:edge(x,y)
 return contours
die=cylinder(Q)
def support_roll(radius,overhang,travel):
 # The axis runs towards the viewer. Hold the far end beneath the incoming
 # web and let the near end project beyond its front edge. Each face turns
 # at the linear feed speed / radius, including the smaller guide rolls.
 c=r.ctx
 depth=roll.DEPTH+overhang
 move(0,roll.DEPTH/2+roll.THICK+overhang+radius*roll.PROJ)
 c.save();c.scale(1,roll.PROJ)
 c.new_path()
 c.arc(0,-depth/roll.PROJ,radius,pi,tau)
 c.arc(0,0,radius,0,pi)
 c.close_path();c.restore()
 barrel=c.copy_path();color('434440');c.fill_preserve()
 c.save();c.clip()
 # Two narrow strips of reflected light give the barrel its curvature.
 rect(-radius,-depth-radius,radius*.18,depth+2*radius,ink,.44)
 rect(.46*radius,-depth-radius,radius*.17,depth+2*radius,light,.19)
 c.restore()
 c.append_path(barrel);color(light);c.set_line_width(2);c.stroke()
 c.scale(1,roll.PROJ);c.rotate(travel/radius)
 roll._disk(r,0,0,radius,ink)
 if radius==roll.R:
  roll._disk(r,0,0,radius-14,None)
  roll._disk(r,0,0,68,roll.BOX)
  roll._disk(r,0,0,40,ink)
  for i in range(6):
   roll._disk(r,114,0,12,roll.BOX if i else hot,light if i else hot)
   c.rotate(tau/6)
  rect(-8,-40,16,17,light)
  c.new_path();c.arc(0,0,radius-14,-.5,.5);color(hot);c.set_line_width(9);c.stroke()
 else:
  roll._disk(r,0,0,14,roll.BOX)
  rect(-3,-radius,6,13,light)
 pop()
def rollers(t):
 back(ink)
 s=1080/620
 show=glide(t,16,17.35)
 # Fixed pitch on the moving strip. Friction slows on the final impression.
 phase=clamp((t-16)/7.4); d=202-roll.PITCH*(1-(1.2*phase if phase<2/3 else 1-.2*(3*(1-phase))**2))
 d+=46*at(t,23.4,24.3)
 x=250
 c=r.ctx
 rel=ev(t,22.85,24.75)
 sc=zoom(s,2.69,rel)
 # Pan in screen coordinates. Interpolating the origin in millimetres while
 # also enlarging the projection sends the final 8 beyond the edge.
 target=mix((x+d+span/2)*s,960,rel)
 move(target-(d+span/2)*sc,540-10.5*s*(1-rel),sc)
 move(0,410*(1-show)+315*rel)
 for j in range(10):
  move(249+137*j,0);support_roll(44,43,d);pop()
 support_roll(roll.R,13,d)
 pop()
 rect(-1380,-77,3000,175-21*rel,hot)
 rect(-1380,77,3000,21,'000000',.34*(1-rel))
 roll._line(r,[(-1300,-88),(-53,-88),(0,-76),(-1300,-76)],hot,fill=True)
 for j in range(3):
  xx=-245+24*j
  roll._line(r,[(xx,-16),(xx+11,0),(xx,16)],ink,4)
 crop(0,-77,1700,154)
 for u in (d,):
  if u+span>=0:draw(Q,u,0,cap,ink,align=0)
 pop()
 move(0,-400*(1-show));roll._roller(r,True,d%roll.PITCH,die);pop()
 pop()
 a=glide(t,16.68,17.63)-ev(t,21.84,22.94)
 if a:
  crop(935,0,930*a,360)
  text('HUTA KRÓLEWSKA',943,142,88,light,850,91,al=0,tr=-14)
  text('STEEL MILL    /    CHORZÓW',946,253,37,light,485,al=0);pop()
  # Keep the leader in the white margin above the reversed cut, even over Ó.
  x=605
  line((x,86),(x+271*a,86),2,light,a);line((x,86),(x+43*a,86),2,ink,a)
  circ(x,86,9*a,hot)
  text('REVERSED CUT',839,933,38,light,555,al=0,a=a)
  text('RAISED LETTERS',1852,933,38,light,555,al=1,a=a*glide(t,20,21))
  ww=at(t,20,21.8)
  line((1192,936),(1192+229*ww,936),3,light,a)
  if ww:poly([(1421,936),(1395,922),(1395,950)],light,light,1,a*ww)

# A covariant projection carries the original raised inscription from plan
# onto the web. Its flange then faces the viewer and becomes the font's I.
def profile(t):
 c=r.ctx
 op=ev(t,24.75,26.6)
 turn=ev(t,24.77,28.45)
 morph=ev(t,29,30.88)
 theta=pi/2*(1-turn)
 phi=.47*sin(turn*pi)
 sc=hi(154*2.69/238,2.65,op)+.24*morph-.27*sin(turn*pi)**2
 lg=mix(1180,480,op)
 X=np.array([cos(theta),sin(theta)*sin(phi)])*sc
 Y=np.array([0,cos(phi)])*sc
 Z=np.array([sin(theta),-cos(theta)*sin(phi)])*sc
 mid=np.array([960.,540.])-Z*lg*.5
 def p(x,y,z=0):return mid+x*X+y*Y+z*Z
 back(blend(ink,light,ev(t,24.85,26.45)))
 base=blend(hot,'e3e2dc',op)
 if turn<1:
  vals=[(-59.5,-140),(59.5,-140),(59.5,-127),(5.05,-119),(5.05,119),(59.5,127),(59.5,140),(-59.5,140),(-59.5,127),(-5.05,119),(-5.05,-119),(-59.5,-127)]
  poly([p(x,y,lg) for x,y in vals],light,ink,3)
  for j in [6,5,8,4,3,2,1,0]:
   x,y=vals[j],vals[(j+1)%12]
   col=light if j in (0,5) else 'c8c8c2'
   if j!=3: col=blend(ink,col,op)
   poly([p(*x),p(*x,lg),p(*y,lg),p(*y)],base if j==3 else col,ink,3)
   if j==3 and turn<.9999:
    c.save()
    c.transform(ca.Matrix(*Z,*Y,*p(5.05,0,lg*.5)))
    H=hi(cap*238/154,40,op)
    draw(Q,0,0,H,ink)
    c.restore()
 coords=[]
 for j,(a,b) in enumerate(zip(beam.source,beam.dest)):
  pts=(a*(1-morph)+b*morph).reshape(-1,2)
  if j==0:c.new_path();c.move_to(*p(*pts[0]))
  elif len(pts)==3:c.curve_to(*(v for point in pts for v in p(*point)))
  else:c.line_to(*p(*pts[0]))
 c.close_path()
 sh=c.copy_path()
 color(light);c.fill_preserve();c.save();c.clip()
 for n in range(-1400,2020,15):line((n,1080),(n+921,0),2,ink)
 c.restore();c.append_path(sh);color(ink);c.set_line_width(4);c.stroke()
 half=hi(59.5,88.2,morph)*sc
 v=140*sc
 a=ev(t,27.34,28.39)-ev(t,30.7,31.9)
 if a>0:
  lo=540-v;left=960-half;u=960+half
  for sign in (-1,1):
   y=540+sign*v
   line((left-a*188,y),(u+a*188,y),2,ink,.54*a)
   x=960+half*sign
   line((x,lo-a*121),(x,1080-lo+a*95),1.7,ink,.54*a)
   line((x-13,lo-89),(x+13,lo-115),3,ink,a)
   line((x-17*sign,lo-102),(960+sign*55,lo-102),2,ink,a)
   line((u+120,y),(u+120,540+sign*50),2,ink,a)
   line((u+107,y+13),(u+133,y-13),3,ink,a)
  line((960,lo-55),(960,1080-lo+80),2.5,hot,a,(23,7,4,7))
  text(str(round(mix(119,630,morph))),960,lo-102,40,ink,590,a=a)
  text(str(round(mix(280,1000,morph))),u+120,540,40,ink,590,a=a)
  for on,(l1,l2) in enumerate([('NP 28','MILLIMETRES'),('BARRED I','FONT UNITS')]):
   e=ev(t,29.4,29.65)
   aa=a*(e if on else (1-e))
   text(l1,89,522,82,ink,865,90,aa,0,-10)
   text(l2,92,621,32,ink,480,100,aa,0,46)
   text('CV09' if on else 'SECTION',1830,545,39,ink,530,100,aa,1,46)
 if t>=30.64:
  b=ev(t,30.64,32)
  crop(0,0,1920,1080*b)
  draw(L('I',820,100,f='cv09=1'),960,540,809.2,ink)
  pop()
def story(t):
 if t<8:question(t)
 elif t<16:stamp_scene(t)
 elif t<24.75:rollers(t)
 else:profile(t)
