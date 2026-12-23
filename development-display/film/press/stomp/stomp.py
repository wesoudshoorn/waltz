"""With One Finger. Twelve beats at 150 BPM, Waltz Work Display 0.88.
From this folder, put the film directory on PYTHONPATH. Pass 'proof' to
render a selection of contact frames, or no arguments for the silent master.
"""
import sys, math, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motor import *
from PIL import ImageDraw
dark='10110f';cream='f6f5ef';orange='ff602a'
def power(x):return x*x*x
def punch(x):return 1-(1-x)**5
def smooth(x):return x**3/(x**3+(1-x)**3)
def travel(x):return x*x*(2-x)
def impulse(t,k):
 if t<k:return 0
 return math.exp(-.49*(t-k))*math.sin((t-k)*.94)
def h(q,span):return 1000*span/q[1]
def expo(a,b,u):return a*math.exp(math.log(b/a)*u)
# No text geometry is rescaled on an individual axis. Word fragments that must
# behave as parts of a single line are placed from their HarfBuzz advances.
def pieces(words,w,d,tr=-32):
 text=' '.join(words)
 q=L(text,w,d,tr=tr)
 run=r.font[12].shape(text,dict(wght=w,wdth=d),{})
 parts=[];i=0
 for s in words:
  b=L(s,w,d,tr=tr)
  x=sum(a.adv+tr for a in run[:i])+b[2]-q[2]
  parts.append((b,x))
  i+=len(s)+1
 return q,parts
def phrase(words,F,x,y,span,wt,d,tr,c):
 q,p=pieces(words,wt,d,tr)
 unit=mix(0,p[0][0][1],F[0])
 for u,(a,i) in zip(F[1:],p[1:]):
  unit=mix(unit,i+a[1],u)
 size=1000*span/unit
 for k,(u,(a,i)) in enumerate(zip(F,p)):
  if u<=0:continue
  X=x-span*.5+i*size/1000
  if u<1:
   crop(x-span*.5-1,y-size*.55,span+2,size*1.1)
  draw(a,X,y,size,c[k],align=0)
  if u<1:pop()
 return size
def sizephrase(words,F,span,wt,d,tr):
 q,p=pieces(words,wt,d,tr)
 unit=p[0][0][1]
 for u,(a,i) in zip(F[1:],p[1:]):
  unit=mix(unit,i+a[1],u)
 return 1000*span/unit

