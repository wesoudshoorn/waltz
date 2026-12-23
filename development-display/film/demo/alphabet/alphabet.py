"""Alphabet / Waltz Work Display 0.88.
Run from a press working directory with raw.so and history/ linked and
development-display/film on PYTHONPATH. No web build or external assets.
"""
from pathlib import Path
import sys
import reel
sys.path.insert(0,str(Path(reel.__file__).resolve().parent/'press'))
from motor import *
BG='10110f'; FG='f6f5ef'; MARK='ff602a'
ABC4=['ABCDEFG','HIJKLMN','OPQRST','UVWXYZ']
PL=['ĄĆĘŁŃÓŚŹŻ','0123456789','!?@#%&+*=','±×÷≈≠≤≥∞']
def image(fn,f,n):
 s=make(fn,f/30,n)
 return Image.frombuffer('RGB',(n,n),s.get_data(),'raw','BGRX',0,1)
def glide(f,a,b):
 t=clamp((f-a)/(b-a))
 return t*t/(t*t+1.11*(1.-t)**3.35)
def scale_t(a,b,t):
 return math.exp(mix(math.log(a),math.log(b),t))
@lru_cache(None)
def setrow(s,width,d):
 # The line measure is given in cap-height units. HarfBuzz handles kerning.
 space=(width-L(s,430,d)[1])/(len(s)-1)
 run=r.font[12].shape(s,dict(wght=430,wdth=d,RNDS=50))
 x=-L(s[0],430,d)[2]
 positions=[]
 for letter,glyph in zip(s,run):
  path=L(letter,430,d)
  center=(x+glyph.dx+path[2]+path[1]*.5)/1000
  positions.append((letter,path,center,d))
  x+=glyph.adv+space
 return positions
def ink(q,x,y,h,c=FG):
 draw(q,x,y,h,c)
def accented(q,x,y,h,letter):
 # Change ink within the existing outline. At this fixed width, the stroke
 # through Ł runs along y + .55x = 557 in the original font coordinates.
 if letter=='Ł':
  u=.55
  start=510;extent=94
  dx=extent*u/(1+u*u);dy=extent/(1+u*u)
  ink=ca.LinearGradient(0,start,dx,start+dy)
  stops=[(0,FG),(0,MARK),(1,MARK),(1,FG)]
 elif q[3]<-30:
  ink=ca.LinearGradient(0,-44,0,0)
  stops=[(0,MARK),(.5,MARK),(.5,FG),(1,FG)]
 elif q[4]>1200:
  ink=ca.LinearGradient(0,976,0,1024)
  stops=[(0,FG),(.5,FG),(.5,MARK),(1,MARK)]
 else:
  draw(q,x,y,h,FG)
  return
 for off,col in stops:ink.add_color_stop_rgb(off,*r.val(col))
 move(x,y,h/1000,0,q[2]+q[1]*.5,500)
 r.ctx.new_path();r.ctx.append_path(q[0]);r.ctx.set_source(ink);r.ctx.fill()
 pop()
