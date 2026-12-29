from specimen import *
import magazine.magazine as mag
import night.night as nt
mag.blue=BLUE;mag.yellow=YEL
nt.pink=PINK;nt.blue=BLUE;nt.black=DARK

# The selected glyph run stays registered to the same masthead on the page.
def front(f):
 crop(0,-437,624,874)
 img=r.pic(str(r.root/'specimen/posters/worker.webp'))
 sourcepic(img,312,-437,624/img.get_width(),img.get_width()/2,0)
 mag.tint(0,-437,0,-201,[(0,.0,.45),(1,0,0)],0,-437,624,248)
 rect(0,-437,624,874,BLUE,1-ev(f,80,81))
 draw(mast,312,-351,mh,YEL)
 a=ev(f,80.43,81.39)
 if a:
  text('ON WORK AND PLAY',22,-266,20,YEL,640,100,a,0,25)
  mag.edition(540,-221)
  rect(465,363,137,55,light)
  rng=random.Random(28);x=473
  while x<591:
   w=rng.choice([1.7,1.7,2.4,4.4]);rect(x,371,w,39,ink);x+=w+rng.choice([1.5,2,3])
  mag.tint(0,0,29,0,[(0,0,.38),(.2,1,.1),(.5,0,.21),(1,1,0)],0,-437,31,874)
 pop()

# Four numerals give the hands room. The pivot becomes the spindle.
def dial(f):
 x=312
 minutes=53+7*ev(f,83.9,86.6)
 rect(0,-437,624,874,BLUE)
 circ(x,0,253,mag.paper)
 for j,n in enumerate(('12','3','6','9')):
  a=j*pi/2
  text(n,x+194*sin(a),-194*cos(a),50,BLUE,820,99,tr=-10)
 for angle,length,thick in [(tau*(4+minutes/60)/12,117,21),(tau*minutes/60,147,11)]:
  move(x,0,1,angle);rect(-thick/2,-length,thick,length+8,DARK);pop()
 circ(x,0,20,YEL)
def spread(f):
 rect(-624,-437,624,874,mag.paper)
 for j,(s,y,w,wd) in enumerate([('TIME TO',-187,440,95),('CLOCK',-50,920,96),('OFF',137,960,125)]):
  u=glide(f,83.14+j*.25,84.09+j*.25)
  crop(-576,-334,530*u,641)
  mag.fit(s,-312,y,510,BLUE,w,wd)
  pop()
def record(f):
 # A single bevel and three widely spaced run-out bands. No fine
 # concentric engraving that would shimmer in the compressed print.
 move(a=(f-49)*.060)
 circ(0,0,463,DARK)
 for rad in (278,351,421):
  circ(0,0,rad,'332e3b',2.4)
  for b in (0,pi):
   nt.arcbar(rad,b+.13,.48,PINK,3.3)
 pop()
 circ(0,0,228,PINK)
 # The times on the label hand off to the two printed name strips.
 # Fit both times comfortably inside the tangent to the bottom corner.
 for side,number in ((-1,'23:00'),(1,'06:00')):
  fit(number,0,side*76,277,DARK,860,95,-13)
 circ(0,0,12,BLUE)
def journal(t):
 c=r.ctx
 a=ev(t,80.04,81.85)
 o=ev(t,82.48,84.01)
 u=ev(t,85.66,88.)
 back(blend(BLUE,YEL,ev(t,80.05,81.06)))
 # A repeating row of printed jackets becomes the two-page spread.
 scale=zoom(270/mh,1.035,a)*zoom(1,1.022,o)*zoom(1,2.33*279/253,u)
 offset=312*(1-o)+312*u
 tilt=-.097*a*(1-o)+.028*o*(1-u)
 y=mix(-351+55/scale,0,a)
 move(960,540,scale,tilt,offset,y)
 if a>.18 and o<1:
  for side in [-1,1]:
   move(312+side*(694+743*o),side*48,1,side*.011,312,0)
   for j in range(9):rect(-5-j*1.5,-421-j*1.5,623+3*j,871+3*j,ink,.043)
   front(t)
   pop()
 if a<1:
  rect(-2000,-1337,4600,900,BLUE,1-glide(t,80.17,81.0))
 for j in range(11):
  v=1.65*j
  rect(9-v,-418-v,624+2*v,876+2*v,ink,.044*a)
 rect(3,-435,624,881,ink,a)
 if o:
  dial(t)
  mag.tint(0,0,77,0,[(0,0,.32),(.06,0,.21),(.5,0,.05),(1,0,0)],0,-437,77,874)
 co=cos(pi*o)
 if abs(co)>.00001:
  c.save();c.scale(abs(co),1)
  if co>=0:
   front(t)
   rect(0,-437,624,874,ink,.3*sin(pi*o))
  else:
   for j in range(10):
    v=2*j;rect(-622-v,-426-v,622+v,874+v*2,ink,.037)
   spread(t)
   rect(-624,-437,624,874,ink,.34*sin(pi*o))
   mag.tint(-58,0,0,0,[(0,0,0),(.66,0,.09),(1,0,.28)],-58,-437,58,874)
  c.restore()
 pop()
 # Carry the clock around the spindle. Both dials share the same centre,
 # radius, angular velocity and direction at the cut.
 u2=ev(t,86.45,88)
 if u2:
  x=960+scale*(312-offset)*cos(tilt)+scale*y*sin(tilt)
  y=540+scale*(312-offset)*sin(tilt)-scale*y*cos(tilt)
  move(x,y,scale,tilt)
  # Open the blue of the right page to the full frame.
  rect(-1230,-900,2460,1800,BLUE,u2)
  circ(0,0,253,DARK,0,u2)
  circ(0,0,125*ev(t,86.88,88),PINK,0,u2)
  circ(0,0,20-13*u2,BLUE,0,u2)
  pop()
