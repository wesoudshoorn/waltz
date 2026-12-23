# Arc light. A single line of hot type, seen first through a shutter
# and then as the inside of a welding shield. Time is in seconds.
from motor import *
from PIL import ImageOps, ImageFilter
from scipy.ndimage import gaussian_filter
S=2000
# Only the optical plate from the existing poster is used.
helmet=r.imgC(Image.open(r.root/'specimen/posters/weld.webp'))
word=L('SPARKS',890,91,tr=-35)
def stencil():
 m=ca.ImageSurface(ca.FORMAT_RGB24,S,520)
 r.ctx=ca.Context(m)
 draw(word,1000,260,1915*1000/word[1],'ffffff')
 m.flush()
 return np.frombuffer(m.get_data(),np.uint8).reshape(520,S,4)[:,:,1].astype(np.float32)/255
mask=stencil()
halo=gaussian_filter(mask,9)
diff=gaussian_filter(mask,37)
neon=np.clip(mask+.19*halo,0,1)
sizzle=(mask>0.8)&(halo<.71)
yy,xx=np.nonzero(sizzle)
rand=random.Random(84871)
def strike(t):
 return -24+433*at(t,.56,1.58,bend)
def cam(t):
 dolly=at(t,.08,1.468,sm)
 out=at(t,1.412,2.805,lambda p:1-(1-p**1.4)**4)
 end=at(t,3.30,4.40,ease)
 sc=mix(mix(5.42,2.60,dolly),1.29+.04*(t-2.58),out)
 tilt=mix(-.134,.03,dolly)*(1-out)-.134*end
 return mix(sc,5.42,end),tilt,540+mix(424*(1-dolly),0,out)+424*end,540-121*out*(1-end)
streaks=[]
def spray(launch,speed,life,grav,orient=0,spread=1,rare=0):
 idx=rand.randrange(len(xx));x=(xx[idx]-1000)/5.28;y=(yy[idx]-260)/5.28
 if launch<1.42:
  x=strike(launch)-190+rand.uniform(-9,9)
  y=rand.uniform(-30,30)
 if rare: x,y=33,-12
 angle=rand.gauss(orient,spread)
 vx=math.cos(angle)*speed
 vy=math.sin(angle)*speed
 radius=rand.uniform(.38,1.42)
 z=rand.random()
 bokeh=(z**16)*12
 streaks.append((launch,x,y,vx,vy,grav,life,radius,bokeh,rand.random()*tau))
u=rand.uniform
for i in range(270):
 spray(u(.626,1.42),u(97,622),u(.06,.42),334,3.88,.72)
for i in range(540):
 spray(1.42+rand.expovariate(10),u(126,1330),u(.11,1.09),u(277,822),u(-pi,pi),.17)
for i in range(480):
 spray(1.49+rand.random()*1.81,u(90,611),u(.215,1.21),258,-1.67,2)
for i in range(12):
 spray(3.957+rand.random()*.023,u(75,235),.29,512,-2,.87,1)
def sparks(t):
 c=r.ctx;c.save();c.set_operator(ca.OPERATOR_ADD);c.set_line_cap(ca.LINE_CAP_ROUND)
 for start,x,y,vx,vy,g,life,ra,blur,j in streaks:
  a=t-start
  if a<=0 or a>life:continue
  e=(1-a/life)**.72
  depth=1+.08*blur
  x+=(vx*a)*depth
  y+=(vy*a+g*a*a*.5)*depth
  ex=vx*min(a,.021)*depth
  ey=(vy+a*g)*min(a,.021)*depth
  lum=e*(.85+.15*sin(j+39*t))
  for size,p,col in [(5,.065,'ff2806'),(2,.22,'ff6312'),(1,.92,'ffbe57')]:
   w=(ra*size+blur)
   c.set_line_width(w);color(col,p*lum*ra/(ra+.24*blur))
   c.move_to(x-ex,y-ey);c.line_to(x,y);c.stroke()
 c.restore()
