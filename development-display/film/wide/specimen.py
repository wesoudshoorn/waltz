from screen import *
import choose.choose as ch
def steps(t,defval,pairs,width=.73):
 n=defval
 for a,z in pairs:
  n=mix(n,z,ev(t,a-width,a))
 return n

# The slider of the site (dist/system.css and system.js) at twice its CSS size. The three
# marks on each side of the handle stand taller, one step each: the first step moves with
# the handle, the second and third are damped springs chained behind it and leave a short
# wake. On the site the marks travel with the handle, so that one always lies under its
# middle. Under a film shutter a travelling scale strobes, so here the scale stands still
# and the handle comes to rest on a mark instead (see notch).
PITCH,MARK,CLEAR,HANDLE,CONTROL=14,3.6,19,22,120
SPRINGS=((46,.72),(30,.68))  # rad/s and damping ratio, as on the site
STEPS=((.96,1),(.85,.7),(.74,.5),(.63,.33))  # share of the height and opacity: three steps, then the scale
TICK=192  # spring steps per beat: 2.5 ms
tracks={}
def notch(x1,x2,p):return x1+HANDLE/2+round(p*(x2-x1-HANDLE)/PITCH)*PITCH
@lru_cache(None)
def wake(key):
 # The film is drawn from the beat alone, so the springs run once over the whole shot.
 at,t0,t1=tracks[key]
 h=.48/TICK
 x=[at(t0)]*len(SPRINGS);v=[0.]*len(SPRINGS);rows=[]
 for n in range(int((t1-t0)*TICK)+1):
  lead=goal=at(t0+n/TICK)
  for i,(rate,damping) in enumerate(SPRINGS):
   v[i]+=(rate*rate*(lead-x[i])-2*damping*rate*v[i])*h;x[i]+=v[i]*h;lead=x[i]
  # Close and slow counts as arrived, so no mark clicks over a moment late.
  if all(abs(goal-a)<4 and abs(b)<120 for a,b in zip(x,v)):x=[goal]*len(x);v=[0.]*len(v)
  rows.append(tuple(x))
 return t0,np.array(rows)
def trail(key,t):
 t0,rows=wake(key)
 u=min(len(rows)-1.,max(0.,(t-t0)*TICK));i=min(len(rows)-2,int(u))
 return rows[i]+(rows[i+1]-rows[i])*(u-i)
def ruler(x1,x2,y,at,left,right,bg=light,fg=ink,accent=hot,a=1,replace=None,phase=0,key=None,t=0):
 if a<=0:return
 w=x2-x1
 first=x1+HANDLE/2
 after=lambda x:first+floor((x-first)/PITCH)*PITCH+PITCH/2
 before=lambda x:first+ceil((x-first)/PITCH)*PITCH-PITCH/2
 # Each step ends in a gap between two marks. The marks hard against the handle are left out.
 lo,hi=before(at-CLEAR+.02),after(at+CLEAR-.02)
 ends=[(lo,hi)]
 for i,x in enumerate([at,*(trail(key,t) if key else [at]*len(SPRINGS))]):
  reach=CLEAR+(i+1)*PITCH
  lo,hi=min(lo,before(x-reach)),max(hi,after(x+reach))
  ends.append((lo,hi))
 crop(x1,y-CONTROL/2,w,CONTROL)
 for j in range(-1,floor(w/PITCH)+1):
  x=first+j*PITCH
  if ends[0][0]<x<ends[0][1]:continue
  tall,tone=STEPS[next((i for i,(l,rgt) in enumerate(ends[1:]) if l<x<rgt),3)]
  rect(x-MARK/2,y-CONTROL*tall/2,MARK,CONTROL*tall,fg,tone*a)
 pop()
 rect(at-HANDLE/2,y-CONTROL/2,HANDLE,CONTROL,accent,a)
 # Let the two labels roll through one baseline as the measure passes centre.
 if replace:crop(x1-4,y-138,w+8,60)
 for k,(l,rgt) in enumerate([(left,right)]+([replace] if replace else [])):
  yy=y-108+(k-phase)*63
  text(l,x1,yy,38,fg,475,98,a,0,12)
  text(rgt,x2,yy,38,fg,700,98,a,1,12)
 if replace:pop()