def ask(t):
 # A word takes the stage, then gives up room to the next word at the right.
 # New lines displace the preceding ones along a single vertical centre.
 b=at(t,2.15,6,smooth);c=at(t,8.9,12,smooth)
 z=at(t,16,24,smooth)
 u=at(t,29,33,smooth); v=at(t,33,36,smooth)
 rO=at(t,38.5,43,smooth);s=at(t,43,48,smooth)
 p=at(t,51,54,smooth)
 press=at(t,47,54,punch)
 end=at(t,58,68,smooth)
 f=at(t,49,59,sm)
 # Give the big LIFT letterforms the entire aperture for two beats.
 Hwt=899-248*b-320*c-110*z+422*f
 Hd=85+20*c+12*z
 Hsp=944-42*z
 Hs= ['HOW','DO','YOU']
 HF=[1,b,c]
 hh=sizephrase(Hs,HF,Hsp,Hwt,Hd,-27)
 lever=L('LIFT',1000-440*u+440*press,80+14*u+31*s,tr=-38)
 lh=h(lever,Hsp)
 # A TON replaces the void below LIFT, first the A and then the full weight.
 Ts=['A','TON'];TF=[1,1]
 tw=475+524*v
 td=111+10*s
 th=sizephrase(Ts,TF,Hsp,tw,td,-35)
 # Hold the left edge of OF when STEEL locks against it.
 lastwt=500+500*press
 d=84
 steel=L('OF STEEL',lastwt,d,tr=-27)
 full=L('OF STEEL?',lastwt,d,tr=-27)
 unit=mix(steel[1],full[1],p)
 sh=1000*Hsp/unit
 Q=L('?',lastwt,d)
 qx=540+Hsp*.5-Q[1]*sh*.0005
 G=19
 screen=hh+z*(lh+G)+u*(th+G)+rO*(sh+G)
 y=540-screen/2
 x=540
 # A small optical recoil on the landing strokes, allowed to die away.
 reco=1+.026*impulse(t,6)+.022*impulse(t,12)+.052*impulse(t,24)+.046*impulse(t,36)+.031*impulse(t,48)
 move(540,540,reco*min(1,964/screen),0,540,540)
 # Camera finds the orange question mark, preserving its size and registration.
 # A last tracking correction centres its square full stop before punching in.
 qy=y+screen-sh/2
 mag=expo(1,941/sh,end)
 if end:
  aim=at(t,58,67,smooth)
  move(540,540,mag,0,mix(540,qx,aim),mix(540,qy,aim))
 move(-83*at(t,62,68),0)
 phrase(Hs,HF,x,y+hh/2,Hsp,Hwt,Hd,-27,[cream]*3)
 y+=hh+G
 if z:
  crop(-2,y-3,1084,z*lh+5)
  draw(lever,540,y+lh/2-(1-z)*lh,lh,cream)
  pop()
 y+=lh+G
 if u:
  tq,tp=pieces(Ts,tw,td,-35)
  crop(0,y-2,1080,u*th+5)
  for i,(qq,a) in enumerate(tp):
   X=540-Hsp/2+a*th/1000
   if i:
    X+=(1-v)*902
   draw(qq,X,y+th*.5,th,cream,align=0)
  pop()
 y+=th+G
 if rO:
  q,parts=pieces(['OF','STEEL'],lastwt,d,-27)
  crop(0,y-3,1080,sh*rO+6)
  for i,(a,k) in enumerate(parts):
   X=x-Hsp*.5+k*sh*.001
   if i:X+=918*(1-s)
   draw(a,X,y+sh/2,sh,cream,align=0)
  pop()
 pop()
 if p:
  draw(Q,qx+213*(1-p),qy,sh,orange)
 if end:pop()
 pop()

def interrogate(t):
 # The final square of the ? is cut from the very same font as its hook.
 # Its echo is the orange H key we end up striking.
 wt=1000-865*at(t,68,72,smooth)+865*at(t,74,78,smooth)
 wd=84+29*at(t,68,72,smooth)-29*at(t,74,78,smooth)
 q=L('?',wt,wd)
 y=540
 height=941
 focus=at(t,77,84,smooth)
 mag=expo(1,12.6,focus)
 move(540,540,mag,0,540,mix(540,540+height*.425,at(t,77,82,smooth)))
 draw(q,540,y,height,orange)
 if t>=79:
  qW=L("WITH",865,92,tr=-31)
  # The ?'s orange stop is 150 units square, centred at +425 units.
  # Set WITH inside that exact square and ride its optically tracked zoom.
  span=965/12.6*at(t,79,83,travel)
  if span>0:draw(qW,540,y+height*.425,h(qW,span),dark)
 pop()