def glow(cx,cy,w,h,col,strength):
 if strength<.002:return
 c=r.ctx
 move(cx,cy);c.scale(w,h)
 p=ca.RadialGradient(0,0,0,0,0,1)
 for i,k in [(0,1),(.12,.68),(.35,.22),(1,0)]:p.add_color_stop_rgba(i,*r.val(col),clamp(strength*k))
 c.set_source(p);c.paint();pop()
@lru_cache(3)
def paint(t):
 # A flash leaving a soft bloom around an opaque, well-defined edge.
 pos=5.28*(strike(t)-190)+1000
 x=np.arange(S,dtype=np.float32)
 heat=np.clip((pos-x+65)/75,0,1)
 front=np.exp(-((x-pos)/169)**2)
 hot=at(t,.59,.685)*(1-at(t,1.45,2.20))
 burn=at(t,1.29,1.5)*(1-at(t,2.6,3.40))
 k=.96+.03*sin(44*t)+.02*sin(63*t)
 tex=np.zeros((520,S,4),np.uint8)
 base=heat*mask
 spill=halo*(.45*hot+.08)*heat+diff*(.21+.22*burn)*heat
 flash=mask*(.27*hot+front*.67*hot)
 tex[:,:,2]=np.minimum(255,255*(base+spill+flash))
 tex[:,:,1]=np.minimum(255,255*(base*(.21+.59*burn+.14*hot)+.31*spill+flash)*k)
 tex[:,:,0]=np.minimum(255,255*(.05*spill+flash*.79+base*.07))
 return ca.ImageSurface.create_for_data(tex,ca.FORMAT_RGB24,S,520)
def arc(t):
 c=r.ctx;back('080508')
 sc,angle,px,py=cam(t)
 heat=(.045*at(t,.15,.67)+.025*at(t,.63,.685)+.93*at(t,1.41,1.54))*(1-at(t,3.28,3.59))
 flash=exp(-max(0,t-1.428)*14)*at(t,1.39,1.428)+.55*exp(-max(0,t-.675)*19)*at(t,.625,.675)
 a=at(t,.12,.846,snap);b=at(t,3.394,3.69,snap)
 aperture=2+185*a+920*at(t,1.36,2.12,snap)
 aperture=aperture*(1-b)+2*b
 move(px,py,sc,angle)
 crop(-600,-aperture/sc,1200,2*aperture/sc)
 sourcepic(helmet,0,0,1,508,558)
 rect(-560,-620,1120,1240,'090509',1-heat)
 # Occult the dark aperture early so only the slit can be seen.
 c.set_operator(ca.OPERATOR_ADD)
 gl=exp(-((t-1.60)/1.05)**2)
 if t<3.62 and t>.53:
  move(0,0,1/5.28,0,1000,260)
  c.set_source_surface(paint(round(t,4)),0,0)
  c.paint_with_alpha(.99*(1-at(t,3.407,3.56)));pop()
 active=at(t,.625,.69)*(1-at(t,1.475,1.74))
 tip=strike(t)-190
 glow(tip,2,72,108,'ff6d12',active*.42)
 glow(tip,2,226,2.6,'fff2cc',active*.93)
 glow(tip,2,47,32,'fff1cb',active)
 glow(0,0,445,125,'fb400c',.30*gl)
 glow(0,0,340,355,'fffbe1',flash*.6)
 pop()
 sparks(t)
 c.set_operator(ca.OPERATOR_ADD)
 glow(0,0,250,25,'fb310a',.14*(1-heat))
 glow(mix(-146,203,sm((t-.035)/.568)),0,75,1.83,'ff7929',1.6*at(t,.035,.23)*(1-at(t,.54,.6)))
 glow(33,-12,13,3,'ffc785',exp(-abs(t-3.977)*25))
 pop()
output(arc,'arc',4.5,16,2,.37)