def specimen(t):
 f=t*30
 r.ctx.set_tolerance(.02)
 r.ctx.set_antialias(ca.ANTIALIAS_BEST)
 back(BG)
 # From the source Beam A to three letters, then to the full specimen.
 a,b=glide(f,3,12),glide(f,16,32)
 z=glide(f,102,115)
 p=glide(f,126,138)
 if f<118.5:
  rows=[setrow(s,5095,d) for s,d in zip(ABC4,(97,103,110,101))]
  A=rows[0][0]
  C=rows[0][2]
  Z=rows[-1][-1]
  trio=C[2]+C[1][1]*.0005
  H=946/5.095
  step=1.285
  h=scale_t(scale_t(scale_t(908,946/trio,a),H,b),685,z)
  xa=mix(mix(540,67+946*A[2]/trio,a),67+H*A[2],b)
  x0=xa-A[2]*h
  y0=540-1.5*step*H*b
  if z:
   # A physical dolly into the Z. Keep it in frame throughout.
   x0=mix(67+Z[2]*H,540,z)-Z[2]*h
   y0=mix(540+1.5*step*H,640,z)-3*step*h
  for i,row in enumerate(rows):
   yy=y0+i*h*step
   if yy>1080+.7*h or yy<-.7*h:continue
   for j,(c,q,x,d) in enumerate(row):
    xx=x0+h*x
    if c=='A' and f<12:
     q=L('A',mix(550,430,a),mix(100,97,a),f='ss11=1' if f<6.5 else '')
    if i==0 and j>0:xx+=190*(1-a)
    if (i==0 and j>=3):xx+=400*(1-b)
    if i>0:yy0=yy+(1-b)*402
    else:yy0=yy
    if c!='Z' and z:
     if i<3:yy0-=235*z
     else:xx-=330*z
    if -h*.7<xx<1080+h*.7:ink(q,xx,yy0,h)
 else:
  # A rooted axis. The right edge of the Polish row inherits the Z.
  rows=[setrow(s,6208,d) for s,d in zip(PL,(85,85,85,91))]
  Z=rows[0][-1]
  H=946/6.208;step=1.398
  h=scale_t(685,H,p)
  x0=mix(540,67+Z[2]*H,p)-Z[2]*h
  y0=mix(640,557-1.5*step*H,p)
  for i,row in enumerate(rows):
   yy=y0+i*h*step+(1-p)*250*(i>0)
   for j,(c,q,x,d) in enumerate(row):
    xx=x0+h*x
    if c=='Ż':
     q=L('Ź' if f<123.5 else 'Ż',430,mix(101,85,p))
     accented(q,xx,yy,h,c)
    else:
     if i==0:xx-=360*(1-p)
     else:xx-=120*(1-p)*i
     if i==0:accented(q,xx,yy,h,c)
     else:ink(q,xx,yy,h)
def review():
 times=[0,5,6,8,12,17,19,20,21,23,25,28,36,102,104,106,107,108,109,112,115,120,124,127,129,130,131,132,135,146]
 n=206
 sheet=Image.new('RGB',(6*(n+2),5*(n+2)),(55,55,55))
 for i,k in enumerate(times):
  thumb=image(specimen,k,n*2).resize((n,n),Image.Resampling.LANCZOS)
  sheet.paste(thumb,(i%6*(n+2),i//6*(n+2)))
 sheet.save('alphabet.jpg',quality=96,subsampling=0)
def stills():
 for suffix,frame in [('a',12),('b',60),('c',150),('beam',0),('acute',120)]:
  still=image(specimen,frame,4320).resize((1080,1080),Image.Resampling.LANCZOS)
  still.save('alphabet-'+suffix+'.webp',lossless=True,method=5)
def render():
 # Inline camera shutter. Vector samples are integrated in 16-bit at 2160 px
 # before the single chroma and image resampling pass for playback.
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr0',
      '-s','2160x2160','-r','30','-i','-','-filter_threads','1','-vf',
      'scale=1080:1080:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:v','libx264','-threads','2','-crf','12','-preset','slow','-tune','animation',
      '-x264-params','aq-mode=3:aq-strength=0.70:chroma-qp-offset=-2','-pix_fmt','yuv420p',
      '-g','24','-movflags','+faststart','master.mp4']
 out=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 cache_id,frame=-1,None
 holds=[(0,3),(12,16),(32,102),(115,118),(119,123),(124,126),(138,167)]
 for f in range(168):
  key=next((lo for lo,hi in holds if lo<=f<=hi),None)
  if key is None or key!=cache_id:
   cache_id=key
   if key is not None: count=1
   elif (5<=f<=9 or 20<=f<=25 or 105<=f<=111 or 129<=f<=134): count=35
   else: count=9
   for j in range(count):
    u=f+((j+.5)/count-.5)*.31
    im=make(specimen,u/30,2160)
    data=np.frombuffer(im.get_data(),dtype=np.uint8)
    if not j:accu=data.astype(np.uint16)
    else:accu+=data
   accu+=count//2
   accu//=count
   frame=accu.astype(np.uint8)
  out.stdin.write(frame)
 out.stdin.close()
 if out.wait():raise RuntimeError('alphabet')
 Path('master.mp4').replace('alphabet.mp4')
if __name__=='__main__':
 assert ''.join(ABC4)=='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
 review()
 if sys.argv[1:]!=['proof']:stills()
 if not sys.argv[1:]:render()
