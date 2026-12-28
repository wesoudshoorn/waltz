"""Twelve independently timed compositions for the Waltz Work motion folio.
Run python score.py or python score.py [study name ...]. No external sounds.
Durations reflect 30 fps picture. Pitches expressed as MIDI note numbers or Hz.
"""
import audio as au
from audio import *

def hatch(s,d,v,p,lo,hi,spin=200):
 # Bristling texture of a toothed rail or a fraying ribbon.
 t=time(d);r=rand(t,spin)
 y=bp(noise(t,lo,hi)*(.23+r*r),lo,hi)
 put(s,y*edge(t,.005,.009),v,p)

def brake(s,d,f1,f2,v,p=0):
 # Pitched rubber/tape squeal, with a directional burr at each end
 t=time(d);a=t/d;q=phi((f1+(f2-f1)*sm(a))*(1+.09*rand(t,48)))
 y=(sin(q+.47*sin(2.1*q))+.6*noise(t,570,3900))*(.60+.42*rand(t,28))
 put(s,y*edge(t,d*.14,d*.25),v,p)

def pull():
 begin("pull",4.)
 # Staccato. A winding chain gets larger and drier from hit to hit.
 for j,(fr,n,v,p) in enumerate([(8,54,.57,-.38),(14,49,.72,.33),(18,42,.92,-.14),(21,37,1.1,.1)]):
  s=fr/30
  tap(s-.018,.16,p*.8,930)
  knock(s,v,p,hz(n),.044+.003*j);tight(s+.002,v*.88,p*.1,hz(n-4))
  t=time(.057)
  put(s+.011,noise(t,420,1870)*e(t,.011),.22,-p)
  if j==3:drum(s,1.25,f=55,life=.087)
 air(.023,.207,.033,375,620,.17,.9)
 # Gravity temporarily reverses, followed by 60 ms of real space.
 t=time(.55);u1=t/.55
 a1=phi(92+68*u1**1.8)
 put(.728,(sin(a1)+.27*sin(2*a1)+.14*sin(4*a1))*edge(t,.45,.07),.31)
 for j in range(3):
  t=time(.42);a1=t/.42
  put(.808+j*.013,(noise(t,110+250*j,570+450*j)+.124*sin(302*t))*edge(t,.29,.05)*(.8+rand(t,33)),.073-.013*j,(-1)**j*.34)
 for j in range(9):
  tap(.924+.31*sm(j/8),.052+j*.007,(j-4)/7,u(539,819),.67)
 for fr,n,v,p in [(40,33,1,-.23),(49,34,.84,.24),(65,28,1.55,0),(71,28,.66,-.17)]:
  s=fr/30;f=hz(n)
  drum(s,v*1.11,p*.14,f,.092 if fr!=65 else .295)
  knock(s+.001,v*.74,p,3*f,.094)
  tap(s+.029,v*.23,-p,900)
  if fr!=71:
   knock(s+.049,v*.23,-.55,6*f,.03)
   knock(s+.059,v*.22,.59,7*f,.023)
  if fr in (40,49):
   t=time(.11);put(s+.023,noise(t,480,3470)*e(t,.019),.34,p*.6)
 air(1.869,.247,.121,130,1440,.02,.93)
 # Faint rattle trapped between faces; rising torsion gathers into a sharp unwind
 t=time(.614);a=t/.614
 vol=edge(t,.22,.016)*(.85+.15*rand(t,50))
 q=phi(38+19*a+.7*rand(t,29));b=phi(420+210*a+12*rand(t,30))
 put(2.556,(sin(q)+.32*sin(q*2)+.14*sin(q*3)+.25*noise(t,36,161))*vol,.59)
 put(2.556,(.38*noise(t,230,890)+.27*sin(b))*(.4+rand(t,65))*vol*a,.25,-.28)
 for j in range(23):
  f=1-(1-j/24)**3;p=f-.5
  tap(3.166+.446*f,.151*(1.04-f*.8),p,560+968*f,.6)
 brake(3.167,.394,402,76,.095)
 air(3.164,.384,.16,200,1600,.26,.08)
 tap(3.7,.224,.16,1390);tight(3.701,.18,.1,308)
 end(.139,.43,-16.5,30,1.08)