widths=[(34,110),(35,125),(36,80),(37,92),(38,106),(39,125)]
weights=[(41,220),(42,350),(43,490),(44,610),(45,750),(46,880),(47,1000)]
def width(t):return steps(t,100,widths,.91)
def weight(t):return steps(t,100,weights,.70)
# A single handle makes the return stroke over the same scale.
def measure(t):
 on=lambda v,lo,span:notch(151,1769,(v-lo)/span)
 d=steps(t,on(100,80,45),[(b,on(v,80,45)) for b,v in widths],.91)
 w=steps(t,on(100,100,900),[(b,on(v,100,900)) for b,v in weights],.70)
 return mix(d,w,ev(t,39.13,39.98))
tracks['axes']=(measure,32,48)
def axes(t):
 back(light)
 # Both lines share a travelling rail. The distance between them is
 # exactly the travel of the rail plus the gap between resting baselines.
 lift=ev(t,39.02,40)
 slider=865-650*lift
 d,w=width(t),weight(t)
 pull=ev(t,47.25,48.0)
 baseline=slider+454
 if pull:
  xw=960+centers('WEIGHT',w,80,-14,f='cv09=1')[0][1]*372
  move(960,540,zoom(1,3.93,pull),0,mix(960,xw,pull),mix(540,baseline,pull))
 if lift<1:
  st=glide(t,32,33.16)
  h=mix(809.2,449,st)
  pos=centers('WIDE',820,d,-14,f='cv09=1')
  for j,(q,c) in enumerate(pos):
   x=960+(c-(1-st)*pos[1][1])*h
   if j!=1:x+=(-1 if j==0 else 1)*(1-st)*850
   draw(q,x,mix(540,slider-457,st),h,ink)
 if lift>0:
  draw(L('WEIGHT',w,80,tr=-14,f='cv09=1'),960,baseline,372,ink)
 ruler(151,1769,slider,measure(t),'WIDTH',str(round(d))+'%',a=ev(t,32.65,33.39),
       replace=('WEIGHT',str(round(w))),phase=ev(t,39.32,39.73),key='axes',t=t)
 if pull:pop()

# The four lines of the character set are set as text, with the font's own spacing, and tracked
# out evenly to the measure of the header rule. A fixed column per glyph leaves the narrow I, J
# and 1 standing in holes.
LINES=(('ABCDEFGHIJKLM',555,97),('NOPQRSTUVWXYZ',555,97),('0123456789%&?',486,100),('ĄĆĘŁŃÓŚŹŻ!@+*',486,100))
@lru_cache(None)
def setline(i):
 s,w,d=LINES[i]
 return [c for _,c in centers(s,w,d)],L(s,w,d)[1]*.001
def places(i,size,span=1738):
 at,width=setline(i);tr=(span/size-width)/(len(at)-1)
 return [960+(c+(k-(len(at)-1)/2)*tr)*size for k,c in enumerate(at)]
