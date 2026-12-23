"""NIGHT SHIFT • an animated invitation on a 12-inch, Waltz Work 0.88."""
# Use film and film/press on PYTHONPATH. Prepare raw.so and history as for press.
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"press"))
from tools2 import *
from math import sin,cos,exp,pi,tau,radians
blue='1f37f4'; pink='ff9bb7'; black='110e18'
def smooth(t):
 t=clamp(t);return t**3*(10-15*t+6*t*t)
def go(f,a,b):return smooth((f-a)/(b-a))
def pulse(f,t,rise=4,fall=10):
 return go(f,t-rise,t)*(1-go(f,t,t+fall))
def fit(s,y,width,c=black,w=890,d=94,tr=-20,x=0):
 q=L(s,w,d,tr=tr); draw(q,x,y,1000*width/q[1],c)
def cclip(rad):
 c=r.ctx;c.save();c.new_path();c.arc(0,0,rad,0,tau);c.clip()
def arc(s,x,y,rad,theta,spread,col,h,weight=670,d=100,reverse=False):
 qs=[L(z,weight,d) if z!=' ' else None for z in s]
 widths=[q[1]*h*.001 if q else h*.6 for q in qs]
 extra=(spread*rad-sum(widths))/(len(qs)-1)
 phase=theta-.5*spread if not reverse else theta+.5*spread
 for i,(q,w) in enumerate(zip(qs,widths)):
  a=phase+(-1 if reverse else 1)*w*.5/rad
  if q:draw(q,x+rad*sin(a),y-rad*cos(a),h,col,angle=a+pi*reverse)
  phase+=(-1 if reverse else 1)*(w+extra)/rad
def arcbar(rad,theta,span,col,width):
 c=r.ctx;c.new_path();c.arc(0,0,rad,theta-span/2,theta+span/2);color(col);c.set_line_width(width);c.stroke()
def ticket(i,x,y,a,h=270,w=955,d=81):
 move(x,y,1,radians(a))
 q=L(('NIGHT','SHIFT')[i],w,d,tr=-27)
 W=q[1]*h*.001+62;H=h+58
 c=r.ctx
 c.new_path()
 for k in [-1,1]:
  steps=24
  for j in range(steps*2+1):
   X=k*(W/2-(0 if j%2 else 7))
   Y=k*H*(j/steps-1)/2
   if k==-1 and j==0:c.move_to(X,Y)
   else:c.line_to(X,Y)
 c.close_path();color(pink);c.fill()
 draw(q,0,0,h,black)
 pop()
def label(f):
 rot=(-1+go(f,30,50))*1.35*pi + go(f,92,115)*.65*pi
 move(a=rot)
 circ(0,0,227,pink)
 circ(0,0,222,black,1.35)
 arc('WALCOWNIA',0,0,204,0,1.43,black,16,635)
 arc('KRAKÓW',0,0,206,pi,1.14,black,16,635,reverse=True)
 for j in [-1,1]:
  for k in [0,1,2]:
   arcbar(204,(0 if j>0 else pi)+(k-1)*.072,.045,black,16)
 circ(0,0,188,black,1.35)
 cclip(183)
 for i,(n,artist) in enumerate([('23:00','POLA'),('06:00','BASALT')]):
  a=go(f,60+6*i,72+6*i)+.021*pulse(f,71+6*i,5,5)
  s=2*i-1
  y=s*70
  fit(n,y,292,black,906,95,-22,349*s*a)
  fit(artist,y+(4 if not i else 0)*s,271,black,935,89 if not i else 80,-30,349*s*(a-1))
 pop()
 for side in (-1,1):
  for q in [17,136]:rect(side*q,-1,side*(49 if q==17 else 52),2,black)
 left,right=('SAT','17.08') if f<69 else ('VINYL','ONLY')
 text(left,-101,0,16,black,665)
 text(right,101,0,16,black,665)
 circ(0,0,12,black)
 circ(0,0,8,blue)
 pop()