def temper():
 begin('temper',4.60)
 # Hollow-bodied guitar, growling A and C power chords with a short slap delay.
 def guitar(s,m,d,level,bend=0):
  for j,h in enumerate([0,7,12]):
   string(s+.005*j,m+h,d,level*(1-j*.114),(-.26 if j<2 else .29),4.4,.29,bend)
 for s,m,d,v,b in [(.232,45,.265,.33,0),(.63,48,.159,.32,0),(.934,50,.34,.29,.53),(1.36,45,.67,.46,0),(2.765,57,.244,.33,2),(3.029,52,.168,.29,0),(3.157,45,.551,.41,-2.6)]:
  guitar(s,m,d,v,b)
  string(s,m-12,d+.018,v*1.27,-.05,2.6,.21,b)
 # Spring tank, band limited echoes, slow detuning.
 au.A[:]+=diffuse(au.A,.58,760,6100,.024)*.31
 echo(.098,.18,2)
 for fr in (7,19,28,41,83,95):
  drum(fr/30,.85,f=54,life=.096)
 snap(19/30,.44,-.28);snap(41/30,.72,-.23);snap(83/30,.6)
 for fr,v,p in [(7,.51,-.32),(19,.48,.42),(28,.59,-.41),(41,.61,.16),(91,.54,-.35),(95,.5,.37)]:
  s=fr/30
  # Palm strike + the edge of a sticky sheet.
  hatch(s-.057,.092,.128,p,950,3400)
  t=time(.114);put(s,(noise(t,670,5280)*e(t,.014)+noise(t,270,1200)*e(t,.019)),v*.67,p)
  tight(s,v*1.23,p,132)
  brake(s+.015,.056,450,231,.163,-p)
 for fr,n,p in [(45,62,-.33),(48,64,.15),(51,69,.36)]:
  t=time(.129);a=phi(hz(n)*(1-.43*np.exp(-t/.013)))
  put(fr/30,(sin(a)+.18*sin(2*a))*e(t,.027),.49,p)
  tap(fr/30,.08,p,760)
 # Groove falling apart, loose snare and accelerated buzz roll.
 for j in range(12):
  s=2.18+.55*(1-(1-j/12)**1.5)
  snap(s,.114+.011*j,u(-.4,.4),174+3*j)
  if j%2==0:string(s,52+j*.8,.091,.138,-.28,3.6,.096)
 air(2.292,.423,.089,443,5210,.38,.9)
 t=time(.815)
 for p in [-.54,.41]:
  put(83/30,noise(t,2800,10400)*e(t,.204),.093,p)
  put(83/30,(noise(t,68,893)+.34*noise(t,1111,2405))*e(t,.1),.33,p)
 # Peel backwards: time-stretched adhesive, 3 handwritten speed curves.
 for k,(s,d,f,p) in enumerate([(3.71,.176,498,.61),(3.914,.251,327,-.42),(4.21,.223,264,.14)]):
  brake(s,d,f*.71,f*1.8,.14,p)
  t=time(d);a=t/d
  put(s,noise(t,780,6300)*np.abs(rand(t,215))**3*edge(t,.035,.008),.276,p)
  tap(s+d,.15,-p,f*1.8,.69)
  string(s+d,65-6*k,.095,.179,-p,2.55,.074,-2)
 end(.128,.35,-16.6,43,1.11)

def locate_font():
 import os
 base=Path(__file__).resolve()
 # Locate the worktree both during production and once sources are filed.
 if os.getenv("WALTZ_FONT"):return Path(os.environ["WALTZ_FONT"])
 for root in base.parents:
  p=root/'dist'/'WaltzWorks-Display.ttf'
  if p.exists():return p
 raise FileNotFoundError('Set WALTZ_FONT to the 0.88 Display TTF path.')