# Keep the W fixed as we pull back, and carry the same glyph into the word WALTZ.
def alpha(t):
 back(ink)
 enter=ev(t,48,48.86); go=ev(t,55.29,56)
 # Two short upward steps open a line each for figures and diacritics.
 figures=ev(t,49.64,50.62); accents=ev(t,51.21,52.08)
 y0=420-56*figures-46*accents
 leading=257-39*figures-33*accents
 cap=137-9*figures-7*accents
 caps=places(0,cap)+places(1,cap)
 xpos=lambda j:caps[j]
 ypos=lambda j:y0+floor(j/13)*leading
 goal=lockup((0,0,0,0))[0][0]
 h=zoom(1461.96,cap,enter)*zoom(1,345/121,go)
 to=960+(goal[1]+goal[0][1]*.5-lockup((0,0,0,0))[1]/2)*.345
 cx=mix(mix(960,xpos(22),enter),to,go)
 cy=mix(mix(540,ypos(22),enter),402,go)
 move(cx,cy,h/cap,0,xpos(22),ypos(22))
 # Each mallet strike gives its own glyph a small jump and weight accent.
 # Keep the whole alphabet legible from the first downbeat.
 for j,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
  x=xpos(j);y=ypos(j)
  hit=49+j*.25
  note=bump(t,hit,.113,.38)
  z=ev(t,55.27+j*.009,55.51+j*.009)
  if j!=22 and z==1:continue
  wt=555+284*note
  size=cap+note*(12 if j%4==0 else 8)
  if j==22:
   wt=mix(1000,wt,enter)+125*go
   draw(L(c,wt,mix(80,97,enter)-5*go),x,y-12*note,size,blend(light,hot,max(go,note)))
  elif enter>.15:
   draw(L(c,wt,97),x,y-12*note,size,blend(light,hot,note),alpha=(1-z)*ev(t,48.4,48.84))
 for i,digits in enumerate(['0123456789%&?','ĄĆĘŁŃÓŚŹŻ!@+*']):
  if (accents if i else figures)==0:continue
  size=101 if i else 111;row=places(2+i,size)
  for j,g in enumerate(digits):
   y=689+i*166+100*(1-accents)
   on=49.72+1.49*i+j*.066
   u=glide(t,on,on+.62)
   a=1-ev(t,55.16+j*.012,55.54+j*.012)
   if u*a:
    crop(row[j]-67,y-92,134,184)
    draw(L(g,486,100),row[j],y+182*(1-u),size,hot if not i else light,alpha=a)
    pop()
 pop()
 if enter:
  z=ev(t,48.52,48.96)-ev(t,55.22,55.59)
  if z>0:
   brand(91,112,40,light,z)
   text('DISPLAY',1830,112,40,light,505,100,z,1,24)
   line((90,185),(90+1740*z,185),2,light,z*.54)
@lru_cache(None)
def lockup(setting):
 # Keep the genuine shaped paths. The splayed W and its neighbouring A
 # enclose progressively more white as both alternatives open out.
 original,width=ch.proofstate(setting)
 w,a,l,t=setting
 wa=(0,-68,-62,-113)[w]-(0,26,42)[a]
 delta=(wa,15 if not l else 9,32 if not t else 24,35)
 offset=0
 placed=[]
 for i,(glyph,x) in enumerate(original):
  placed.append((glyph,x+offset))
  if i<4:offset+=delta[i]
 return placed,width+offset

def forms(t):
 back(ink)
 sets=[(0,0,0,0)]
 for j in range(4):
  for n in range(1,len(ch.OPTIONS[j])):
   old=sets[-1];sets.append(old[:j]+(n,)+old[j+1:])
 f=t-56
 idx=min(6,max(0,int(f)))
 u=ev(f,idx+.54,idx+1)
 p,q=sets[idx:idx+2]
 A,wa=lockup(p); B,wb=lockup(q)
 h=345
 active=[0,0,0,1,1,2,3][idx]
 leave=ev(t,63.22,64)
 for j,((l,x),(g,xx)) in enumerate(zip(A,B)):
  path=ch.linked(j,p[j],q[j],u,l,g) if j<4 else l
  left=960+(mix(x,xx,u)-.5*mix(wa,wb,u))*h/1000
  y=402
  reveal=1 if j==0 else glide(f,(j-1)*.087,(j-1)*.087+.41)
  if not reveal:continue
  if j:
   crop(left,120,640*reveal,560)
  draw(path,left,y,h,hot if j==active else light,align=0)
  if j:pop()
 if leave<1:
  a=glide(f,0,.63);move(0,384*(1-a+leave))
  line((123,684),(1797,684),2,light,.37)
  pop();move(0,-150*(1-a+leave))
  text('ALTERNATES',126,148,39,light,570,100,1,0,24)
  text('680   /   92%',1792,148,39,light,490,100,1,1,24)
  pop();move(0,384*(1-a+leave))
  sizes=[565,410,222,290]
  offset=(1920-sum(sizes)-3*43)/2
  for j in range(4):
   opts=ch.options(j)[0]
   area=sizes[j]/len(opts)
   x0=offset+mix(p[j],q[j],u)*area
   rect(x0+1,777,area-2,139,hot if j==active else light)
   for k,(path,name) in enumerate(opts):
    x=offset+(k+.5)*area
    top=min(75,area*.73*1000/path[1])
    draw(path,x,846,top,light)
    crop(x0+1,777,area-2,139);draw(path,x,846,top,ink);pop()
   offset+=sizes[j]+43
  pop()
 if leave:rect(0,0,1920,1080*leave,light)