# After the record: the posters of the site, pasted up on the same blue. The record shrinks onto the
# steel ball of the first one (clock, record and ball share one round form), five more go up on
# sixteenths, and two are built up in layers on top: ROOM line by line, then the mark with its guides.
# build.sh prints them into posters/ from dist/specimen/posters; plates.py makes the two plates.
SHEET=640;SHEET_W=SHEET*700/990;HERO=1000
# name, centre on the wall, tilt, the beat it lands on
WALL=(('balls',958,252,-.012,88),('waltz',250,262,.02,89.25),('weld',1672,246,-.017,89.5),
      ('temper',262,838,-.014,89.75),('metal',1664,826,.016,90),('shift',968,842,.01,90.25))
FOCUS=1.5
BALL=(960+(.309-.5)*SHEET_W*FOCUS,540+(.271-.5)*SHEET*FOCUS,.18*SHEET_W*FOCUS)
ROOM_ON=90.5;ROOM_LINES=((300,91),(341,91.25),(382,91.5),(423,91.75),(464,92))
MARK_ON=93;LEAVE=(95.1,96.03)
@lru_cache(None)
def sheet(name):return r.pic(str(Path('posters')/(name+'.png')))
def paste(name,x,y,h,tilt,t,land,uncover=None,creep=0):
 # A sheet comes down from above its place, a quarter larger and turned, and is flat on the beat.
 q=clamp((t-land+.17)/.17)
 if q<=0:return
 q=1-(1-q)**3;w=h*700/990;c=r.ctx
 # creep lets the two large sheets come slowly closer while their lettering arrives.
 move(x,y,(1+.3*(1-q))*(1-.012*bump(t,land+.02,.02,.3))*(1+creep*clamp((t-land)/2.5)),tilt+.09*(1-q)*(1 if tilt>0 else -1))
 for j in range(6):
  v=2.4*j*h/884;rect(-w/2-v+3,-h/2-v+9,w+2*v,h+2*v,ink,.036*q)
 def lay(img):
  c.save();c.translate(-w/2,-h/2);c.scale(w/img.get_width(),h/img.get_height())
  c.set_source_surface(img,0,0);c.get_source().set_filter(ca.FILTER_GOOD)
  c.paint_with_alpha(min(1,q*2.5));c.restore()
 c.save();c.rectangle(-w/2,-h/2,w,h);c.clip()
 lay(sheet(name+'-plate' if uncover is not None else name))
 if uncover:
  # The lettering is the finished poster, seen through windows given in its own 700 x 990 units.
  c.save();c.translate(-w/2,-h/2);c.scale(w/700,w/700)
  for box in uncover:c.rectangle(*box)
  c.restore();c.clip();lay(sheet(name))
 c.restore()
 pop()
def room_windows(t):
 out=[(0,base-37.5,700,41) for base,on in ROOM_LINES if t>=on-.02]
 if t>=ROOM_LINES[-1][1]-.02:out.append((0,934,700,20))
 return out
def mark_windows(t):
 # Two rules are drawn across and two down, then the mark is wiped in between them from the left.
 a,b=ev(t,MARK_ON+.08,MARK_ON+.62),ev(t,MARK_ON+.2,MARK_ON+.74)
 down,up=ev(t,MARK_ON+.14,MARK_ON+.8),ev(t,MARK_ON+.26,MARK_ON+.92)
 word=ev(t,MARK_ON+.42,MARK_ON+1)
 out=[(0,564.4,700*a,2.3),(700*(1-b),610.85,700*b,2.3),(94.85,0,2.3,990*down),(602.85,990*(1-up),2.3,990*up),
      (97.2,566.9,(602.8-97.2)*word,43.8)]
 if t>=MARK_ON+.5:out.append((606,30,94,80))
 return [box for box in out if box[2]>0 and box[3]>0]
