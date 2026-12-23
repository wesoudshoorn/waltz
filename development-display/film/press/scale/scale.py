"""Scale. Printed weight values have the weight of their own number.
Run in a prepared directory with development-display/film on PYTHONPATH.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from motor import *
coal='10110f'; chalk='f6f5ef'; lava='ff602a'
def s5(t):
 t=clamp(t)
 return t*t*t*(10+t*(6*t-15))
def se(u):
 u=clamp(u)
 return u*u/(u*u+(.88*(1-u))**3)
def step(f,a,b):return at(f,a,b,se)
def logmix(x,y,u):return math.exp(mix(math.log(x),math.log(y),u))
def popper(f,b,amount=.02):
 j=(f-b)
 return 0 if j<0 else amount*math.sin(.68*j)*exp(-j*.34)
number=[24,36,48,54,60,66,72,78,84,96]
@lru_cache(512)
def metrics(text,weight,d,track):
 run=r.font[12].shape(text,dict(wght=weight,wdth=d))
 a=0
 rows=[]
 for ch,g in zip(text,run):
  q=L(ch,weight,d)
  rows.append((q,q[1]*.5+a+q[2]+g.dx))
  a+=g.adv+track
 minx=rows[0][1]-rows[0][0][1]/2
 maxx=rows[-1][1]+rows[-1][0][1]/2
 return maxx-minx,[(q,(x-minx)/1000) for q,x in rows]
def digits(n,d=100,track=-36):return metrics(str(n*100),n*100,d,track)
MASS=1475
X=102
Y=252
def geometry(f):
 p=step(f,4,12)
 q=step(f,15,24)
 r0=step(f,28,36)
 h=logmix(logmix(logmix(MASS,954,p),547,q),474,r0)
 # Counter goes from a complete proof to a detail of one of its glyphs.
 push=at(f,44,81,s5);exit=at(f,85,96,s5)
 h=logmix(logmix(h,1575,push),354,exit)
 a=digits(1)[1]
 initial=mix(mix(a[0][1]-X/MASS,(a[1][1]+.305)*.5,p),digits(1)[0]/2000,q)
 cx=mix(mix(mix(initial,digits(2)[0]/2000,r0),.302,push),digits(10)[0]/2000,exit)
 # Compensate for the difference between moving in screen and cap space.
 cx-=125*math.sin(pi*push)*(1-exit)/h
 cx-=(32*push+70*(at(f,64,71,s5)-at(f,73,78,s5)))*(1-exit)/h
 cy=Y*(1-p)-72*sin(pi*q)
 cy+=(-42*push+314*at(f,63,71,s5)-306*at(f,73,79,s5)+76*at(f,80,85,s5))*(1-exit)
 return h,cx,cy
def piece(t):
 f=t*30
 back(coal)
 h,cx,cy=geometry(f)
 # Active digit travels vertically, completed zeroes keep the mechanical rhythm.
 steps=[step(f,b-(8 if i<=1 else 3.7 if i<8 else 6.5),b) for i,b in enumerate(number[1:])]
 place=sum(steps)
 weight=round(100*(1+place))
 # Register right edge of each advancing figure to the moving zero column.
 b1=digits(1)[1][1][1]
 b2=digits(2)[1][1][1]
 b10=digits(10)[1][1][1]
 first=mix(mix(b1,b2,steps[0]),b10,steps[-1])
 impulse_size=sum(popper(f,k,.024) for k in [12]+number)+popper(f,96,.062)
 h*=1+impulse_size
 # Macro into the counter of the last zero.
 z=at(f,105,139,s5)
 c10=digits(10)[1][-1][1]
 x0=(c10-cx)*h
 arrival=logmix(1,23,z)
 x=mix(0,x0,at(f,105,130,s5))
 move(540,540+cy,arrival,0,x,0)
 if f<140:
  crop(-20000,-.538*h,40000,1.076*h)
  for i in range(1,11):
   delta=i-1-place
   if abs(delta)>1.1:continue
   q,relative=digits(i)[1][0]
   relative+=first-digits(i)[1][1][1]
   y=h*delta*1.105
   draw(q,h*(relative-cx),y,h,lava)
  pop()
  _,row=metrics('1000' if weight>=901 else '100',weight,100,-36)
  # Advance to the last three zeroes.

  for i in range(3):
   if i==2 and f<84:continue
   q,relative=row[i+1] if i<2 or len(row)>3 else row[-1]
   off=relative-row[1][1] if i<2 or len(row)>3 else 2*(relative-row[1][1])
   # Leading zeros advance horizontally while ramps in weight are perfectly vertical.
   slide=[1-step(f,4,12),1-step(f,15,24),0][i]
   draw(q,h*(first+off-cx)+376*slide,0,h,chalk)
 if f>107:
  hh=MASS*at(f,108,121,s5)*(1+popper(f,137,.028)*(1-at(f,138,144)))
  if hh>1:
   weight1=100+900*(1-at(f,119,135,s5))
   draw(L('1',weight1),x0+X/23,Y/23,hh/23,lava)
 pop()
def inspect(seconds,rows=5,name='frames',n=194):
 nx=len(seconds)//rows
 sheet=Image.new('RGB',(n*nx,n*rows),'black')
 for i,k in enumerate(seconds):
  v=make(piece,k/30,n)
  sheet.paste(Image.frombuffer('RGB',(n,n),v.get_data(),'raw','BGRX',0,1),(i%nx*n,i//nx*n))
 sheet.save(name+'.jpg',quality=94)
def render():
 # Integrate the shutter with more temporal samples for the fast escapement.
 n=1080
 cmd='ffmpeg -y -v error -f rawvideo -pix_fmt bgr0 -s 1080x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -crf 12 -preset veryfast -pix_fmt yuv420p -g 15 master.mp4'
 out=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 for f in range(144):
  fast=next((b for b in number[1:] if b-3<=f<b),0)
  if 60<=fast<=84: samples=55
  elif fast or 88<=f<=94: samples=24
  elif 36<=f<=40 or 24<=f<=28 or 96<f<105 or f>=139: samples=3
  else: samples=9
  shutter=.28 if fast else .39
  for j in range(samples):
   im=make(piece,(f+((j+.5)/samples-.5)*shutter)/30%4.8,n)
   buf=np.frombuffer(im.get_data(),dtype=np.uint8)
   if j==0: accu=buf.astype(np.uint16)
   else: accu+=buf
  accu+=samples//2
  accu//=samples
  frame=accu.astype(np.uint8)
  r.raw.grain(frame.ctypes.data,n,n,f*4521+265,3)
  out.stdin.write(frame)
 out.stdin.close()
 if out.wait(): raise RuntimeError('scale')
 Path('master.mp4').replace('scale.mp4')

if __name__=='__main__':
 if sys.argv[1:]==['proof']:
  inspect([0,12,24,36,48,54,60,66,72,78,84,96,110,116,123,131],rows=4,n=235,name='scale')
 else:
  render()