def keyed(s,y,h,weight,width,tr,changes,times,t,col=ink,focus=hot):
 def cv(n):return ','.join(a[1] for a in changes[:n])
 nxt=sum(t>=i for i in times)
 k=nxt
 if k==len(times) or t<times[k]-.31:
  active=None if not k else changes[k-1][0]
  t0=t-times[k-1] if k else 10
  a=b=k; u=0.
 else:
  a=k;b=k+1;u=ev(t,times[k]-.31,times[k])
  t0=times[k]-t;active=changes[k][0]
 frompos=centers(s,weight,width,tr,cv(a))
 topos=centers(s,weight,width,tr,cv(b))
 for c,(p,x),(q,z) in zip(s,frompos,topos):
  if c==' ':continue
  x1=960+h*mix(x,z,u)
  draw(p if u<.48 else q,x1,y,h,blend(focus,col,at(t0,.09,.35)) if c==active else col)
foxlines=['THE QUICK BROWN','FOX JUMPS OVER','THE LAZY DOG.']
choices=[('I','cv09=1'),('W','cv04=1'),('L','cv10=2'),('A','cv01=2'),('Y','cv02=2'),('P','cv07=1')]
def setting(t):return mix(notch(395,1525,0),notch(395,1525,.92),ev(t,69,70.6))
tracks['hand']=(setting,68.9,72)
def fox(t):
 back(light)
 e=ev(t,69,70.6)
 if t>=70.66:
  carry_o(t)
  return
 for j,s in enumerate(foxlines):
  y=495+(j-1)*211
  u=glide(t,63.83+j*.15,64.31+j*.15)
  crop(0,y-106,1920,212)
  if t<69:
   keyed(s,y+208*(1-u),155,420,97,-11,choices,[66+.5*b for b in range(6)],t)
  else:
   q=L(s,mix(420,820,e),97,tr=-11,f=','.join(q[1] for q in choices)+',HSET=1',hd=92*e)
   draw(q,960,y,155,ink)
  pop()
 if t<=68.98:
  n=sum(t>=b for b in [66+.5*i for i in range(6)])
  for j,(g,f) in enumerate(choices):
   rect(960+(j-3)*112+3,890,106,104,hot if j<n else 'deded9')
   draw(L(g,690,95,f=f if j<n else ''),960+(j-2.5)*112,942,55,ink)
 else:
  ruler(395,1525,974,setting(t),'HAND SETTING',str(round(92*e))+'%',a=fast(t,68.98,69.36),key='hand',t=t)