def answer(t):
 # The entire reply is the lettering on a single key. One keypress and
 # a re-entry through the H stem bring us to the start of HOW.
 one=at(t,86,90,smooth)
 last=at(t,90.6,95.7,smooth)
 swap=at(t,106,112,sm)
 zoomout=at(t,104,114,smooth)
 strike=at(t,116,120,power)-at(t,121,126,punch)
 zoomin=at(t,126,143,sm)
 keyscale=expo(1.47,.284,zoomout)*expo(1,61,zoomin)*(1+.052*impulse(t,120))
 if t<101:keyscale=1.47
 cy=540+88*strike
 # Deck of squared keys with quarter-row offsets around the central H.
 move(540,540,keyscale,0,540,540)
 if zoomout:
  rows=[('ERTYUIO',-267,-1234),('DFG JKL',0,0),('XCVBNM,',-573,1234)]
  for text,xx,yy in rows:
   for j,ch in enumerate(text):
    if ch==' ':continue
    x=540+xx+(j-3)*1147;y=540+yy
    if (abs(x-540)-560)*keyscale>550 or (abs(y-540)-600)*keyscale>550:continue
    key(x,y,cream,dark)
    qq=L(ch,563,108);draw(qq,x,y,500,cream)
 key(540,cy,orange,orange,88*(1-strike))
 move(540,cy,1,0,540,540)

 span=mix(656,915,zoomout)
 phr=['WITH','ONE'];ff=[1,one]
 wt=865-325*one
 h1=sizephrase(phr,ff,span,wt,92,-31)
 q=L('FINGER',997,80,tr=-44)
 h2=h(q,span)
 y=540-(h1+last*(h2+21))*.5
 if swap==0:
  move(540,540,1+.045*impulse(t,90)+.058*impulse(t,96),0,540,540)
  phrase(phr,ff,540,y+h1*.5,span,wt,92,-31,[dark,dark])
  if last:
   y+=h1+21
   crop(540-span*.5-2,y-2,span+4,h2+4)
   draw(q,540-730*(1-last),y+h2*.5,h2,dark)
   pop()
  pop()
 else:
  # WITH loses its three lead sorts. The last H is the key, then
  # becomes the first letter of HOW in the next turn of the film.
  wl=L('WITH',wt,92,tr=-31)
  bare=L('H',wt,92)
  ox=540-span*.5+(wl[1]-.5*bare[1])*h1*.001
  oy=y+h1*.5
  if swap<1:
   crop(42,42,996,996)
   draw(L('WIT',wt,92,tr=-31),540-span*.5-640*swap,oy,h1,dark,align=0)
   draw(L('ONE',wt,92,tr=-31),540+span*.5+601*swap,oy,h1,dark,align=1)
   # FIN and GER open around the widening H like two halves of a die.
   # Their anchors are the left and right extremes of the shaped word.
   split=at(t,106,110.5,sm)
   draw(L('FIN',997,80,tr=-44),540-span*.5-625*split,y+h1+21+h2*.5,h2,dark,align=0)
   draw(L('GER',997,80,tr=-44),540+span*.5+625*split,y+h1+21+h2*.5,h2,dark,align=1)
   pop()
  hc=L('H',540+330*swap+130*strike,92+23*swap)
  draw(hc,mix(ox,540,swap),mix(oy,540,swap),mix(h1,640-71*strike,swap),dark)
 pop();pop()
 if t>132:
  q=L('HOW',899,85,tr=-27)
  # Fit the emerging word in the black crossbar of the same H.
  size=h(q,944)*at(t,132,144,lambda u:u*u*u*(4-3*u))
  draw(q,540,540,size,cream)

def rounded(x,y,size,rad,col,sw):
 c=r.ctx;c.new_path()
 for k,(i,j) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
  c.arc(x+i*(size/2-rad),y+j*(size/2-rad),rad,(k-1)*pi/2,k*pi/2)
 c.close_path()
 color(col)
 if sw:c.set_line_width(sw);c.stroke()
 else:c.fill()
def key(x,y,c,fill,depth=88):
 rounded(x,y+depth,1060,77,c,17)
 rounded(x,y,1060,77,dark,0)
 rounded(x,y,1060,77,c,17)
 if fill==orange:rounded(x,y,1014,59,orange,0)

def scene(seconds):
 t=seconds*30
 back(dark)
 if t<68:ask(t)
 elif t<83.45:interrogate(t)
 else:answer(t)
def proof(seq,n=232,col=5,out='stomp.jpg'):
 sheet=Image.new('RGB',((n+4)*col, (n+22)*math.ceil(len(seq)/col)),'#3d3d3d')
 draw=ImageDraw.Draw(sheet)
 for i,f in enumerate(seq):
  c=make(scene,f/30,n)
  x=i%col*(n+4);y=i//col*(n+22)
  sheet.paste(Image.frombuffer('RGB',(n,n),c.get_data(),'raw','BGRX',0,1),(x,y))
  draw.text((x+2,y+n+3),str(f),fill='white')
 sheet.save(out,quality=94)
if __name__=='__main__':
 if len(sys.argv)>1:
  frames=list(map(int,sys.argv[1:])) if sys.argv[1]!='proof' else [0,6,12,24,36,48,57,63,68,73,81,84,90,96,109,115,120,133,136,141]
  proof(frames,n=206)
 else:output(scene,'stomp',4.8,grain=3,samples=8,shutter=.40)