def night(t):
 back(BLUE)
 fly=ev(t,*LEAVE)
 if t>=88:
  # The camera starts on the first poster and pulls back to the whole wall.
  wide=glide(t,88.9,89.6)
  scale=mix(FOCUS,1,wide)
  move(960,540-1330*fly,scale,0,mix(WALL[0][1],960,wide),mix(WALL[0][2],540,wide))
  for name,x,y,tilt,land in WALL:
   if name=='balls':paste(name,x,y,SHEET,tilt*wide,t,80)
   else:paste(name,x,y,SHEET,tilt,t,land)
  paste('room',948,538,HERO,.013,t,ROOM_ON,room_windows(t),.035)
  paste('mark',974,543,HERO,-.011,t,MARK_ON,mark_windows(t),.035)
  pop()
 if t<88.95:
  # The record of the clock scene, two beats on, then down onto the steel ball.
  f=t+2
  v=glide(f,88,89.51);k=ev(t,88,88.82)
  size=zoom(zoom(2.33*279/463,1.965,v),BALL[2]/463,k)
  x,y=mix(960,BALL[0],k),mix(540,BALL[1],k)
  r.ctx.push_group()
  move(x,y,size*(1+.011*bump(f,90)))
  record(49+30*ev(f,89.3,90.46)+.79*(f-88))
  pop()
  if v<1:
   move(x,y,size)
   circ(0,0,463,DARK,0,1-v)
   circ(0,0,228,PINK,0,1-v)
   circ(0,0,12,BLUE,0,1-v)
   pop()
  r.ctx.pop_group_to_source();r.ctx.paint_with_alpha(1-ev(t,88.7,88.95))
def stamp_w(x,y,h,c):
 draw(L('W',940,100,f='cv04=1'),x,y,h,c)

@lru_cache(12)
def row(layout,paper=False):
 sw=1444;h=524
 x=ca.RecordingSurface(ca.CONTENT_COLOR_ALPHA,(-750,-276,1500,553));old=r.ctx;r.ctx=ca.Context(x)
 p=light if paper else [PINK,YEL,light,PINK][layout%4]
 rect(-722,-262,1444,524,p)
 # Die cut corners and tear line
 for k in (-1,1):
  for j in (-1,1):circ(722*k,262*j,33,BLUE)
  circ(293,262*k,21,BLUE)
 line((293,-244),(293,244),3,DARK,1,(11,9))
 for j in range(2):
  s=['NIGHT','SHIFT'][j]
  draw(L(s,949,81 if j==0 else 92,tr=-23),-672,-89+j*163,151,DARK,align=0)
 fit('WALCOWNIA',-671,-207,195,DARK,714,100,5,0)
 text('KRAKÓW',232,-207,27,DARK,620,103,al=1)
 fit('17.08',508,-156,306,DARK,801,93,-8)
 text('23:00 — 06:00',508,-68,29,DARK,560,100)
 rect(350,-9,316,3,DARK)
 fit('ADMIT ONE',508,57,315,DARK,793,86,-14)
 fit('NO.  000'+str(24+layout),508,196,190,DARK,571,90,22)
 rng=random.Random(803+layout)
 for a,b in [(-669,-80),(350,665)]:
  k=a
  while k+8<b:
   w=rng.choice([2,3,4,6]);rect(k,176 if a<0 else 116,w,47 if a<0 else 36,DARK);k+=w+rng.choice([2,3,4,5])
 r.ctx=old
 return x
def passprint(t):
 a=ev(t,*LEAVE)
 scroll=sum(glide(t,95.35+j,96+j) for j in (1,2,3))
 hit=bump(t,100,.085,.35)
 dive=ev(t,102,104)
 x=111; y=43
 w0=130
 scale=zoom(1.042,1.126,ev(t,99,99.92))*(1-.023*hit)*zoom(1,820/(w0*1.126),dive)
 angle=mix(-.144,.04,ev(t,97.3,99.8))*(1-dive)+.17*dive
 move(960,540+(1-a)*1370,scale,angle,x*dive,scroll*568+y*dive)
 for j in range(-1,6):
  if j==-1:continue
  if j<scroll-1.83 or j>scroll+1.83:continue
  move(0,568*j)
  r.ctx.set_source_surface(row(j),0,0);r.ctx.paint()
  if j==3 and t>102.73:
   r.ctx.set_source_surface(row(j,True),0,0);r.ctx.paint_with_alpha(ev(t,102.73,103.82))
  if j==3 and t>99.73:
   g=glide(t,99.73,100)
   if g:
    move(x,y,zoom(3,1,g),-.17)
    if t<102:circ(0,0,128,DARK,10,g*(1-ev(t,101.58,102)))
    draw(L('W',940,100,f='cv04=1'),0,0,w0,blend(DARK,ink,ev(t,103.32,103.96)),alpha=g)
    pop()
  pop()
 pop()
def finish(t):
 # Magazine, clock and the turn into the record run at four thirds of their first speed, which leaves
 # the eight beats before the tickets to the posters.
 if t<86:journal(80+(t-80)*4/3)
 elif t<96.04:night(t)
 elif t<104:back(BLUE)
 if LEAVE[0]<t<104:passprint(t)
 if t>=104:
  from turn import finishmark
  finishmark(t)
