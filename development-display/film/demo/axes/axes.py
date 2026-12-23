"""MASS • two true axes.

Run in this directory, with the common film and press folders on PYTHONPATH
and the usual history/ directory and raw.so from the main film project.
Use /usr/bin/python3 axes.py [proof|stills] for review images, without
arguments for the silent 192-frame master.
"""
from motor import L,draw,rect,back,make,clamp,hi,r
from PIL import Image
import math,sys,subprocess,numpy as np
INK='10110f'
PAPER='f6f5ef'
HOT='ff602a'
N=1080
SIZE=250
TRACK=-10
def smooth(f,a,b):
 u=clamp((f-a)/(b-a))
 return u*u*u*(10+u*(-15+6*u))

# Arrival at a stop slows the thumb but never reverses the slider.
# The two ranges are genuine fvar limits in the 0.88 display face.
def stop(f):
 w=100+300*sum(smooth(f,i,i+12) for i in (12,24,36))
 w-=200*smooth(f,60,72)
 d=80+20*smooth(f,84,107)+25*smooth(f,109,132)
 if f>144:
  w=800-700*smooth(f,144,165)+900*smooth(f,166,180)
  d=125-45*smooth(f,144,165)+45*smooth(f,166,180)
 return round(w/10)*10, round(d)

def value(f):
 # Exact 10-unit and 1% detents on every displayed frame. Interpolate
 # only during a camera exposure, between two detents already known.
 prev=math.floor(f)
 return tuple(hi(a,b,f-prev) for a,b in zip(stop(prev),stop(prev+1)))

def rail(f,y,which):
 left=60
 right=N-left
 main=which==0
 w,d=value(f)
 pct=(w-100)/900 if main else (d-80)/45
 w0,d0=stop(round(f))
 active=1-smooth(f,73,83)+smooth(f,135,144) if main else smooth(f,73,83)
 title='WEIGHT' if main else 'WIDTH'
 fg=HOT if ((round(f)<=77 or round(f)>=140) if main else round(f)>77) else PAPER
 num=str(w0) if main else str(d0)+'%'
 titleY=96 if main else N-96
 strength=450+active*340
 draw(L(title,strength,98,tr=-4),48,titleY,56,PAPER,align=0)
 # Fixed places prevent the 1 from making its neighbours jump.
 xx=N-48
 h=70
 for digit in num[::-1]:
  glyph=L(digit,strength,98)
  if digit=='%':
   draw(glyph,xx,titleY,h,fg,align=1)
   xx-=h*.98
  else:
   draw(glyph,xx-.30*h,titleY,h,fg)
   xx-=h*.74
 # One uniform scale shared by the two axes. Each narrow bar grows
 # only within four ticks of its handle, with no independent oscillation.
 x=hi(left,right,pct)
 bw=16+8*active
 bh=87+49*active
 for tick in range(46):
  t=hi(left,right,tick/45)
  dist=abs(x-t)
  w=3+1.25*active
  if dist<=bw/2+w/2+1:continue
  amp=1-smooth(dist,0,83)
  h=34+24*active+(bh-60-28*active)*amp
  rect(t-w/2,y-h/2,w,h,PAPER)
 rect(x-bw/2,y-bh/2,bw,bh,HOT)

def animate(t):
 f=clamp(t/6.4)*192
 back(INK)
 w,d=value(f)
 # This is the only word. The cap height, tracking and optical centre
 # never move. Only the two axes modify geometry.
 draw(L('MASS',w,d,tr=TRACK),540,540,SIZE,PAPER)
 rail(f,237,0)
 rail(f,843,1)

def still(f,n):
 v=make(animate,f/30,n)
 return Image.frombuffer('RGB',(n,n),v.get_data(),'raw','BGRX',0,1).copy()
def proof():
 n=340
 sheet=Image.new('RGB',(4*n,3*n))
 for i,f in enumerate([6,24,36,51,73,96,108,135,150,165,173,188]):
  sheet.paste(still(f,n),(i%4*n,i//4*n))
 sheet.save('axes.jpg',quality=95)
def stills():
 for code,f in zip('abc',(6,73,135)):
  v=shutter(f)
  im=Image.frombuffer('RGB',(N,N),v.get_data(),'raw','BGRX',0,1)
  im.save('axes-'+code+'.webp',lossless=True,method=6)
def shutter(frame):
 # Hold the printed readout at the exact exposure centre. Clamp blur
 # to 13 px on the handle, even in the rapid final double throw.
 before,after=stop(frame-1),stop(frame+1)
 speed=480*max(abs(before[0]-after[0])/900,abs(before[1]-after[1])/45)
 if speed==0 and not (73<=frame<=83 or 135<=frame<=144):
  return make(animate,frame/30,N)
 width=min(.34,13/max(speed,1))
 for j,t in enumerate(np.linspace(-.5,.5,9)):
  v=make(animate,(frame+t*width)/30,N)
  if j==0:
   canvas=v
   context=r.ca.Context(canvas)
  else:
   context.set_source_surface(v)
   context.paint_with_alpha(1/(j+1))
 canvas.flush()
 return canvas

def movie():
 cmd=('ffmpeg -hide_banner -v error -y -f rawvideo -pix_fmt bgr0 -s 1080x1080 '
      '-r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 '
      '-color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -crf 13 '
      '-preset fast -pix_fmt yuv420p -g 24 -movflags +faststart axes.mp4')
 out=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 for frame in range(192):
  v=shutter(frame)
  out.stdin.write(v.get_data())
 out.stdin.close()
 if out.wait():raise RuntimeError('axes encode failed')

if __name__=='__main__':
 if 'proof' in sys.argv:proof()
 elif 'stills' in sys.argv:stills()
 else:movie()
