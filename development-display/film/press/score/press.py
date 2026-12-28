"""PRESS. The mill as a rhythm machine. 144 frames / 12 pulses / 150 bpm.
Times in frames, relative pitches in semitones over a 50 Hz shop-floor hum."""
from mix import *
from functools import lru_cache
import mix, json, os

def locate_font():
 base=Path(__file__).resolve()
 # Locate the worktree both during production and once sources are filed.
 if os.getenv("WALTZ_FONT"):return Path(os.environ["WALTZ_FONT"])
 for root in list(base.parents)+[p/"sites"/"waltz-work-type-lab" for p in base.parents]:
  p=root/'dist'/'WaltzWorks-Display.ttf'
  if p.exists():return p
 raise FileNotFoundError('Set WALTZ_FONT to the 0.88 Display TTF path.')

archive=out/"scan.json"
scans=json.loads(archive.read_text()) if archive.is_file() else {}
@lru_cache(256)
def letter(ch,w,d,r,ftag=None,version=88):
 """Turn real ink per scan line into Fourier partials. Keep enough air around
 the shape that the wavetable joins with no discontinuity on either axis."""
 key=f"{version}:{ch}:{w}:{d}:{r}:{ftag or '-'}"
 if key in scans:
  return [np.array(a)+1j*np.array(b) for a,b in scans[key]]
 from PIL import ImageFont
 font_file=locate_font()
 if version==60:
  font_file=font_file.with_name('WaltzWork-0.6-VF.ttf')
 elif version!=88:
  name=f'WaltzWork-Display-0.{version}.ttf'
  folders=[Path(os.getenv('WALTZ_HISTORY','.')),out.parent/'joint'/'history',
           out.parent.parent/'history',out.parent.parent/'studies'/'director'/'history']
  font_file=next(x/name for x in folders if (x/name).is_file())
 ft=ImageFont.truetype(str(font_file),768)
 ft.set_variation_by_axes([w,d,r,0,0,0][:len(ft.get_variation_axes())])
 bit=ft.getmask(ch,mode='L',features=[ftag] if ftag else None)
 im=np.array(bit,dtype=float).reshape(bit.size[::-1])/255
 def spectral(y):
  z=np.fft.rfft(np.pad(y,len(y)//12))[1:17]
  return (z/np.linalg.norm(z))*np.exp(-.08*np.arange(len(z)))
 z=[spectral(im.sum(axis=j)) for j in range(2)]
 scans[key]=[[a.real.tolist(),a.imag.tolist()] for a in z]
 return z

def soundprint(s,d,f,partials,v,contour,morph=0,p=0):
 t=time(d);a=phi(f) if np.ndim(f) else f*t
 y=np.zeros_like(t)
 for k,(a1,a2) in enumerate(zip(*partials),1):
  b=a1*(1-morph)+a2*morph
  y+=np.real(b)*sin(k*a+.25)-np.imag(b)*sin(k*a)
 put(s,y*contour*edge(t),v,p)

def pitch(k):return hz(k+31)
def hit(frame,v=1,p=0,deep=0,span=.109):
 # Three points of contact. Falling ram, a short bed slam, flanges ringing off.
 s=frame/30;f=pitch(deep)
 t=time(5*span)
 p0=phi(f+94*np.exp(-t/.018)+175*np.exp(-t/.004))
 ram=np.tanh(2.18*sin(p0)+.66*sin(2.007*p0+.03)+.41*sin(p0*2.98))*e(t,span,.0012)
 bed=.43*noise(t,101,421)*e(t,.030)+.154*noise(t,516,4239)*e(t,.011)
 put(s,ram+bed,v,p*.27)
 t=time(.241)
 a=ring(t,2.965*f,.049,(1,1.899,2.063,5.17,8.122),.0004)
 put(s+.003,a,.366*v,p)
 for q in [-1,1]:
  tap(s+.009+.005*q,v*.088,q*.51,620+119*q,.64)
def die(frame,v=.6,p=0,k=12):
 # Alloy rim. The little spring is heard a few milliseconds late.
 s=frame/30;f=pitch(k);t=time(.41)
 a=ring(t,f*1.51,.078,(1,1.86,2.052,3.991,6.078,8.14),.00045)
 put(s,a+.62*noise(t,840,4810)*e(t,.0075)+.41*noise(t,440,941)*e(t,.013),v,p*.87)
 tap(s+.011,.34*v,-p*.48,1226,.71)
 tight(s+.007,v*.58,p*.54,f*.74)
def snip(frame,v=.38,p=.17,k=24):
 s=frame/30;f=pitch(k);t=time(.164)
 y=ring(t,f,.029,(1,1.499,3.114,4.056,7.26))
 put(s,y+.81*noise(t,770,3910)*e(t,.014),v,p)
 for m,a in enumerate([.48,.71,.55]):
  put(s+.0058*m,noise(t,1390,6210)*e(t,.0038),v*a,p+.08*m)
def clink(frame,v=.14,p=0,k=36):
 s=frame/30;t=time(.132);f=pitch(k)
 put(s,ring(t,f,.019,(1,2.096,2.85,4.141))+.41*noise(t,1890,7900)*e(t,.0043),v,p)
 tap(s+.006,.32*v,p*.46,f*1.81,.36)
def rim(frame,v=.06,p=.23,life=.019):
 s=frame/30;t=time(life*5.5)
 y=(noise(t,4110,10041)+.35*noise(t,2219,3529))*e(t,life,.00016)
 put(s,y,v,p)
def hiss(start,end,v,p=0,peak=.82,hi=4520):
 d=(end-start)/30;t=time(d);vol=edge(t,max(.0004,d*peak),max(.001,d*(1-peak)))
 y=noise(t,760,hi)*(.65+.31*rand(t,27))+.62*noise(t,116,630)+.16*noise(t,4600,8470)
 put(start/30,y*vol,v,p)
def bass(start,end,k=0,v=.52,skew=0,drive=1.36):
 # 50Hz fundamental with unsynchronised upper partials through a slightly
 # overdriven virtual cabinet, making the melody readable on small speakers.
 s=start/30;d=(end-start)/30;t=time(d);a=t/d
 f=pitch(k+skew*sm(a))*(1+.055*np.exp(-t/.012)+.0033*sin(4.27*t))
 q=phi(f)
 y=np.tanh((sin(q)+.46*sin(2.005*q-.07)+.33*sin(3.005*q+.024)+.27*sin(5.017*q))*drive)
 z=sin(q*.998)*.49+y*.73
 put(s,z*edge(t,.004,min(.064,d*.43)),v)
def sense(start,end,k,v=.18,p=0,ch='W',w=840,d=100,glide=0,peak=.31,morph=.6,ftag=None,r=50,version=88):
 # Let the actual letter's ink distribution set the harmonic fingerprint.
 s=start/30;dur=(end-start)/30;t=time(dur);a=t/dur
 f=pitch(k+glide*sm(a))*(1+.0035*rand(t,7.1))
 wave=letter(ch,w,d,r,ftag,version)
 soundprint(s,dur,f,wave,v,edge(t,max(.001,dur*peak),max(.002,dur*(1-peak))),morph*sm(a),p)
def chime(frame,k,v=.16,p=0,life=.119):
 # Pitch with an oxide bloom from a short felt strike on a tuned billet.
 t=time(life*5.2);f=pitch(k)
 ph=phi(f*(1+.0031*rand(t,4)+.017*np.exp(-t/.012)))
 y=sin(ph)*e(t,life,.003)+.28*sin(ph*2.011)*e(t,life*.72)+.19*sin(ph*4.063)*e(t,life*.42)
 put(frame/30,y+.16*noise(t,610,3960)*e(t,.009),v,p)
def rake(start,end,n=11,v=.11,reverse=False,p=0):
 for j in range(n):
  x=(j+.5)/n
  loc=1-(1-x)**1.73
  if reverse:loc=1-loc
  s=start+(end-start)*loc
  clink(s,v*(.53+.53*x),p+.36*(x-.5),32+9*x)
def room(wet=.172,decay=.458,loud=-16.7,glue=.97):
 end(wet,decay,loud,30,glue)

# 1. Three accents bring out the hidden rhythm of the sentence.
def stomp():
 begin('stomp',4.8)
 for j,(fr,k,ch) in enumerate([(0,12,'H'),(6,15,'D'),(12,19,'Y')]):
  fr=max(fr,.04);p=(j-1)*.29
  die(fr,.402+j*.063,p,k)
  chime(fr,k+12,.268,p,.043)
  sense(fr,fr+5,k,.254,p,ch,790,100,0,.047)
  if j!=1:hit(fr,.41,0,k-12,.05)
 # Draw a breath. The H / D / Y motif comes back descending on the answer.
 rake(18,23.76,8,.073);hiss(17.2,23.88,.117,.24,.79)
 snip(24,.396,-.21,25)
 hit(24,.913,-.31,0,.072)
 sense(24,32.35,12,.37,-.21,'L',800,94,12,.065)
 clink(33,.268,.31,41)
 tight(1.1,.31,.26,200)
 hit(36,1.147,-.069,-2,.136);die(36.4,.32,.26,7)
 bass(36.28,42.5,-2,.305,0)
 rim(42.96,.135,.16,.046);die(43,.298,.29,18)
 hiss(43,47.77,.134,-.11,.85)
 hit(48,1.423,0,0,.154);snip(48,.38,.19,20)
 hit(54,.593,.29,0,.064);die(54,.24,-.28,12)
 sense(48,58,7,.39,.06,'S',1000,121,-7,.082)
 # Interrogation. Light chime heard alone. Then the answer.
 chime(60,38,.273,.0,.102)
 sense(60,79,12,.063,.17,'?',475,100,2,.32)
 clink(79,.094,-.14,39)
 hiss(78.75,83.92,.084,.0,.79)
 die(84,.577,-.22,19)
 chime(84,31,.25,-.19,.052)
 snip(90,.395,.14);chime(90,27,.215,.14,.057)
 hit(96,1.16,.0,0,.119);die(96,.384,-.09,12)
 sense(96,105.4,12,.43,.21,'F',930,100,0,.045)
 # Tiny key tick after the word. A metal key bottoms out, followed by the return spring.
 clink(108,.162,.0,40)
 tap(120/30,.263,-.095,811)
 tight(120/30,.62,0,123)
 tap(120/30+.016,.181,.126,536)
 chime(120.3,24,.157,-.15,.068)
 tap(124/30,.095,.1,1544,.69)
 rake(130,142.76,10,.063,True)
 hiss(130,143,.063,.3,.43)
 room(.14,.344,-16.1,.974)

def scale():
 begin('scale',4.8)
 # Every numeral drives a voice made from its own weight, with light
 # strokes at the top of the scale answering a thickening bass line.
 figures=[(0,'1',100,36),(12,'1',100,31),(24,'1',100,27),(36,'2',200,24),
          (48,'3',300,19),(54,'4',400,22),(60,'5',500,24),(66,'6',600,27),
          (72,'7',700,31),(78,'8',800,34),(84,'9',900,36)]
 for j,(fr,ch,w,k) in enumerate(figures):
  fr=max(fr,.04);p=(-1)**j*.23
  v=.44+j*.042
  if j>0:
   rake(fr-3.85,fr-.19,5,v*.076,j%2,p)
   hiss(fr-4,fr-.1,.014+.0034*j,-p,.70)
  kick=((j%2==0 and j>=2) or j in (0,3))
  if kick:hit(fr,v*(.57+.051*j),-p,7 if j in (0,3) else 0,.056 if j<10 else .099)
  else:snip(fr,v*.44,p,24)
  die(fr,v*.418,p,k-6)
  rim(fr+2.84,.045+.001*j,p,.013)
  d=8.7 if j<4 else 5.17
  chime(fr,k,.258,p,.074)
  sense(fr,fr+d,k,.237+j*.011,p,ch,w,100,0,.068)
  if j in (4,6,8):bass(fr+.34,fr+5,[7,3,0][(j-4)//2],v*.54)
 # A subdivision is deliberately missing before the 1000 impact.
 mix.A[:]+=diffuse(mix.A,.42,334,5813,.012)*.12
 rake(90.2,95.93,15,.083)
 hiss(90,95.91,.213,.05,.815)
 hit(96,1.561,0,-1,.235);die(96.13,.463,.0,12)
 snip(96.29,.192,-.22,19)
 sense(96,117,12,.489,.051,'1',1000,100,0,.047)
 sense(96,115,19,.16,.31,'0',1000,100,-.19,.04)
 # A falling tone traces the curve of the huge numeral 0 and vanishes in the 1.
 for k,p in [(19,-.47),(7,.36)]:
  sense(109,137,k,.213,p,'0',709,100,-12,.42)
 hiss(110,137,.062,-.27,.31)
 bass(105,131,0,.392,-5)
 clink(138,.113,.0,42)
 room(.169,.47,-16.5,.847)

def invcurve(a):
 x=np.linspace(0.,1.,1001)
 return np.interp(a,x**3*(10+x*(-15+6*x)),x)
def timeline():
 begin('timeline',4.8)
 # A measured offbeat tick, then the survey line winds through three years.
 def scrub(start,stop,p):
  # Thirteen marks for four places. Invert the physical carriage curve
  # to sound the three intermediate positions and a fourth accented lock.
  for j in (1,2,3):
   x=j/4
   clink(start+(stop-start)*invcurve(x),.116 if j==2 else .082,p*.6+(x-.5)*.63,30+13*x)
  hiss(start,stop,.021,p,.51)
 sense(.2,18,7,.147,-.3,'A',550,100,.06,.63,ftag='ss11')
 clink(6,.063,.42,31);snip(12,.196,-.29,31);tight(.4,.344,-.12,171)
 for j,(start,fr,k) in enumerate([(16,24,19),(28,36,22),(46,60,24)]):
  p=.35*(-1)**j
  scrub(start,fr,p)
  die(fr,.347+j*.075,p,k-5)
  if j!=1:hit(fr,.47+j*.17,-p*.5,0,.070)
  chime(fr,k+12,.12+j*.053,p,.242)
  sense(fr,fr+12,k,.202,p,'A',550,100,0,.066,ftag='ss11')
 clink(48,.21,.0,41)
 # Three separate beams align into a single A. Let them ring.
 for j,k in enumerate([0,7,12,15,22,26,31]):
  sense(60+2*j,94.67,k,.29/(1+j*.328),.114*(j-3),'A',550,100,0,.76,ftag='ss11')
 for j in range(8):rim(72+j*3,.044,.41*(-1)**j,.016)
 bass(72,94.39,0,.351)
 hiss(82,94.61,.095,-.21,.717)
 clink(84,.157,-.36,43)
 hit(96,1.08,.0,0,.161);die(96,.451,-.141,19)
 for j,k in enumerate((12,19,26,27,34,38)):
  chime(96+.142*j,k,.264-j*.023,.21*(j-2),.26)
  sense(96+.19*j,118,k,.221-j*.019,(j-3)*.17,'A',550,100,0,.113,ftag='ss11')
 # Fast carriage return
 for j in range(1,16):clink(116+23*invcurve(j/16),.084,.44-.88*j/16,43-13*j/16)
 hiss(119,139,.044,-.413,.38)
 tight(138/30,.26,.133,231)
 clink(138.46,.096,-.14,37.5)
 room(.217,.73,-17.34,.754)

def roll():
 begin('roll',4.8)
 # The mains frequency resolves to exactly 240 cycles across the seam.
 t=time(4.8);f=t*30
 pressure=sm((f-21)/19)*sm((91-f)/7)
 vol=.22+.59*pressure+.31*sm((f-7)/29)*sm((111-f)/22)
 x=sin(t*50)+.45*sin(t*100+.06)+.25*sin(t*200+.11)
 put(0,x*vol*(1+.11*sin(5*t)),.255,0)
 for p in (-.47,.47):
  q=phi(121+110*pressure+.63*rand(t,12))
  r=sin(q+.33*sin(3.02*q))+noise(t,263,1164)+.41*noise(t,1640,4680)
  put(0,r*vol*(.77+.34*sin(t*2.5+p)),.067,p)
 # Bearings and valve closing before the first contact
 for j in range(8):
  clink(.8+3*j,.047+.008*j,.29*(-1)**j,29+j%4)
 hiss(13,24,.146,-.196,.85)
 hit(24,.843,-.21,0,.072);snip(24.09,.312,.37,24)
 hiss(24,34,.083,.12,.07)
 sense(27,47.6,12,.284,-.19,'W',900,84,-5,.76)
 rim(36,.074,-.26,.041);rim(42,.095,.26,.021)
 # Rolling feed. Each die has its own chord voice from the corresponding letter.
 for j,(ch,k) in enumerate(zip('ZZTLLAW',[12,15,19,15,12,10,7])):
  fr=48+j*6
  p=-.42+.14*j
  sense(fr,fr+5.25,k,.389,p,ch,900,84,0,.115)
  die(fr,.387 if j%2 else .523,p,k)
  if j%2==0:hit(fr,.783,p,0,.078)
  else:rim(fr,.118,-p,.046)
  clink(fr+2.75,.083,p,36)
  if j in (1,3):snip(fr+.02,.182,p)
 hiss(89,103,.121,.27,.08)
 clink(90,.259,-.14,35);tight(3.005,.248,.0,156)
 # Lock: the reflected chime carries into the final pull out
 hit(108,.99,0,0,.123)
 for j,k in enumerate([12,19,26,34,39]):
  chime(108+.105*j,k,.211-.016*j,(j-2)*.18,.239)
  sense(108+.08*j,129.6,k,.15-.014*j,(j-2)*.16,'WALTZ'[j],900,84,0,.068)
 hiss(132,144,.068,-.41,.54)
 sense(131,144,24,.114,.32,'W',900,84,-12,.44)
 room(.194,.496,-16.85,.813)

def fold():
 begin('fold',4.8)
 # The four slanted strokes excite four wire resonances from left to right.
 t=time(.4);a=t/.4
 y=noise(t,1130,4230)*(.6+.43*rand(t,76))+.108*sin(phi(367+199*sm(a)))
 put(.401,y*edge(t,.061,.017),.128,-.59+1.18*a)
 clink(12,.13,-.58,36)
 snip(24,.317,.53,22);hit(24,.767,.0,7,.069)
 for j,k in enumerate([36,31,27,24]):
  fr=24+j*6
  p=.32*(j-1.5)
  die(fr,.362+j*.042,p,k-7)
  if j==2:hit(fr,.916,0,0,.067)
  sense(fr,fr+9,k,.214,p,'W',940,120,-.45,.084)
  clink(fr+2.93,.11,p,36+2*j)
  if j%2==0:rim(fr+4.5,.065,-p)
 # Gather the reflected room around the paper-metal edge, then leave a gap.
 sense(39,59,7,.311,.214,'W',940,120,-4,.77)
 hiss(42,59.4,.081,.131,.78)
 hit(48,.59,-.41,0,.052);snip(48,.238,.14,24)
 mix.A[:]+=diffuse(mix.A,.48,511,4381,.021)*.124
 hit(60,1.16,.0,0,.144)
 die(60,.593,.0,10)
 bass(60,69.8,0,.49)
 chime(60.02,31,.179,.24,.14)
 # Punch through to the vertex and reverse.
 for j,k in enumerate([12,19,27,34]):
  sense(72+j,93.76,k,.298-j*.049,(j-1.5)*.32,'W',940,120,3,.67)
 hiss(73,85,.092,-.34,.82)
 tight(84/30,.464,.056,97)
 bass(84,92.76,7,.472,-7)
 sense(95,118,19,.276,.131,'W',940,120,-5,.39)
 for j,fr in enumerate([99,109,115]):
  k=[31,27,24][j];clink(fr,.29-.034*j,(-1)**j*.3,k+3)
  chime(fr,k,.147,.23-j*.21,.076);rim(fr,.041,.21)
 hit(120,1.06,-.113,0,.119);snip(120,.242,.193,22)
 sense(120,130,12,.31,.17,'W',940,120,0,.04)
 clink(132,.202,0,38);tight(132/30,.127,.05,271)
 room(.198,.452,-16.81,.842)

def section():
 begin('section',4.8)
 # Drafting dimensions resolve as two offbeat pencil taps in a quiet room.
 for k,p in [(7,.21),(19,-.37),(26,.53)]:
  sense(1.6,29.9,k,.116,p,'I',820,100,.04,.681,ftag='cv09')
 clink(12,.127,-.12,43)
 hiss(3,30,.043,.193,.61)
 for j,fr in enumerate([30,36]):
  p=[.36,-.19][j];k=[22,26][j]
  die(fr,.297,p,k)
  clink(fr+.51,.184,-p,k+12)
  chime(fr,k+12,.155,p,.074)
 # Orange hatch rises. Each band crossing introduces a tiny click.
 t=time(20/30);a=sm(t*1.5)
 y=noise(t,782,2701)*(.64+.33*rand(t,56))
 put(40/30,y*edge(t,.381,.26),.087,-.32+.64*a)
 for z in np.arange(0,1100,16):
  v=.032*(.29+.71*np.sin(pi*z/1100))
  tap((40+20*invcurve(z/1110))/30,v,-.26+.52*z/1100,592+z*.23,.25)
 sense(47,71.6,12,.43,-.14,'I',820,100,-.04,.731,ftag='cv09')
 sense(55,71.6,22,.17,.22,'I',820,100,2,.826,ftag='cv09')
 bass(52,71,0,.334,0)
 clink(60,.19,.127,34)
 # The front elevation becomes the physical barred I.
 hit(72,.92);die(72,.34,.1,12)
 sense(72,81,12,.353,.02,'I',820,100,0,.054,ftag='cv09')
 rim(78,.08,.128,.033)
 hit(84,.75,-.2,7,.062)
 snip(84,.38,.25,27)
 sense(84,94,19,.227,.21,'N',820,100,.1,.06)
 clink(90,.159,-.26,43)
 hit(96,1.13,0,0,.163)
 for j,ch in enumerate('TYPE'):
  sense(96+.073*j,110,[12,19,24,27][j],.204-.013*j,(j-1.5)*.29,ch,920,95,0,.06)
  die(96+.217*j,.142,(j-1.5)*.37,12+j*2)
 # Resolve through the I. Draw a thin line back into the technical drawing.
 sense(114,131,24,.219,-.23,'I',820,100,-12,.64,ftag='cv09')
 hiss(115,132,.097,-.17,.571)
 clink(130,.102,.41,37)
 sense(130,144,24,.103,.31,'I',820,100,3,.16,ftag='cv09')
 room(.203,.576,-17,.818)

def curve():
 begin('curve',4.8)
 # O is one moving instrument. A radial sequence collapses into a quiet
 # bearing and the roundness handle articulates the measured waveform.
 notes=[12,19,24,27,31,34,38,43]
 for j,k in enumerate(notes):
  start=3.375*j+.096
  p=.72*math.sin(2*pi*j/len(notes))
  sense(start,start+14,k,.192-.009*j,p,'O',780,117,0,.108,.914,r=0)
  clink(start,.086-.004*j,p,k+12)
  chime(start+.25,k,.122,p,.058)
 echo(.2,.224,2)
 mix.A[:]+=diffuse(mix.A,.62,224,5671,.016)*.3
 # Offset metallic roll, tiny breath at the node.
 hit(36,.831,0,0,.126);die(36,.273,.04,19)
 sense(36,52.72,12,.294,-.08,'O',780,117,-5,.29,.72,r=0)
 hiss(39,52,.044,.21,.247)
 clink(54,.271,-.21,39);clink(60,.251,.21,43)
 chime(54,31,.191,-.19,.052);chime(60,36,.177,.166,.052)
 # Sample 13 genuine instances from the RNDS axis and crossfade their
 # scanline spectra in phase across the moving handle.
 t=time(25/30);u1=.5-.5*np.cos(pi*clip(t*30/24))
 for idx,k in enumerate((0,12,19,26)):
  q=pitch(k)*t
  x=np.zeros_like(t)
  for j in range(13):
   h=1-np.abs(u1*12-j);use=h>0
   a,b=letter('O',780,117,5*j)
   bq=.82*a+.18*b
   z=np.zeros_like(q[use])
   for n,c in enumerate(bq,1):
    z+=np.abs(c)*sin(n*q[use]+np.angle(c)/(2*pi)+.25)
   x[use]+=h[use]*z
  put(2,x*edge(t,.684,.073),.42/(1+idx*.5),(-1)**idx*.33)
 rim(72,.044,.24,.14)
 shaker=sm((t-.05)/.783)
 put(2,noise(t,1220,4980)*edge(t,.64,.07),.062,.68*(shaker-.5))
 snip(84,.407,-.158,22);hit(84,.851,.12,7,.073)
 sense(84,95.7,19,.238,-.14,'O',780,117,0,.03,.184,r=60)
 hit(96,1.175,0,0,.16)
 for j,k in enumerate([12,19,24]):
  sense(96,108,k,.284-j*.043,(j-1)*.197,'O',780,117,0,.065,.51,r=60)
 # Roll back with falling pitch and an open stride where it meets frame zero.
 for j in range(9):
  start=108+j*3.375
  k=notes[(8-j)%8]
  p=.63*math.sin(2*pi*j/9)
  gain=math.sin(pi*(j+1)/10)
  sense(start,min(144,start+11),k,.148*gain,p,'O',780,117,-.71,.36,.95,r=60)
  clink(start,.076*gain,-p,k+10)
 hiss(109,140,.041,-.138,.43)
 room(.206,.59,-17.1,.78)

def joint():
 begin('joint',4.8)
 # Register three earlier K's. Each note takes its tone from its version.
 for j,(fr,version,k) in enumerate([(12,60,19),(24,80,22),(30,86,26)]):
  p=.24*(j-1)
  sense(fr,fr+9,k,.297,p,'K',790,100,0,.05,.62,version=version)
  chime(fr,k+12,.121,p,.069)
  die(fr,.34,p,k)
  if j==0:hit(fr,.7,.0,0,.075)
  if j==1:rim(fr-2,.058,.26)
  clink(fr+2.95,.106,-p,44)
 # A two-beat glide into the hinge. Two separate pins snap into the upper joint.
 sense(35,55.7,7,.297,.22,'K',790,100,5,.36)
 sense(38,54.5,19,.136,-.36,'K',790,100,5,.27)
 hiss(36,49,.082,-.37,.42)
 hit(36,.91,-.093,7,.067)
 clink(49,.19,.27,39)
 clink(54,.225,-.27,43);rim(54,.08,-.38,.014)
 # Hold pitch against the drawing while measurements close from 385 to 950.
 # Notches happen when the onscreen figure crosses multiples of 50.
 for w in range(400,951,50):
  u1=(w-385)/565
  fr=57+27*np.arccos(1-2*u1)/pi
  clink(fr,.064+.076*u1,(u1-.5)*.79,31+11*u1)
 t=time(.9);u1=.5-.5*np.cos(pi*t/.9)
 for k,p in [(0,-.03),(12,.28),(19,-.38)]:
  q=pitch(k)*t
  x=np.zeros_like(q)
  for j in range(11):
   h=1-np.abs(u1*10-j);use=h>0
   a,b=letter('K',round(385+j*56.5),100,50)
   # Emphasise the chord of the two diagonals against the stem.
   for n,c in enumerate(.71*a+.29*b,1):
    x[use]+=h[use]*np.abs(c)*sin(n*q[use]+np.angle(c)/(2*pi)+.25)
  gate=.37+.63*np.clip(1-np.mod(t*30+3,6)/3,0,1)**1.6
  put(57/30,x*edge(t,.24,.076)*gate,.59/(1+k*.071),p)
 snip(60,.25,.18,22);rim(65.98,.064,-.31,.036)
 hit(72,.715,.0,0,.055);rim(78,.081,.31,.026)
 hit(84,1.01,0,0,.109);snip(84,.292,-.26,24)
 # Contract through the second note and accent the K in KRÓL.
 sense(91,107.72,27,.223,-.31,'K',950,100,-8,.48)
 sense(95,107.72,19,.159,.36,'K',790,100,-7,.57)
 hiss(94,107,.091,.36,.62)
 die(108,.61,-.18,24);hit(108,.854,.24,7,.068)
 chime(108,31,.193,-.196,.127)
 hit(120,1.16,0,0,.113)
 for j,ch in enumerate("KRÓL."):
  k=[12,19,27,31,34][j];p=(j-2)*.224
  sense(120+.08*j,132.8,k,.304-j*.039,p,ch,790,100,0,.062)
  clink(120+.16*j,.121-.009*j,p,k+7)
 clink(132,.206,.31,36)
 hiss(133,143,.041,.36,.18)
 room(.166,.423,-16.79,.873)

def width():
 begin('width',4.8)
 # Ten physical slider positions. Three width steps pass two notches
 # in one beat. The ruler is a keyboard playing a short bass ostinato.
 stops=[12,24,42,48,60,66,72,78,84,96]
 keys=[24,19,22,24,31,27,24,19,22,24]
 # Flicking the single bar releases three WIDE voices, one per row.
 for j,(fr,k) in enumerate(zip(stops,keys)):
  u1=j/9;p=(u1-.5)*1.04
  d=80+5*j
  clink(fr,.22,p,33+j*.71)
  if fr in (42,66,78):rim(fr,.077,-p,.014)
  else:die(fr,.219+.126*u1,p,k-7)
  if fr in (12,48,72,96):
   hit(fr,[.77,.863,1.217,.748][(12,48,72,96).index(fr)],0,0,.142 if fr==72 else .077)
  if fr in (24,60,84):snip(fr,.214,-p*.72,k)
  # The measure expands in the stereo image as the actual words grow.
  for voice,w in enumerate([185,540,915]):
   gain=[.135,.184,.319][voice]
   length=[4.52,5.68,6.16][voice] if fr!=72 else 8.67
   sense(fr+.046*voice,fr+length,k+[7,0,-12][voice],gain,
         (voice-1)*(.064+.514*u1),'WIDE'[j%4],w,d,0,.073)
  if j in (0,4,6,9):chime(fr,k+12,.146,p,.128)
  if fr in (42,66,78):bass(fr,fr+4,k-24,.312)
 # Let the first detent hang. The quiet gap is part of the phrase.
 for start,stop in [(4,12),(14,24),(36,48),(52,60),(61,72),(73,84),(87,96)]:
  hiss(start,stop,.026,(-1)**int(stop/12)*.227,.54,3890)
 bass(72,78,0,.31)
 # Through D's counter. The three pitches fold together to the centre.
 for j,k in enumerate((24,19,7)):
  sense(105+2*j,126,k,.173+j*.074,(j-1)*.29,'D',540,125,12-k,.5)
 hiss(108,125,.082,-.14,.473)
 clink(128,.214,-.49,31)
 tight(128/30,.312,-.14,155)
 sense(129,142,12,.153,.08,'I',540,80,12,.25)
 room(.137,.336,-16.74,.861)

tracks=['section','timeline','stomp','scale','roll','width','fold','joint','curve']
if __name__=='__main__':
 args=sys.argv[1:]
 if '--scan' in args:
  args.remove('--scan')
  if args:raise SystemExit('Rebuild all nine soundtracks when using --scan.')
  scans.clear()
 for track in (args or tracks):
  if track not in tracks:raise ValueError(track)
  globals()[track]()
 if '--scan' in sys.argv:
  archive.write_text(json.dumps(scans,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n')