def carry_o(t):
 # The O in OVER is also the O in OVERTIME. First isolate it in place,
 # then change just its real width, weight and hand axes on the way in.
 feat=','.join(q[1] for q in choices)+',HSET=1'
 s=foxlines[1]
 p,offset=centers(s,820,97,-11,feat,hd=92)[s.index('OVER')]
 start=960+155*offset
 clear=ev(t,70.82,71.42)
 travel=ev(t,71.08,72)
 x=mix(start,960,travel)
 y=mix(495,540,travel)
 h=mix(155,270,travel)
 if clear<1:
  for j,line0 in enumerate(foxlines):
   q=L(line0,820,97,tr=-11,f=feat,hd=92)
   draw(q,960,495+(j-1)*211,155,ink,alpha=1-clear)
  ruler(395,1525,974,setting(t),'HAND SETTING','92%',a=1-clear,key='hand',t=t)
  draw(p,start,495,155,light,sw=2)
  draw(p,start,495,155,light)
 q=L('O',mix(820,920,travel),mix(97,81,travel),hd=92*(1-travel),f=feat)
 draw(q,x,y,h,blend(ink,hot,ev(t,70.66,70.99)*(1-ev(t,71.54,72))))
 caret=ev(t,71.5,72)
 if caret:rect(x+q[1]*h*.0005+17,y-(h+44)*caret/2,18,(h+44)*caret,hot)
BLUE='101bd6';YEL='ffde16';PINK='ff9bb7';DARK='100e18'
# Four alternate cuts are committed before the cover is printed.
edits=[('V','cv05=1'),('T','cv11=1'),('I','cv09=1'),('M','cv03=1')]
opts=','.join(row[1] for row in edits)
mast=L('OVERTIME',920,81,tr=-12,f=opts)
mh=584000/mast[1]
def compose(t):
 back(light)
 e=glide(t,72,73)
 tail=ev(t,78.95,80)
 c=r.ctx
 a=ev(t,77.93,80)
 b=ev(t,79.29,80)
 y=540-55*e
 h=270
 if t<75.68:
  count=min(8,1+int((t-72)*2))
  u=ev((t-72)*2%1,0,.37)
  s='OVERTIME'[:count]
  q=L(s,920,81,tr=-12)
  prev=0 if count==1 else L(s[:-1],920,81,tr=-12)[1]*h*.001
  measure=q[1]*h*.001 if count==1 else mix(prev,q[1]*h*.001,u)
  # Preserve the previous letters as the caret opens for the next one.
  # At each attack start from the exact prior pose, with no half letter.
  crop(960-measure/2-2,170,measure+3,650)
  draw(q,960-.5*measure,y,h,ink,align=0);pop()
  rect(960+measure/2+26-9,y-157,18,314,hot)
 else:
  if t<79:
   keyed('OVERTIME',y,h,920,81,-12,edits,[76,77,78,79],t)
  else:
   draw(mast,960,y,h,ink)
 if t>78.88:
  # Registration wipe changes the ink on the face while the contours stay put.
  b=ev(t,78.88,80)
  crop(0,0,1920*b,1080)
  back(BLUE)
  draw(mast,960,y,h,YEL);pop()
 if t<79.96:
  crop(1920*b if t>78.88 else 0,0,1920,1080)
  move(0,-265*(1-e+tail))
  brand(95,105,39)
  text('PLAYGROUND',1828,105,39,ink,540,94,1,1,22)
  line((96,188),(1826,188),2,ink,.42);pop()
  move(0,444*(1-e+tail))
  text('LETTERS',94,823,40,ink,750,97,1,0,8)
  text('920   /   81%',1824,823,40,ink,520,95,1,1,5)
  for j,(g,ot) in enumerate(edits):
   n=76+j
   p=ev(t,n-.32,n)
   l=960+(j-2)*261+9
   rect(l,763,243,123,'dfded7')
   rect(l+p*121.5,763,121.5,123,hot)
   for k,f in enumerate(('',ot)):
    q=L(g,702,94,f=f)
    draw(q,l+60.75+121.5*k,824,67,ink)
  pop()
  pop()
def demo(t):
 if t<48:axes(t)
 elif t<56:alpha(t)
 elif t<64:forms(t)
 elif t<72:fox(t)
 else:compose(t)