def letter(ch,w,d,r,face=None):
 """Turn real ink per scan line into Fourier partials. Keep enough air around
 the shape that the wavetable joins with no discontinuity on either axis."""
 from PIL import ImageFont
 ft=ImageFont.truetype(face if face is not None else str(locate_font()),768)
 ft.set_variation_by_axes([w,d,r,0,0,0][:len(ft.get_variation_axes())])
 bit=ft.getmask(ch,mode='L')
 im=np.array(bit,dtype=float).reshape(bit.size[::-1])/255
 def spectral(y):
  z=np.fft.rfft(np.pad(y,len(y)//12))[1:17]
  return (z/np.linalg.norm(z))*np.exp(-.08*np.arange(len(z)))
 return [spectral(im.sum(axis=j)) for j in range(2)]

def soundprint(s,d,f,partials,v,contour,morph=0,p=0):
 t=time(d);a=phi(f) if np.ndim(f) else f*t
 y=np.zeros_like(t)
 for k,(a1,a2) in enumerate(zip(*partials),1):
  b=a1*(1-morph)+a2*morph
  y+=np.real(b)*sin(k*a+.25)-np.imag(b)*sin(k*a)
 put(s,y*contour*edge(t),v,p)

def opor():
 begin('opor',4.8)
 # A looping waltz through four actual glyphs. Camera velocity pulls a
 # pitch over the edge. The contour moves from y projection to x and back.
 for j,((ch,w,d,r),n,voicing) in enumerate(zip(
  [('O',850,106,0),('P',760,120,50),('Ó',925,111,60),('R',840,114,50)],
  (38,35,31,33),[(57,61,64),(54,57,62),(50,59,61),(52,54,59)])):
  sp=letter(ch,w,d,r);s=j*1.2
  t=time(1.42);a=sm((t-.71)/.34);v=edge(t,.85,.54)
  soundprint(s,1.42,hz(n+12)*(1.17-.21*a+.006*sin(t*4)),sp,.56,v,.9*a,.43*sin(t*.7+j*.25))
  soundprint(s,1.42,hz(voicing[0])*(1.08-.08*a+.004*sin(t*4.5)),sp,.19,v,.85*a,-.55*sin(t*.7+j*.25))
  # Tenor and soprano drift in and out at the periphery
  for k,m in enumerate(voicing):
   soft(s-.16+k*.14,m,1.49,.126,u(-.68,.68),.59)
  # A mirror chord, heard as the wall exits the frame.
  key(s+.901,voicing[1]+12,.094,(-1)**j*.56,.254)
  key(s+1.03,voicing[2],.103,(-1)**(j+1)*.78,.292)
 echo(.3,.178,3)
 au.A[:]+=diffuse(au.A,1.67,119,4170,.029)*.49
 for j,n in enumerate((38,35,31,33)):
  s=j*1.2
  # Doppler and a breath as each counter rushes past.
  t=time(1.08);a=t/.72
  q=phi(hz(n)+2+14*sm((t-.46)/.27)-16*sm((t-.715)/.095))
  vol=edge(t,.73,.29)
  put(s+.17,(sin(q)+.29*sin(2*q)+.13*sin(3*q))*vol,.52)
  for p in (-1,1):
   t=time(.72)
   q=phi(hz(n+31)*(.75+.52*sm(t/.36)-.57*sm((t-.35)/.09)))
   loc=t-.355
   y=sin(q+.45*sin(q*1.5))+.63*noise(t,160,730)+.12*noise(t,680,4200)
   put(s+.54+.01*p,y*(1+(loc/.079)**2)**-1*edge(t,.121,.16),.126,p*.71)
 end(.145,.91,-17.5,28,.65)

def pleat():
 begin('pleat',4.4)
 # A steel sheet has mechanical memory. Let its modes stiffen with tension,
 # then collapse into the pitch of the next hinge as each leaf shuts.
 for k,(s,d,f1,f2) in enumerate([(.37,1.03,109,189),(1.55,.63,172,129),(2.60,1,164,113),(3.63,.47,124,75)]):
  t=time(d);a=sm(t/d);vol=edge(t,d*.61,d*.31)
  f=(f1+(f2-f1)*a)*(1+.002*rand(t,76)+.009*sin(t*4))
  p=(-1)**k
  y=.44*sin(phi(f))+.16*sin(phi(2.069*f))+.12*sin(phi(5.04*f))+.23*noise(t,115,370)
  z=(.18*noise(t,780,3560)+.11*sin(phi(4.356*f)))*(.39+.59*rand(t,37))
  put(s,(y+z)*vol,.425,(a-.5)*1.24*p)
  t1=time(.15)
  for j in range(11):
   l=j/10
   # Hinges slipping under load, microscopic double strikes.
   at=s+d*(.31+.67*l**1.14)
   pp=(l-.5)*1.4*p
   put(at,ring(t1,372-115*l,.024,(1,1.465,3.993,5.077,8.856)),.026+.022*l,pp)
   tap(at+.009,.026,pp,985-530*l,.52)
  if k in (0,2):key(s+.08,55 if k==0 else 50,.052,p*.3,.23)
 for j,(s,f,v) in enumerate([(.45,243,.25),(1.40,152,.92),(2.18,221,.49),(2.60,203,.27),(3.60,189,.76),(4.1,124,.78)]):
  for p in (-1,1):
   t=time(.415)
   # Thin bright flanges over a massive dry socket
   put(s+.0019*p,(ring(t,f*(2.21+.019*p),.077,(1,2.34,3.066,4.117,6.022))+.96*noise(t,1320,7310)*e(t,.006)),v*.219,p*.56)
   tap(s+.023+.0024*p,v*.188,p*.59,478+p*40,.82)
  knock(s,v*.66,0,f,.055)
  tight(s+.004,v,.03,f*.507)
  if j in (1,4,5):
   t=time(.74);a=phi(f*(.384+.117*np.exp(-t/.027)))
   put(s,(sin(a)+.23*sin(a*2.2))*e(t,.126),v*.61)
   knock(s+.053,v*.093,-.37,224,.027)
   knock(s+.084,v*.061,.48,412,.027)
 end(.23,.59,-17,31,.71)

def bow(s,m,d,v,p,attack=.45,n=9):
 # Slowly excited metal. Weakly bowed partials with drift and sympathetic modes.
 t=time(d);f=hz(m);y=np.zeros_like(t);k1=rand(t,6)
 for k in range(1,n+1):
  a=phi(f*k*(1+.00009*k*k+.0018*k1+.0025*rand(t,4)+.0007*rand(t,200)))
  harm=sin(a+u())
  y+=(harm*(.95+rand(t,4)*.37)+noise(t,f*k*.965,f*k*1.025)*.144)/(k**.97)
 y+=.046*noise(t,650,1270)
 put(s,y*edge(t,d*attack,d*(1-attack)),v,p)

def relief():
 begin('relief',4.80)
 # The A sounds an A. Deep moving whisper appears out of black oxide,
 # the E hangs above the fundamental and resolves into amber.
 for m,s,d,v,p,a in [(33,.023,4.65,.34,-.18,.49),(40,.32,3.78,.099,.4,.54),
                     (45,.0,4.64,.21,-.36,.48),(47,.47,2.33,.067,.37,.72),
                     (52,.19,3.86,.115,.29,.49),(59,.67,3.42,.054,-.74,.48),
                     (64,.06,3.07,.041,.65,.67),(60,1.93,2.32,.074,.69,.46),
                     (57,1.07,3.40,.073,-.41,.49)]:
  bow(s,m,d,v,p,a,n=7 if m<55 else 4)
 # Diffuse reflections and a resonant metal edge grazed with steel wool.
 for s,f,p,v in [(.35,659.255,-.41,.108),(3.25,440,.38,.144)]:
  t=time(1.55)
  y=np.zeros_like(t)
  for j,r in enumerate([1,1.5015,1.998,2.986,3.544,4.219]):
   q=f*r
   y+=sin(q*t+u())*e(t,.38/(1+.22*j),.019/(1+.05*j))/(1+.81*j)
  y+=(.177*noise(t,1120,6580)+.25*noise(t,520,3340))*e(t,.114,.033)
  put(s-.019,y,v,p)
  t=time(.33);vol=edge(t,.24,.064);a=t/.33
  put(s-.24,noise(t,1800,8920)*vol*(.5+rand(t,312)**2),v*.32,p*(1+a*.4))
  for j in range(26):
   seed=u()
   tap(s-.139+seed*.265,u(.002,.013),p+u(-.24,.24),u(1140,1930),.24)
 soft(2.067,28,1.12,.147,.0,.187)
 for p in (-.76,.76):
  air(.116,4.46,.138,39,174,p,.49,5)
  air(.57,3.25,.056,214,515,p,.53,3)
  air(1.72,1.42,.024,720,3350,p,.42,14)
 # Steel gong struck by felt. No hard transient.
 t=time(2.02)
 put(2.19,ring(t,110,.44,(1,1.495,2,2.977,4.968),.117),.158,.13)
 end(.366,1.67,-18.5,32,.66)

def detent():
 begin('detent',4.)
 # A winding 5-voice machine. Each column has its own resonant length.
 numbers=[74,69,64,66,69]
 for k,(launch,stops,tones) in enumerate([
   (.23,[.83,.90,.97,1.04,1.11],[64,59,64,64,66]),
   (1.47,[2.07,2.14,2.21,2.28,2.35],[57,59,66,61,64]),
   (3.12,[3.728,3.734,3.74,3.746,3.752],numbers)]):
  for j,(stop,m) in enumerate(zip(stops,tones)):
   p=(j-2)*.337
   st=launch+.022*j;d=stop-st;f=hz(m)
   t=time(d);a=t/d
   accel=sm(a/.24)*sm((1-a)/.32)
   q=phi((82+139*accel)*(1+.071*j))
   y=(sin(q+.44*sin(q*.492))+.23*sin(2.12*q)+.49*noise(t,260,2040))*edge(t,.066,.041)
   put(st,y,.06,p)
   # Toothed cam. Two-stage brass contact on every tooth.
   sample=8+2*(j%2)
   for n in range(sample):
    b=n/sample;phase=(np.arcsin(2*b-1)+pi/2)/pi
    ss=st+d*phase
    tap(ss,.066+u(0,.05),p,660+102*j,.45)
    tight(ss+.009,.029,p,343+j*12)
   cv=.66 if k==2 else 1
   tap(stop,.48*cv,p,f*2.41,.88)
   knock(stop+.002,.35*cv,p,f*.53,.032)
   tap(stop+.018,.144*cv,-p,f*3,.47)
   t=time(.371)
   put(stop,ring(t,f,.075,(1,2,3.978,4.89,7.127),.001),.247*cv,p)
  tight(launch,.35,0,92)
  s=stops[-1]
  drum(s,1.01,0,[55,49,73.4][k],.065)
  # Magnetic clutch and counterweighted resets
  tight(s+.043,.26,.16,162)
  tap(s+.071,.14,-.1,720,.53)
  if k<2:
   key(s+.003,[45,40][k],.33,.05,.133)
   tap(s+.19,.113,-.08,1178,.91)
 for s,n,p in [(2.565,66,-.27),(2.778,69,.02),(2.914,71,.33)]:
  tap(s,.09,p,967,.65);key(s,n,.127,p,.066)
 end(.157,.397,-17.2,48,.89)

def paper(s,d,v,p,width=1):
 # Flickering grain clusters. A few thick fibres rip audibly through the bed.
 t=time(d);a=sm(t/d)
 y=(.3*noise(t,450,920)*(.34+rand(t,32))+.58*noise(t,1000,7400)*np.abs(rand(t,386))**1.9)
 put(s,y*edge(t,.098*d,.08*d),v,p+(a-.5)*width)
 for j in range(round(d*235)):
  b=u();h=330+1467*b+u(-240,740);tt=time(u(.003,.021))
  z=noise(tt,h,h*1.73)*e(tt,u(.00067,.0041),.00013)
  put(s+b*d,z,v*u(.05,.78)*(.26+math.sin(b*3.14)*.7),p+(b-.5)*width)
def iris(s,v,p):
 # Mirror flipping, shutter curtain and return spring.
 for l,x in enumerate((0,.041)):
  q=s+x
  tap(q,v*.45,p,1278-790*l,.77)
  t=time(.078)
  put(q+.001,(noise(t,560,1840)*e(t,.009)+.56*noise(t,1244,6884)*e(t,.006)),v*.39,p)
  tight(q+.003,.69*v,p,181-67*l)
  tap(q+.010,v*.212,p+.067,635+243*l,.51)
  tap(q+.017,v*.112,p-.053,456,.43)
  put(q,ring(t,351-122*l,.024,(1,1.5,3.78,6.44)),v*.128,p)
 hatch(s+.009,.067,v*.094,p,2809,7640,230)
def palimpsest():
 begin('palimpsest',4.8)
 # A backwards-spun upright. Rust on magnetic tape around an old darkroom.
 for s,n,d,v,p in [(.08,38,.71,.174,-.11),(.17,57,.46,.12,.33),(.39,61,.42,.073,-.45),
                   (1.208,45,.31,.089,.11),(1.63,50,.28,.097,-.22),
                   (2.483,43,.42,.123,.03),(3.34,38,.45,.22,-.12),(3.382,54,.37,.109,.33),(3.48,59,.27,.087,-.26)]:
  key(s,n,v,p,d)
 au.A[:]+=diffuse(au.A,1.35,200,3440,.015)*.47
 t=time(4.8)
 for p in (-.56,.62):
  # modulation and analog noise floor
  put(0,(.011*noise(t,91,647)+.004*noise(t,1560,6220))*edge(t,.17,.25),1,p)
 for k in range(29):
  tap(u(.0,4.8),u(.001,.017),u(-.87,.87),u(558,2790),.147)
 for s,d,p,v in ((.06,.61,-.22,.043),(.75,.375,.32,.039),(4.157,.566,.08,.051)):
  t=time(d);a=t/d
  f=env(a,0,194,.27,257,.7,274,1,159)
  put(s,(.39*sin(phi(f+rand(t,33)*11))+noise(t,550,1370)+.33*noise(t,2100,4640))*edge(t,.35*d,.6*d)*(.7+rand(t,42)*.3),v,p)
  for j in range(15):
   q=(j+.5)/15
   tap(s+d*math.acos(1-2*q)/pi,v*.67,p+.094*q,u(480,1520),.37)
  tap(s+d,v*1.9,p,749)
 for j,stamp in enumerate([1.20,1.60,1.90,2.10,2.23,2.37]):
  p=(-1)**j*u(.1,.39)
  paper(stamp-.085,.091,.092,p,.23)
  iris(stamp,[.55,.46,.42,.38,.342,.419][j],p)
 paper(2.53,.651,.187,0,1.05)
 paper(2.85,.228,.097,-.16,.65)
 tap(3.18,.127,.25,1000)
 # The ink roller stops against the chase.
 s=3.33
 t=time(.41)
 put(s,(noise(t,65,475)*e(t,.045)+.54*noise(t,570,2277)*e(t,.018)),.492)
 knock(s+.003,.52,.02,138,.074)
 drum(s+.001,.85,f=72,life=.074)
 for dt,p in ((.038,-.5),(.044,.39),(.075,.55)):
  tap(s+dt,.08,p,636,.55)
 air(4.02,.624,.087,84,472,.09,.54)
 end(.122,.34,-18,42,.79)

def register():
 begin('register',4.2)
 # Thirteen K impressions, each playing one partial of a glissando.
 # The lowest and highest are the two outer rims of a slowly turning chord.
 pitches=[50,57,61,64,66,69,73,76,78,81,85,88,90]
 for j,m in enumerate(pitches):
  k=j-6;p=k/6
  start=.085+.027*(6-abs(k))
  duration=2.79-start
  t=time(duration)+start
  fan=sm((t-.125)/.925)
  spin=sm((t-1.10)/1.13)
  wind=sm((t-1.98-j*.013)/.63)
  xpos=.26*p*sm((t-.01)/.61)*(1-fan)+.78*sin(p*.442*fan+spin*.76)*(1-wind)
  freq=m+(1-fan)*(64-m)+wind*(69+12*np.sign(k)-m)+.46*sin(spin*1.4+j*.04)*fan
  f=hz(freq)*(1+.003*rand(t-start,9))
  y=(1.05-.54*abs(p))*(.31+.41*fan+.2*sin(spin+.15*j))
  a=phi(f);v=sm((t-start)/.48)*sm((2.802-t)/.289)
  b=.055*noise(t,360,5860)
  put(start,(sin(a)+.14*sin(2*a)+b)*v*y*edge(t-start)*(.95+.07*rand(t-start,6)),.162*(1.33-j*.072),xpos)
  # Print tines cascade in contrary motion
  key(.24+.034*j,pitches[j%6+2],.052,p*.72,.135)
  key(2.105+j*.0507,pitches[9-j%9],.072,-p*.71,.121)
 for j in range(3):
  soft(.96+.17*j,[38,45,52][j],1.65-.1*j,.196-j*.03,(j-1)*.38,.47)
 au.A[:]+=diffuse(au.A,.78,331,6800)*.336
 # One deliberate mechanical lock with a short chord and a lot of air.
 tight(2.80,.48,.0,145)
 tap(2.80,.177,-.19,1340,.62);tap(2.815,.151,.26,766,.55)
 for j,n in enumerate((50,57,64,66,73)):
  key(2.803+.0027*j,n,.18-.016*j,(j-2)*.18,.133)
 t=time(.721);a=t/.721
 for j,n in enumerate([54,66,73,78,81]):
  v=edge(t,.356,.354)
  q=phi(hz(n+5*sin(a*.50)+.07*rand(t,8)))
  put(3.409,(sin(q)+.088*noise(t,660,4117))*v,.116-.012*j,(j-2)*.34)
 tap(4.112,.079,.075,1041,.71)
 end(.25,.54,-18,47,.82)

def turbine():
 begin('turbine',4.)
 # The W is the rotor. Three hard stops suggest a straight pulse which
 # immediately folds back into a polyrhythm. Rising teeth feed FM sidebands.
 for j in range(12):
  a=(j+.3)/12
  s=.133+.924*np.arccos(1-2*a)/pi
  p=.65*math.cos(2*pi*a)
  tap(s,.27,p,638+1280*a,.56)
  tight(s+.001,.249,p,174+220*a)
  t=time(.112)
  put(s,ring(t,hz([45,57,60,69][j%4]),.024,(1,2.007,3.13,5.03)),.19,p)
 t=time(.893);a=t/.893
 y=sin(phi(47+54*sm(a))+.37*sin(phi(131+136*a*a)))
 put(.138,(y+.15*noise(t,72,940))*edge(t,.76,.081),.347)
 for s,v,f,p in [(1.055,1.05,55,0),(1.30,.88,55,-.38),(1.55,.97,55,.38),(1.80,1.07,55,0),(2.302,.98,55,0),(2.803,.95,55,0),(3.839,1.13,55,0)]:
  drum(s,v,p*.19,f,.081)
  tap(s,.17,p,675,.65)
  if s in [1.055,3.839]:snap(s,.391,p,178)
 for j,(s,n,d,v) in enumerate([(1.056,33,.181,.59),(1.305,40,.182,.69),(1.55,45,.17,.53),(1.805,33,.235,.64),(2.18,43,.086,.48),(2.31,33,.203,.686),(2.682,40,.112,.59),(2.81,33,.39,.69)]):
  t=time(d);q=phi(hz(n)*(1+.101*np.exp(-t/.007)))
  h=sin(q*2.03)*np.exp(-t/.125)*.86
  y=np.tanh(1.67*sin(q+h)+.39*sin(3*q+.07))
  put(s,y*edge(t,.006,d*.42),v,.08*(-1)**j)
 # Reversing stereo hats.
 for j in range(15):
  s=1.178+j*.125;v=(.021 if j%2 else .083)
  d=.047 if j%4!=2 else .126
  t=time(d)
  y=noise(t,4100,10340)*e(t,.24*d,.00016)
  put(s,y,v,(-1)**(j//2)*.35)
 snap(2.055,.242,-.19);snap(2.556,.28,.19);snap(3.053,.15,.14)
 t=time(1.841);a=sm(t/1.1);back=sm((t-.968)/.848)
 f=110+303*a-316*back
 q=phi(f)
 # Blade timbre and rotation decouple as the layers resolve to one.
 spin=phi(1.8+7.2*a-8.2*back)
 for p in (-1,1):
  blade=.2+.8*(.5+.5*sin(spin+p*.18))**2
  y=sin(q+.51*sin(q*1.5+p*.27))+.46*sin(q*.502)+.19*noise(t,670,2760)
  put(1.985,y*blade*edge(t,.625,.527),.147,p*.745)
  put(1.986,noise(t,153,488)*blade*edge(t,.812,.486),.099,p*.57)
 for j in range(13):
  s=3.105+.62*sm(j/12)
  tap(s,.078,-.5+j/12,1190-650*j/12,.63)
 end(.13,.34,-16.2,34,1.03)

def ricochet():
 begin('ricochet',4.8)
 # A single moving dot is the mallet. The notes pan with the contact
 # point. Its 6 and 9 play in complementary registers.
 tones=[(.34,53,.0,1.),(.82,65,.56,.78),(1.4,69,-.56,.74),(1.98,74,.0,.71),
        (2.3,72,.0,.62),(2.68,65,.0,.71),(3.18,62,-.56,.79),(3.64,67,.56,.74),
        (3.95,53,.0,.948),(4.37,65,.0,.75)]
 for j,(s,m,p,v) in enumerate(tones):
  f=hz(m);t=time(.854)
  # A soft rubber beater on anodised bars with a rounded detuned rebound.
  ph=phi(f*(1+.054*np.exp(-t/.014)-.019*np.exp(-t/.041)))
  vol=e(t,.157 if j not in (3,9) else .206,.0029)
  y=sin(ph)*vol+.186*sin(ph*3.989)*e(t,.060)+.052*sin(ph*7.793)*e(t,.022)
  y+=.17*sin(ph*.5)*e(t,.123)+.11*noise(t,245,2660)*e(t,.009)
  put(s,y,v*.64,p)
  tight(s+.006,.121*v,p,f*.5)
  if j in (0,3,6,9):
   key(s+.004,[60,65,53,60][j//3],.158*v,-p,.181)
   string(s+.017,[41,50,46,53][j//3],.254,.166*v,-p,1.6,.064)
  if j in (1,2,6,7):
   # End of a numeral pivoting into place behind the ball
   tap(s-.029,.031,p*.75,722,.53)
  if j==9:
   key(s+.021,69,.113,.22,.124)
   key(s+.031,72,.078,-.23,.109)
 # A fluttering little brush traces the upward arcs; the zero is quiet.
 for j,(s,m,p,v) in enumerate(tones[:-1]):
  next_s,n,x,_=tones[j+1];d=next_s-s-.089
  t=time(d);a=t/d
  contour=.41+.59*sin(a*.5)
  y=(noise(t,524,1763)*.42+noise(t,3300,6511)*.27)
  put(s+.041,y*contour*edge(t,d*.33,d*.67),.015,p+(x-p)*a)
 end(.171,.54,-17.9,65,.758)

def gauge():
 begin("gauge",4.)
 # At 80% width the I in WIDE centres on x=491.8553. Microclicks inherit
 # the exact 83-position slider and the easing of both graphic gestures.
 t=time(4)
 a=sm((t-3.35)/.46)
 u1=.5-.5*np.cos(pi*clip((t-.075)/.620))
 x=140+(491.8553-140)*u1+359*np.sin(pi*u1)
 x+=42*np.where(t>.695,sin(np.maximum(0,t-.695)*36/(2*pi))*np.exp(-np.maximum(0,t-.695)*10),0)
 x=x*(1-a)+140*a
 tooth=np.floor(83*x/1080-.5)
 for h in np.flatnonzero(tooth[1:]!=tooth[:-1]):
  a1=x[h]/1080
  tap(h/sr,.043+.019*(tooth[h]%6==0),1.35*(a1-.5),530+1250*a1,.25)
 # A capacitor is tuned by the slider. It rises, overshoots and rebounds.
 contour=sm((t-.089)/.24)*sm((.723-t)/.12)+.63*sm((t-3.34)/.23)*sm((3.81-t)/.09)
 slide(0,t,83+228*x/1080,.094,contour,(x-360)/950,.55)
 tap(.695,.236,.0,857,.62);tight(.699,.245,0,194)
 # Spring release, with three detents aligned to the entering letters
 t=time(.388)
 q=phi(192+103*np.exp(-t/.098)*sin(9.3*t)+234*np.exp(-t/.04))
 put(.832,(sin(q)+.21*sin(2.11*q)+.11*noise(t,410,2790))*e(t,.079),.201,.11)
 for j,s in enumerate((.88,.954,1.016)):
  tap(s,.132,(j-1)*.47,1127-j*225,.69)
  key(s,[64,61,57][j],.117,(j-1)*.47,.045)
 for j,s in enumerate((1.26,2.548)):
  k=[1.,1.27][j]
  drum(s,.93*k,f=(55,46)[j],life=(.076,.115)[j])
  t=time(.321)
  put(s,(.73*sin(phi(110+105*np.exp(-t/.004)))+.35*noise(t,806,4120))*e(t,.027),k*.71)
  for p in [-.6,.6]:
   tap(s+.003*p,k*.24,p,922+142*p)
   tap(s+.018,k*.131,-p,644+43*p)
  if j:
   tight(s+.051,.199,.17,106)
   tap(s+.09,.069,-.12,1376)
 # The sweep is a 46-step sequencer. Lighter cuts have a higher pitch.
 t=time(4)
 width=1-(1-clip((t-1.62)/.925)**2)**2
 w=width*(1-sm((t-3.045)/.295))
 ticks=np.rint(w*45)
 for h in np.flatnonzero(ticks[1:]!=ticks[:-1]):
  m=ticks[h];st=h/sr
  p=(m-22.5)/30
  tap(st,.041,p,780+16*m,.34)
  tt=time(.048);f=hz([45,47,52,57,59,64,69,71,76,81][int(m//5)])
  put(st,sin(f*tt)*e(tt,.009,.00062),.10,p*.53)
 vol=clip(np.abs(np.gradient(w))*sr/1.58)**.72
 slide(0,t,78+38*w,.27,vol,p=0,col=.72)
 put(0,noise(t,53,529)*vol,.058)
 for j in range(3):
  tap(3.34+j*.036,.076,.36-j*.36,917+j*279,.34)
 tap(3.808,.146,-.4,656,.97);tight(3.81,.117,0,139)
 end(.105,.23,-17.5,34,.753)

def vowel(s,m,d,v,p,attack):
 # Bowed harmonics swell into three broad resonating chambers.
 t=time(d);f=hz(m)
 a=phi(f*(1+.0032*rand(t,13)+.0018*sin(t*4.7)+.002*sin(t*.58)+u(-.002,.002)))
 y=np.zeros_like(t)
 for k in range(1,min(21,int(6300/f))):
  y+=sin(k*a+u())/(k**.94)*(.87+.13*rand(t,18))
 y+=.061*noise(t,110,2990)
 damp=sm(t/d)
 z=.36*bp(y,122,870)+.56*bp(y,430,771)+.49*bp(y,900,1530)+.28*bp(y,2450,3250)
 put(s,z*edge(t,d*attack,d*(1-attack)),v,p)

def arc():
 begin('arc',4.5)
 # Headphone-scale darkroom: opening slit, single aperture, one tiny spark.
 # Then a band of white light fed by a tuned 100 Hz arc and the orchestra.
 for j,m in enumerate([31,38,43,50,55,58,62,65,69,74,81]):
  delay=u(.0,.29)+(.512 if j>6 else .0)
  start=1.083+delay;dur=3.6-start
  pan0=(-1)**j*u(.19,.91)
  if j<5:bow(start,m,dur,.245-.025*j,pan0,.65,9)
  if j>=3:
   vowel(start,m,dur,.205-.009*j,pan0,.59)
   vowel(start+.108,m,dur-.024,.126,-pan0,.5)
 soft(.12,33,1.36,.117,-.19,.735)
 soft(.27,34,1.24,.055,.27,.89)
 t=time(.309);put(.674,(noise(t,420,3790)*e(t,.037)+.32*noise(t,4130,9200)*e(t,.021)),.21,-.11)
 tap(.68,.23,-.16,1270);tap(.721,.106,.32,840)
 t=time(.68);q=phi(1450+1380*sm(t/.58))
 put(.713,(sin(q)+.71*noise(t,1020,3880))*edge(t,.59,.068),.008,.12)
 air(.12,.58,.034,340,1200,-.22,.89);air(.886,.505,.046,162,829,.25,.92)
 # Springier reverberant chamber for the score. Keep ignition small and
 # fiercely dry at its front edge, then add stereo afterwash.
 au.A[:]+=diffuse(au.A,1.39,104,4690,.021)*.428
 t=time(2.076)
 vol=edge(t,.002,.053)*(.65+.21*rand(t,93)+.17*rand(t,26))*(1-.18*sm((t-.2)/.44))
 hum=phi(100.7+4*rand(t,52))
 y=sin(hum)+.61*sin(hum*2)+.29*sin(hum*3.07)+.24*sin(hum*5)
 put(1.42,y*vol,.126)
 for p in (-.73,.73):
  breath=noise(t,70,526)+.47*noise(t,620,2640)+.17*noise(t,3340,7800)
  put(1.42,breath*vol,.175,p)
  # Low dry gas explosion. The bass is turbulent, without a drum envelope.
  put(1.42,(noise(t,34,207)+.31*noise(t,420,3280))*e(t,.167,.002),.523,p*.58)
  put(1.418,noise(t,570,4970)*e(t,.018),.296,p)
 # Sparks explode and draw separate little trajectories.
 for h in range(271):
  s=1.42+1.999*u()**1.13
  d=u(.004,.041);t=time(d);f=u(850,5800)
  vol=u(.027,.21)*u(.34,1.)
  p=u(-.86,.86)
  z=noise(t,f*.52,f*1.52)*e(t,u(.001,.004),.00014)
  put(s,z,vol,p)
  if h%11==0:
   t=time(.098)
   q=phi(u(1260,3290)*(1-.328*sm(t/.085)))
   put(s,sin(q)*e(t,.017),vol*.19,p)
 au.A[:]+=diffuse(au.A,.314,270,6729,.006)*.136
 t=time(4.5);au.A[:]*=sm((3.45-t)/.009)[:,None]
 # Cut the power completely, let the air come back and one droplet cool.
 air(3.496,.991,.026,170,790,.27,.43,7)
 t=time(.496)
 put(3.958,ring(t,783.99,.126,(1,1.499,2.314,4.065),.003),.087,-.31)
 put(3.977,ring(t,781.38,.112,(1,1.502),.006),.047,.45)
 end(.0,.33,-17.7,34,.65)

def register_lock():
 # Let the first and last K and their middle ancestor each play a note,
 # on the version numbers as they lock onto the three respective stamps.
 import io,os
 begin('register-lock',4.2)
 dist=locate_font().parent
 paths=[Path(os.environ.get('WALTZ_080','history/WaltzWork-Display-0.80.ttf')),
        out.parent/'archaeology/history/WaltzWork-Display-0.80.ttf']
 path=next((p for p in paths if p.is_file()),None)
 work80=str(path) if path else io.BytesIO(subprocess.check_output(['git','show','c9c4dfdea84fd4112d2c4429aabc6cbf0471f8c9:dist/WaltzWork-Display.ttf'],cwd=dist))
 fonts=[str(dist/'specimen/assets/HutaKrolewska-V5.1-VF.ttf'),work80,str(locate_font())]
 # Rust-red, blue, carbon black. One voice per proofer, left to right.
 pitches=[42,49,54,56,61,64,66,68,71,73,76,78,80]
 for j in range(13):
  n=pitches[j];p=(j-6)/7
  start=.045*j+.172
  d=.62+u(.07,.16);t=time(d)
  vol=edge(t,.19,d-.19)
  f=hz(n)*(1+.114*np.exp(-t/.064)+.004*rand(t,4))
  slide(start,t,f,.098*(1-.047*j),vol,p=p,col=.28)
  tap(start+.198,.051,p,758+40*j,.32)
 # Geometrically measured K spectra, heard as three separate strokes of
 # the arm, join and leg and reunited at 2.8 seconds as one chord.
 shapes=[letter('K',710,100,50,face) for face in fonts]
 for j,(s,pitch,p) in enumerate([(.861,57,.41),(1.449,54,-.44),(2.002,49,.29)]):
  d=.93;t=time(d)
  vol=edge(t,.218,.69)*(.9+.1*rand(t,9))
  a=sm((t-.191)/.52)
  f=hz(pitch)*2**((sm(t/.189)-1)*.47+.025*rand(t,3))
  soundprint(s-.209,d,f,shapes[j],.307,vol,a,p*.7)
  soundprint(s-.212,d,f*2.013,shapes[j],.136,vol,1-a,-p*.61)
  string(s,pitch-12,.424,.384,-.12,1.42,.138)
  key(s+.004,pitch+12,.169,p,.141)
  key(s+.042,pitch+19,.056,-p,.124)
  tap(s-.004,.175,p,637+j*306,.77)
  tap(s+.019,.066,-p,535,.49)
  tight(s,.427,p*.52,[148,123,83][j])
  air(s-.131,.148,.039,770,2685,-p,.87)
 # A short, low glass cascade into a precisely registered chord.
 for j in range(13):
  s=2.313+.034*j
  key(s,pitches[12-j],.047,-(j-6)/8,.063)
  tap(s+.028,.029,(j-6)/8,970-j*43,.5)
 au.A[:]+=diffuse(au.A,.74,232,5640,.032)*.341
 for j,m in enumerate([49,56,64]):
  t=time(.654)
  soundprint(2.8,.654,hz(m),shapes[j],.224,e(t,.127,.002),.5,(j-1)*.22)
  key(2.801+.0021*j,m+12,.094,.3-j*.3,.139)
 tight(2.795,.645,.0,121);tap(2.795,.271,.0,839)
 knock(2.819,.208,.074,253,.031)
 # Red proof flashes over the cut, the scale returns in a blur.
 for j,m in enumerate([49,57,66,73,76]):
  t=time(.748);a=t/.748;v=sin(.5*a)**2
  f=hz(m+5*v+.071*rand(t,11))*(1-.002*j)
  slide(3.394,t,f,.087,v,p=(j-2)*.377,col=.21)
 for j in range(9):
  tap(3.81+.024*j,.041,-(j-4)/6,830+124*j,.44)
 end(.194,.49,-17.7,38,.82)

tracks=['pull','temper','opor','pleat','relief','detent','palimpsest','register-lock','turbine','ricochet','gauge','arc']
if __name__=='__main__':
 for track in (sys.argv[1:] or tracks):
  if track not in tracks+['register']:raise ValueError(track)
  globals()[track.replace('-','_')]()