def vinyl(f):
 a=tau*f/144+0.5*pulse(f,12)-.38*pulse(f,24)+pi*go(f,34,52)+.5*pi*go(f,60,78)+.5*pi*go(f,83,103)
 move(a=a)
 circ(0,0,463,black)
 for j in range(14):
  radius=257+12.8*j
  circ(0,0,radius,blue,3)
  for b in [0,pi]:
   arcbar(radius,b+.26,.65+j*.026,pink,4)
   arcbar(radius,b-.47,.045,pink,4)
 for j,s in enumerate(['VINYL ONLY','NIGHT SHIFT','VINYL ONLY','NIGHT SHIFT']):
  arc(s,0,0,441,j*pi/2,1.16,pink,23)
  circ(441*sin(pi*(j+.5)/2),-441*cos(pi*(j+.5)/2),5,pink)
 pop()
 label(f)
def night(t):
 f=t*30
 back(blue)
 # Heavy dubplate
 move(540,540,zoom(1,2.14,go(f,32,50)*(1-go(f,94,114)))*(1+.044*pulse(f,84,5,9)))
 vinyl(f)
 pop()
 # Headline strips advance in opposite directions
 angle=-8+13*pulse(f,12,9,16)-5*pulse(f,24,6,13)+7*pulse(f,120,13,9)-2*pulse(f,128,3,12)
 move(540,540,1,radians(angle))
 for i in range(2):
  b=1-2*i
  kick=pulse(f,12+12*i,6,14)
  bump=pulse(f,120+6*i,6,11)
  leave=go(f,31+2*i,43+2*i)
  enter=go(f,105+6*i,120+6*i)
  x=b*(-35+92*kick+57*bump-1150*(leave-enter))
  h=263-kick*13+10*bump
  y=-b*(h/2+15+60*(leave-enter))
  ticket(i,x,y,b*(leave-enter)*3,h,960-510*kick,(80,91)[i]+kick*(15,8)[i])
 pop()
 # Publication line
 slide=go(f,33,43)*(1-go(f,106,118))
 text('WALCOWNIA',39,58-100*slide,38,pink,725,99,al=0)
 text('KRAKÓW',1041,58-100*slide,38,pink,725,99,al=1)
 text('SAT 17.08',39,1029+100*slide,38,pink,725,99,al=0)
 text('23:00—06:00',1041,1029+100*slide,38,pink,725,99,al=1)
def key(f,n):
 surface=make(night,f/30,n)
 return Image.frombuffer('RGB',(n,n),surface.get_data(),'raw','BGRX',0,1).copy()
def render():
 # Integrate the vector scene over the shutter interval, concentrating render
 # samples where a large piece of type rushes through the lens.
 cmd=f"ffmpeg -hide_banner -v error -y -f rawvideo -pix_fmt bgr0 -s 1080x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -crf 18 -preset fast -pix_fmt yuv420p -g 24 -movflags +faststart night.mp4"
 proc=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 for f in range(144):
  samples=10 if 30<f<50 or 96<f<126 or 60<f<77 else 4
  for i in range(samples):
   df=.33*((i+.5)/samples-.5)
   scene=make(night,(f+df)%144/30)
   if not i:
    canvas=scene
    ctx=ca.Context(canvas)
   else:
    ctx.set_source_surface(scene);ctx.paint_with_alpha(1/(i+1))
  canvas.flush()
  data=np.frombuffer(canvas.get_data(),dtype=np.uint8)
  r.raw.grain(data.ctypes.data,1080,1080,f*4521+265,3)
  proc.stdin.write(data)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('night')
if __name__=='__main__':
 if 'proof' in sys.argv:
  frames=[0,6,10,12,16,21,24,30,36,39,43,47,51,60,65,70,74,78,86,94,99,104,110,115,120,126,132,137]
  n=204;sheet=Image.new('RGB',(n*4,n*7))
  for j,f in enumerate(frames):sheet.paste(key(f,n*2).resize((n,n),Image.Resampling.LANCZOS),((j%4)*n,(j//4)*n))
  sheet.save('night.jpg',quality=90)

 else:
  for suffix,frame in zip('abc',(0,54,84)):
   key(frame,2160).resize((1080,1080),Image.Resampling.LANCZOS).save(f"night-{suffix}.webp",quality=95,method=6)
  render()
